"""Port: những gì tầng application cần từ bên ngoài, được tầng ngoài cài đặt."""
from __future__ import annotations

import enum
from typing import Protocol


class Sound(enum.Enum):
    JUMP = "jump"
    DIE = "die"      # tiếng va chạm + nhạc thua


class SoundPlayer(Protocol):
    def play(self, sound: Sound) -> None:
        ...


class SilentSoundPlayer:
    """Không phát gì: dùng khi tắt âm thanh hoặc trong test."""

    def play(self, sound: Sound) -> None:
        pass


class HighScoreStore(Protocol):
    """Nơi giữ kỷ lục giữa các lần mở game."""

    def load(self) -> int:
        ...

    def save(self, score: int) -> None:
        ...


class InMemoryHighScoreStore:
    """Giữ kỷ lục trong RAM: dùng trong test hoặc khi không cần lưu."""

    def __init__(self, score: int = 0) -> None:
        self.score = score

    def load(self) -> int:
        return self.score

    def save(self, score: int) -> None:
        self.score = score
