"""Hỏi bot bằng giọng máy để đo lặp lại được, không cần mic.

Chạy ``run_bot`` thật (VAD, smart-turn, STT, LLM, TTS thật), chỉ thay mic/loa bằng bản giả: câu
hỏi do Piper đọc rồi đưa vào pipeline đúng tốc độ thật. Giọng máy sạch và không có tiếng ồn, nên
STT ở đây dễ hơn giọng người. Chữ bot nghe được và latency vẫn là số đo thật, lấy từ transcript.

    python eval/voice_sim.py eval                # 36 câu của eval/questions.json
    VAD_STOP_SECS=0.6 python eval/voice_sim.py tuning   # 5 câu, 2 câu có ngập ngừng
    python eval/voice_sim.py bargein             # hỏi chen khi bot đang nói
    python eval/voice_sim.py idle                # hỏi một câu rồi im lặng
"""

from __future__ import annotations

import argparse
import asyncio
import io
import json
import re
import time
import wave
from pathlib import Path
from types import SimpleNamespace

from pipecat.audio.utils import create_file_resampler
from pipecat.frames.frames import InputAudioRawFrame
from pipecat.transports.base_input import BaseInputTransport
from pipecat.transports.base_output import BaseOutputTransport
from pipecat.transports.base_transport import TransportParams

import voice_agent.bot as bot
from voice_agent.config import PROJECT_ROOT, load_config
from voice_agent.services import build_tts
from voice_agent.transcript import TranscriptLogger, read_transcript

RATE = 16000
CHUNK = RATE // 50 * 2  # 20 ms, PCM 16-bit
GAP_SECS = 18  # giãn cách tối thiểu giữa hai câu, để không vượt giới hạn token mỗi phút của Groq
QUESTIONS_PER_SESSION = 3

# Câu gõ không dấu trong bộ eval được đọc thành câu có dấu.
SPOKEN = {
    "lam can cuoc o dau vay": "làm căn cước ở đâu vậy",
    "huong dan xin cap lai tren vneid": "hướng dẫn xin cấp lại trên VNeID",
    "cccd gan chip cu con xai duoc khong": "căn cước công dân gắn chíp cũ còn xài được không",
    "can cuoc dien tu dung de lam gi": "căn cước điện tử dùng để làm gì",
}
# "[0.5]" = ngập ngừng 0.5 giây giữa câu.
TUNING = [
    "mấy tuổi phải đi làm căn cước",
    "đổi thẻ căn cước [0.5] hết bao nhiêu tiền",
    "em lỡ làm mất căn cước rồi [0.9] giờ làm lại ở đâu",
    "số định danh có bao nhiêu chữ số",
    "thủ tục đăng ký kết hôn cần giấy tờ gì",
]


def silence(secs: float) -> bytes:
    return b"\0\0" * int(RATE * secs)


class Speaker:
    """Đọc câu hỏi bằng chính giọng Piper trong cấu hình."""

    def __init__(self, tts):
        self._voice = next(v for v in vars(tts).values() if type(v).__name__ == "PiperVoice")

    async def pcm(self, text: str) -> bytes:
        out = b""
        for part in re.split(r"(\[[\d.]+\])", text):
            if part.startswith("["):
                out += silence(float(part[1:-1]))
            elif part.strip():
                buf = io.BytesIO()
                with wave.open(buf, "wb") as w:
                    self._voice.synthesize_wav(part.strip(), w)
                buf.seek(0)
                with wave.open(buf) as w:
                    raw, rate = w.readframes(w.getnframes()), w.getframerate()
                out += await create_file_resampler().resample(raw, rate, RATE)
        return out


class FakeMic(BaseInputTransport):
    """Phát im lặng liên tục; ``say`` chèn giọng nói vào luồng."""

    def __init__(self, params):
        super().__init__(params)
        self._queue = b""
        self.ready = asyncio.Event()

    async def start(self, frame):
        await super().start(frame)
        await self.set_transport_ready(frame)
        self.create_task(self._feed())

    async def _feed(self):
        self.ready.set()
        start, sent = time.perf_counter(), 0
        while True:
            chunk, self._queue = self._queue[:CHUNK], self._queue[CHUNK:]
            await self.push_audio_frame(InputAudioRawFrame(chunk.ljust(CHUNK, b"\0"), RATE, 1))
            sent += 1
            await asyncio.sleep(max(0, start + sent * 0.02 - time.perf_counter()))

    async def say(self, pcm: bytes):
        self._queue = pcm
        while self._queue:
            await asyncio.sleep(0.02)


