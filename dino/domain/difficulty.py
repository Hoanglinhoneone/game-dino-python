"""Độ khó tăng dần: tốc độ theo điểm và bộ thả vật cản theo đợt."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Generic, List, Optional, Sequence, Tuple, TypeVar

from . import config as C

T = TypeVar("T")


def scroll_speed(score: int) -> float:
    """Giữ tốc độ khởi đầu tới WARMUP_SCORE, tăng đều tới MAX_SPEED rồi giữ trần."""
    if score <= C.WARMUP_SCORE:
        return float(C.SCROLL_SPEED)
    progress = min(1.0, (score - C.WARMUP_SCORE) / (C.MAX_SPEED_SCORE - C.WARMUP_SCORE))
    return C.SCROLL_SPEED + progress * (C.MAX_SPEED - C.SCROLL_SPEED)


@dataclass(frozen=True)
class Wave(Generic[T]):
    from_score: int
    per_wave: Tuple[int, int]
    interval: int           # frame giữa 2 đợt
    choices: Tuple[T, ...]  # tầng bay / độ cao được phép ở mức này


class WaveSpawner(Generic[T]):
    """Mỗi `interval` frame thả một đợt; mức đang áp dụng là mức cuối cùng có
    `from_score` <= điểm hiện tại. Đợt đầu tiên ra ngay khi vừa mở khóa."""

    def __init__(self, waves: Sequence[Wave[T]], rng: random.Random) -> None:
        self.waves = sorted(waves, key=lambda w: w.from_score)
        self.rng = rng
        self._since_last: Optional[int] = None  # None = chưa thả đợt nào

    def current(self, score: int) -> Optional[Wave[T]]:
        active = [w for w in self.waves if score >= w.from_score]
        return active[-1] if active else None

    def tick(self, score: int) -> List[T]:
        wave = self.current(score)
        if wave is None:
            return []
        if self._since_last is not None:
            self._since_last += 1
            if self._since_last < wave.interval:
                return []
        self._since_last = 0
        count = min(self.rng.randint(*wave.per_wave), len(wave.choices))
        return self.rng.sample(list(wave.choices), count)


def waves_from_config(rows: Sequence[tuple]) -> List[Wave]:
    return [Wave(from_score, per_wave, interval, tuple(choices))
            for from_score, per_wave, interval, choices in rows]
