"""Đo latency tự động (bài nâng cao C).

Latency = từ lúc người dùng THẬT SỰ ngừng nói (đã trừ ``VAD_STOP_SECS`` mà VAD phải chờ) đến lúc
bot bắt đầu phát tiếng. Mỗi lượt ghi một dòng ``role=latency`` vào transcript JSONL, kèm phần
đóng góp của từng chặng; ``voice-agent latency`` đọc lại để in trung bình và p90.

Phần tổng hợp là Python thuần, chỉ ``make_latency_observer`` cần Pipecat.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field

from .transcript import TranscriptLogger


@dataclass
class Turn:
    """Một lượt: câu người dùng nói và phản hồi của bot, ghép từ transcript."""

    question: str
    answer: str = ""
    found: bool | None = None  # None = lượt này không gọi tool
    latency: float | None = None
    interrupted: bool = False


@dataclass
class Summary:
    turns: int
    measured: int
    mean: float | None
    p90: float | None
    interrupted: int
    stages: dict[str, float] = field(default_factory=dict)


def percentile(values: list[float], pct: float) -> float:
    """Nearest-rank: luôn trả về một giá trị đã đo thật, không nội suy."""
    if not values:
        raise ValueError("cần ít nhất một giá trị")
    ordered = sorted(values)
    return ordered[max(0, math.ceil(pct / 100 * len(ordered)) - 1)]


def without_idle_latency(rows: list[dict]) -> list[dict]:
    """Bỏ số đo của câu bot tự nhắc khi im lặng: nó gồm cả ``USER_IDLE_SECS``, không phải độ trễ."""
    kept, prompted_by_idle = [], False
    for row in rows:
        if row["role"] in ("user", "idle"):
            prompted_by_idle = row["role"] == "idle"
        if not (row["role"] == "latency" and prompted_by_idle):
            kept.append(row)
    return kept


def build_turns(rows: list[dict]) -> list[Turn]:
    turns: list[Turn] = []
    idle_text = None  # câu nhắc khi im lặng được ghi thêm một lần ở role=assistant
    for row in without_idle_latency(rows):
        role = row["role"]
        if role == "idle":
            idle_text = row["text"]
        elif role == "assistant" and row["text"] == idle_text:
            continue
        if role == "user":
            turns.append(Turn(question=row["text"]))
        elif not turns or row.get("greeting") or row.get("idle"):
            continue  # câu chào, câu nhắc khi im lặng: không thuộc lượt nào
        elif role == "tool":
            turns[-1].found = bool(turns[-1].found) or row["found"]
        elif role == "latency" and turns[-1].latency is None:
            turns[-1].latency = row["seconds"]
        elif role == "assistant":
            turns[-1].answer = f"{turns[-1].answer} {row['text']}".strip()
            turns[-1].interrupted |= bool(row.get("interrupted"))
    return turns


def summarize(rows: list[dict]) -> Summary:
    turns = build_turns(rows)
    measured = [r for r in without_idle_latency(rows) if r["role"] == "latency"]
    seconds = [r["seconds"] for r in measured]
    totals: dict[str, float] = {}
    for row in measured:
        for stage, secs in row.get("stages", {}).items():
            totals[stage] = totals.get(stage, 0.0) + secs
    return Summary(
        turns=len(turns),
        measured=len(seconds),
        mean=sum(seconds) / len(seconds) if seconds else None,
        p90=percentile(seconds, 90) if seconds else None,
        interrupted=sum(t.interrupted for t in turns),
        stages={k: v / len(measured) for k, v in totals.items()},
    )


def make_latency_observer(transcript: TranscriptLogger, **kwargs):
    """Observer Pipecat ghi latency từng lượt vào transcript."""
    from pipecat.observers.user_bot_latency_observer import MeasuredFrom, UserBotLatencyObserver

    observer = UserBotLatencyObserver(**kwargs)

    @observer.event_handler("on_latency_breakdown")
    async def on_latency_breakdown(_observer, breakdown):
        # Câu chào tính từ lúc client kết nối, không phải một lượt hỏi đáp.
        if breakdown.measured_from is not MeasuredFrom.USER_SILENCE:
            return
        stages: dict[str, float] = {}
        for part in breakdown.contributions:
            stages[part.label] = round(stages.get(part.label, 0.0) + part.duration_secs, 3)
        seconds = round(breakdown.total_secs, 3)
        transcript.write("latency", f"{seconds:.3f}s", seconds=seconds, stages=stages)

    return observer
