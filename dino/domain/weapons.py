"""Vũ khí: phun lửa, súng, ném dép. Mỗi lần dùng tốn 1 đạn ngay khi bắn.

Vũ khí chỉ tự di chuyển; việc trúng cái gì do World quyết định rồi gọi `on_hit()`.
"""
from typing import Tuple

from . import config as C
from . import sprites
from .entities import Animation, Body
from .inventory import Ammo


class Weapon(Body):
    ammo: Ammo

    def __init__(self, frames: sprites.Frames, start: Tuple[int, int]) -> None:
        self.anim = Animation(frames)
        self.start = start
        self.x, self.y = start
        self.active = False

    @property
    def sprite(self) -> str:
        return self.anim.frame

    def trigger(self) -> None:
        self.active = True
        self.anim.reset()
        self.x, self.y = self.start

    def cancel(self) -> None:
        self.active = False

    def update(self, speed: float) -> None:
        if not self.active:
            return
        self._move(speed)
        if self.anim.tick():  # hết tầm
            self.active = False

    def _move(self, speed: float) -> None:
        pass

    def on_hit(self) -> None:
        pass


class FireBreath(Weapon):
    """Phun lửa trước mặt; đốt mọi cây chạm vào cho tới khi tắt."""

    ammo = Ammo.FIRE

    def __init__(self) -> None:
        super().__init__(sprites.FIRE_BREATH, C.FIRE_POS)


class Gun(Weapon):
    """Viên đạn bay thẳng, trúng cây đầu tiên thì biến mất."""

    ammo = Ammo.GUN

    def __init__(self) -> None:
        super().__init__(sprites.GUN_BULLET, C.GUN_START)

    def _move(self, speed: float) -> None:
        self.x += speed

    def on_hit(self) -> None:
        self.active = False


class Sandal(Weapon):
    """Dép bay thẳng; trúng cây/phi tiêu thì rơi xuống."""

    ammo = Ammo.SANDAL

    def __init__(self) -> None:
        super().__init__(sprites.SANDAL_SPIN, C.SANDAL_START)
        self.dropped = False

    def trigger(self) -> None:
        super().trigger()
        self.dropped = False

    def _move(self, speed: float) -> None:
        if self.dropped:
            self.y += C.FALL_SPEED
        else:
            self.x += speed

    def on_hit(self) -> None:
        self.dropped = True