class FakeSpeaker(BaseOutputTransport):
    """Nhận audio bot nói và "phát" đúng tốc độ thật."""

    def __init__(self, params):
        super().__init__(params)
        self._until = 0.0
        self.first = self.last = 0.0  # lúc bắt đầu / gần nhất có tiếng, kể từ reset()

    def reset(self):
        self.first = self.last = 0.0

    async def start(self, frame):
        await super().start(frame)
        await self.set_transport_ready(frame)

    async def write_audio_frame(self, frame):
        now = time.perf_counter()
        self.last = now
        self.first = self.first or now
        self._until = max(self._until, now) + len(frame.audio) / 2 / frame.sample_rate
        await asyncio.sleep(max(0, self._until - now))
        return True

    async def wait_spoken(self, timeout=30.0, quiet=3.0):
        """Chờ tới khi bot đã nói và im ``quiet`` giây. False nếu bot không nói gì."""
        end = time.perf_counter() + timeout
        while time.perf_counter() < end or self.last:
            if self.last and time.perf_counter() - self.last > quiet:
                return True
            await asyncio.sleep(0.05)
        return False


class FakeTransport:
    def __init__(self):
        params = TransportParams(
            audio_in_enabled=True, audio_out_enabled=True, audio_in_sample_rate=RATE
        )
        self.mic, self.speaker = FakeMic(params), FakeSpeaker(params)

    def input(self):
        return self.mic

    def output(self):
        return self.speaker

    def event_handler(self, _name):
        return lambda fn: fn


async def run_session(cfg, log_dir: Path, script) -> Path:
    """Chạy một phiên bot; ``script(mic, speaker, log)`` đóng vai người dùng."""
    transport, logs = FakeTransport(), []

    def make_log(session_id):
        logs.append(TranscriptLogger(session_id, log_dir=log_dir))
        return logs[-1]

    def warm_tts(cfg):
        # Câu đầu tiên của Piper luôn chậm; khi chạy thật câu chào đã làm nóng giúp.
        tts = build_tts(cfg)
        with wave.open(io.BytesIO(), "wb") as w:
            Speaker(tts)._voice.synthesize_wav("xin chào", w)
        return tts

    bot.TranscriptLogger, bot.build_tts = make_log, warm_tts
    session = asyncio.create_task(bot.run_bot(transport, SimpleNamespace(handle_sigint=False), cfg))
    ready = asyncio.create_task(transport.mic.ready.wait())
    await asyncio.wait({session, ready}, return_when=asyncio.FIRST_COMPLETED, timeout=60)
    await asyncio.sleep(1.5)
    await script(transport.mic, transport.speaker, logs[0], session)
    session.cancel()
    await asyncio.gather(session, return_exceptions=True)
    return logs[0].path


def ask_all(voice: Speaker, questions: list[str]):
    async def script(mic, speaker, log, _session):
        for question in questions:
            pcm = await voice.pcm(SPOKEN.get(question, question))
            start = time.perf_counter()
            log.write("sim", question)
            speaker.reset()
            await mic.say(pcm)
            answered = await speaker.wait_spoken()
            rows = read_transcript(log.path)
            last = max(i for i, r in enumerate(rows) if r["role"] == "sim")
            heard = [r["text"] for r in rows[last:] if r["role"] == "user"]
            log.write("sim_result", "ok" if answered else "không trả lời", user_turns=len(heard))
            print(f"- {question}\n    {heard} {'' if answered else 'KHÔNG TRẢ LỜI'}", flush=True)
            await asyncio.sleep(max(0, GAP_SECS - (time.perf_counter() - start)))

    return script


def barge_in(voice: Speaker):
    async def script(mic, speaker, log, _session):
        first = await voice.pcm("mất thẻ căn cước thì làm lại ở đâu")
        second = await voice.pcm("thôi cho mình hỏi số định danh có mấy chữ số")
        speaker.reset()
        await mic.say(first)
        while not speaker.first:
            await asyncio.sleep(0.02)
        await asyncio.sleep(2)
        log.write("sim", "chen ngang sau 2 giây")
        await mic.say(second)
        speaker.reset()
        await speaker.wait_spoken()

    return script


def go_idle(voice: Speaker):
    async def script(mic, _speaker, _log, session):
        await mic.say(await voice.pcm("số định danh có bao nhiêu chữ số"))
        await asyncio.wait({session}, timeout=90)  # bot phải tự đóng phiên

    return script


async def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("suite", choices=["eval", "tuning", "bargein", "idle"])
    parser.add_argument("--out", type=Path, default=PROJECT_ROOT / "logs" / "sim")
    args = parser.parse_args()
    cfg = load_config()
    cfg.validate()
    voice = Speaker(build_tts(cfg))
    print(cfg.tuning_label(), flush=True)

    if args.suite == "bargein":
        scripts = [barge_in(voice)]
    elif args.suite == "idle":
        scripts = [go_idle(voice)]
    else:
        questions = TUNING
        if args.suite == "eval":
            cases = json.loads((PROJECT_ROOT / "eval/questions.json").read_text(encoding="utf-8"))
            questions = [c["question"] for c in cases]
        step = QUESTIONS_PER_SESSION
        scripts = [ask_all(voice, questions[i : i + step]) for i in range(0, len(questions), step)]
    for script in scripts:
        print("transcript:", await run_session(cfg, args.out, script), flush=True)


if __name__ == "__main__":
    asyncio.run(main())
