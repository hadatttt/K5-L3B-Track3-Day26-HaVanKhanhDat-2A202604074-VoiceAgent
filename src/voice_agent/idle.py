"""Xử lý khi người dùng im lặng (bài nâng cao D).

Lần 1: hỏi còn cần gì không. Lần 2 liên tiếp: chào và kết thúc phiên. Người dùng nói lại thì đếm
lại từ đầu. Logic thuần Python để test offline; ``bot.py`` nối vào ``on_user_turn_idle``.
"""

from __future__ import annotations

from dataclasses import dataclass

IDLE_PROMPT = {
    "vi": "Bạn còn câu hỏi nào không?",
    "en": "Do you have any other questions?",
}
IDLE_GOODBYE = {
    "vi": "Mình xin phép kết thúc cuộc trò chuyện. Cảm ơn bạn, hẹn gặp lại!",
    "en": "I'll end our conversation here. Thank you and goodbye!",
}


@dataclass(frozen=True)
class IdleAction:
    text: str
    end: bool


class IdlePolicy:
    def __init__(self, language: str = "vi"):
        self._language = language if language in IDLE_PROMPT else "en"
        self._count = 0

    def on_user_spoke(self) -> None:
        self._count = 0

    def on_idle(self) -> IdleAction:
        self._count += 1
        if self._count == 1:
            return IdleAction(IDLE_PROMPT[self._language], end=False)
        return IdleAction(IDLE_GOODBYE[self._language], end=True)
