"""Bài nâng cao D: nhắc khi im lặng, im lặng tiếp thì kết thúc."""

from __future__ import annotations

import asyncio
from dataclasses import replace
from types import SimpleNamespace

import pytest

from voice_agent.config import ConfigError, load_config
from voice_agent.idle import IdlePolicy
from voice_agent.transcript import TranscriptLogger, read_transcript


def test_first_idle_prompts_second_ends():
    policy = IdlePolicy("vi")
    first, second = policy.on_idle(), policy.on_idle()
    assert not first.end and "câu hỏi" in first.text
    assert second.end and second.text != first.text


def test_speaking_again_resets_the_count():
    policy = IdlePolicy("vi")
    policy.on_idle()
    policy.on_user_spoke()
    assert not policy.on_idle().end


def test_unknown_language_falls_back_to_english():
    assert IdlePolicy("fr").on_idle().text == IdlePolicy("en").on_idle().text


def test_idle_is_off_by_default_and_range_checked(base_env):
    assert load_config(base_env).user_idle_secs == 0
    load_config({**base_env, "USER_IDLE_SECS": "20"}).validate()
    for bad in ("1", "-5"):
        with pytest.raises(ConfigError, match="USER_IDLE_SECS"):
            load_config({**base_env, "USER_IDLE_SECS": bad}).validate()


async def test_silent_session_is_prompted_then_ended_by_the_real_pipeline(
    base_env, tmp_path, monkeypatch
):
    """Chạy ``run_bot`` thật, chỉ thay service mạng và transport bằng bản giả.

    Kiểm tra dây nối: im lặng -> nhắc -> im lặng -> chào -> phiên tự đóng (run_bot trả về).
    """
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        BotStoppedSpeakingFrame,
        StartFrame,
        TTSSpeakFrame,
    )
    from pipecat.processors.frame_processor import FrameProcessor

    import voice_agent.bot as bot

    class Passthrough(FrameProcessor):
        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            await self.push_frame(frame, direction)

        def register_function(self, *args):
            pass

    class FakeOutput(Passthrough):
        """Coi mỗi câu (và lúc khởi động, thay câu chào) là một lần bot nói xong."""

        async def process_frame(self, frame, direction):
            await super().process_frame(frame, direction)
            if isinstance(frame, (StartFrame, TTSSpeakFrame)):
                await self.broadcast_frame(BotStartedSpeakingFrame)
                await self.broadcast_frame(BotStoppedSpeakingFrame)

    class FakeTransport:
        def __init__(self):
            self._input, self._output = Passthrough(), FakeOutput()

        def input(self):
            return self._input

        def output(self):
            return self._output

        def event_handler(self, _name):
            return lambda fn: fn

    logs = []

    def make_log(session_id):
        logs.append(TranscriptLogger(session_id, log_dir=tmp_path))
        return logs[-1]

    monkeypatch.setattr(bot, "TranscriptLogger", make_log)
    for name in ("build_stt", "build_llm", "build_tts"):
        monkeypatch.setattr(bot, name, lambda *args: Passthrough())

    cfg = replace(load_config(base_env), user_idle_secs=0.2)
    await asyncio.wait_for(
        bot.run_bot(FakeTransport(), SimpleNamespace(handle_sigint=False), cfg), timeout=20
    )
    rows = read_transcript(logs[0].path)
    assert [(r["role"], r.get("end")) for r in rows] == [
        ("config", None),
        ("idle", False),
        ("idle", True),
    ]
