"""Bài nâng cao C: observer đo latency và lệnh ``voice-agent latency``."""

from __future__ import annotations

from types import SimpleNamespace

import pytest
from pipecat.frames.frames import (
    BotStartedSpeakingFrame,
    ClientConnectedFrame,
    VADUserStartedSpeakingFrame,
    VADUserStoppedSpeakingFrame,
)
from pipecat.observers.base_observer import FramePushed
from pipecat.processors.frame_processor import FrameDirection

from voice_agent.cli import main
from voice_agent.config import load_config
from voice_agent.knowledge import KnowledgeBase
from voice_agent.latency import build_turns, make_latency_observer, percentile, summarize
from voice_agent.tools import make_knowledge_handler
from voice_agent.transcript import TranscriptLogger, read_transcript


def _rows():
    return [
        {"role": "config", "text": "vad_stop=0.2"},
        {"role": "assistant", "text": "Xin chào", "greeting": True},
        {"role": "user", "text": "làm căn cước ở đâu"},
        {"role": "tool", "text": "nơi làm căn cước", "found": True},
        {"role": "latency", "text": "1.000s", "seconds": 1.0, "stages": {"LLM inference": 0.6}},
        {"role": "assistant", "text": "Tại công an xã.", "interrupted": True},
        {"role": "idle", "text": "Bạn còn câu hỏi nào không?", "end": False},
        {"role": "user", "text": "cảm ơn"},
        {"role": "latency", "text": "2.000s", "seconds": 2.0, "stages": {"LLM inference": 1.0}},
        {"role": "assistant", "text": "Không có gì.", "interrupted": False},
    ]


def test_percentile_is_a_measured_value():
    assert percentile([3.0, 1.0, 2.0], 90) == 3.0
    assert percentile([float(i) for i in range(1, 11)], 90) == 9.0
    with pytest.raises(ValueError):
        percentile([], 90)


def test_turns_pair_question_tool_latency_and_answer():
    first, second = build_turns(_rows())
    assert (first.question, first.answer) == ("làm căn cước ở đâu", "Tại công an xã.")
    assert first.found is True and first.latency == 1.0 and first.interrupted
    assert second.found is None and second.latency == 2.0 and not second.interrupted


def test_summary_mean_p90_and_stage_average():
    s = summarize(_rows())
    assert (s.turns, s.measured, s.mean, s.p90, s.interrupted) == (2, 2, 1.5, 2.0, 1)
    assert s.stages["LLM inference"] == pytest.approx(0.8)


def test_idle_prompt_is_not_counted_as_latency():
    row = {"role": "latency", "text": "25.000s", "seconds": 25.0, "stages": {}}
    rows = _rows()
    idle = next(i for i, r in enumerate(rows) if r["role"] == "idle")
    with_idle = rows[: idle + 1] + [row] + rows[idle + 1 :]
    assert summarize(with_idle) == summarize(rows)
    assert build_turns(with_idle) == build_turns(rows)


def test_idle_prompt_is_not_part_of_the_answer():
    rows = _rows()
    idle = next(i for i, r in enumerate(rows) if r["role"] == "idle")
    spoken = {"role": "assistant", "text": rows[idle]["text"], "interrupted": False}
    assert build_turns(rows[: idle + 1] + [spoken] + rows[idle + 1 :]) == build_turns(rows)


def test_summary_without_measurements():
    s = summarize([{"role": "user", "text": "alo"}])
    assert s.turns == 1 and s.mean is None and s.p90 is None


async def test_observer_measures_from_real_silence_and_skips_greeting(tmp_path):
    clock = SimpleNamespace(now=100.0)
    transcript = TranscriptLogger("obs", log_dir=tmp_path)
    observer = make_latency_observer(transcript, time_source=lambda: clock.now)
    source = SimpleNamespace(name="test")

    async def push(frame, at):
        clock.now = at
        await observer.on_push_frame(
            FramePushed(source, source, frame, FrameDirection.DOWNSTREAM, timestamp=0)
        )

    await push(ClientConnectedFrame(), 100.0)
    await push(BotStartedSpeakingFrame(), 101.0)  # câu chào: không được tính
    await push(VADUserStartedSpeakingFrame(), 105.0)
    # VAD kết luận ở 110.0 sau khi nghe 0.2s im lặng: người dùng ngừng nói từ 109.8.
    await push(VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=110.0), 110.0)
    await push(BotStartedSpeakingFrame(), 111.3)
    await observer.cleanup()  # chờ event handler chạy xong

    rows = read_transcript(transcript.path)
    assert [r["role"] for r in rows] == ["latency"]
    assert rows[0]["seconds"] == pytest.approx(1.5)
    assert sum(rows[0]["stages"].values()) == pytest.approx(1.5, abs=0.01)


async def test_tool_call_is_logged_to_transcript(base_env, tmp_path):
    cfg = load_config(base_env)
    kb = KnowledgeBase.from_file(cfg.knowledge_path)
    transcript = TranscriptLogger("tool", log_dir=tmp_path)

    async def callback(result):
        pass

    for query in ("câu hỏi", "giá vàng"):
        params = SimpleNamespace(arguments={"query": query}, result_callback=callback)
        await make_knowledge_handler(kb, cfg, transcript)(params)
    rows = read_transcript(transcript.path)
    assert [r["found"] for r in rows] == [True, False]
    assert rows[0]["top"] == "Câu hỏi?" and rows[1]["top"] is None


def test_latency_command(tmp_path, capsys):
    log = TranscriptLogger("cli", log_dir=tmp_path)
    for row in _rows():
        log.write(row.pop("role"), row.pop("text"), **row)
    assert main(["latency", str(tmp_path / "transcript-*.jsonl"), "--turns"]) == 0
    out = capsys.readouterr().out
    assert "latency TB 1.50s | p90 2.00s" in out
    assert "| 1 | làm căn cước ở đâu | Tại công an xã. (bị ngắt) | true | 1.00 |" in out


def test_latency_command_reports_missing_file(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "khong-co.jsonl")]) == 1
    assert "Không tìm thấy" in capsys.readouterr().out


def test_tuning_label_has_no_key(base_env):
    assert base_env["OPENAI_API_KEY"] not in load_config(base_env).tuning_label()
