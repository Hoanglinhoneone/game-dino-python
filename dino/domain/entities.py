"""Các đối tượng trong màn chơi. Mỗi đối tượng tự giữ vị trí, trạng thái và
animation của mình; `update()` tiến 1 frame. Không đối tượng nào tự vẽ:
chúng chỉ cho biết `sprite` (tên ảnh) và `position`.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Sequence, Tuple

from . import config as C
from . import sprites
from .inventory import Ammo


class Animation:
    """Chạy lần lượt qua các frame; `tick()` trả về True khi vừa hết một vòng."""

    def __init__(self, frames: sprites.Frames) -> None:
        self.frames = frames
        self.index = 0

    @property
    def frame(self) -> str:
        return self.frames[self.index]

    def tick(self) -> bool:
        self.index += 1
        if self.index >= len(self.frames):
            self.index = 0
            return True
        return False

    def reset(self) -> None:
        self.index = 0


class Body:
    """Thứ có hình trên màn chơi: tên sprite + vị trí góc trên trái."""

    x: float
    y: float
    hitbox_inset = 0.0  # tỉ lệ cắt bớt mỗi cạnh của hitbox so với ảnh

    @property
    def sprite(self) -> str:
        raise NotImplementedError

    @property
    def position(self) -> Tuple[float, float]:
        return self.x, self.y


@dataclass
class Static(Body):
    name: str
    x: float
    y: float

    @property
    def sprite(self) -> str:
        return self.name


# ---------------------------------------------------------------- Khủng long
class Dino(Body):
    def __init__(self) -> None:
        self.x, self.y = C.DINO_X, C.GROUND_Y
        self.walk = Animation(sprites.DINO_WALK)
        self.duck_anim = Animation(sprites.DINO_DUCK)
        self.jumping = False
        self.double_jumping = False
        self.ducking = False
        self._owes_coin = False  # đã nhảy đôi: trừ xu khi bắt đầu rơi xuống

    @property
    def on_ground(self) -> bool:
        return self.y == C.GROUND_Y and not self.jumping

    @property
    def sprite(self) -> str:
        return self.duck_anim.frame if self.ducking else self.walk.frame

    @property
    def position(self) -> Tuple[float, float]:
        return self.x, (C.DUCK_Y if self.ducking else self.y)

    def jump(self) -> bool:
        if self.y != C.GROUND_Y:
            return False
        self.jumping = True
        return True

    def double_jump(self, coins: int) -> bool:
        if coins < 1 or not C.JUMP_PEAK_Y < self.y < C.GROUND_Y:
            return False
        self.double_jumping = True
        self._owes_coin = True
        return True

    def duck(self) -> None:
        """Cúi 26 frame; bấm tiếp khi đang cúi thì cúi thêm từ đầu."""
        if self.ducking or self.on_ground:
            self.ducking = True
            self.duck_anim.reset()

    def update(self) -> bool:
        """Tiến 1 frame. Trả về True khi cú nhảy đôi kết thúc (cần trừ 1 xu)."""
        if self.ducking:
            if self.duck_anim.tick():
                self.ducking = False
            return False

        self.walk.tick()
        if self.jumping and self.y >= C.JUMP_PEAK_Y:
            self.y -= C.FALL_SPEED
        else:
            self.jumping = False
        if self.double_jumping and self.y >= C.DOUBLE_JUMP_PEAK_Y:
            self.y -= C.FALL_SPEED
        else:
            self.double_jumping = False

        spent_coin = False
        if self.y < C.GROUND_Y and not self.jumping and not self.double_jumping:
            if self._owes_coin:
                self._owes_coin = False
                spent_coin = True
            self.y = min(self.y + C.FALL_SPEED, C.GROUND_Y)
        return spent_coin


# ---------------------------------------------------------------- Vật cản
class Hazard(Body):
    """Chạm vào là chết. Bị vũ khí đánh trúng thì `knocked`, hết nguy hiểm."""

    knocked = False

    @property
    def dangerous(self) -> bool:
        return not self.knocked

    def knock(self) -> None:
        self.knocked = True


class Tree(Hazard):
    """Cây xương rồng. Bị hạ thì rơi xuống dưới rồi quay lại vòng sau."""

    def __init__(self, variants: Sequence[str], lane: Tuple[int, int, int],
                 rng: random.Random) -> None:
        self.variants = variants
        self.rng = rng
        self.x, self.respawn_at, self.respawn_x = lane
        self.y = C.TREE_Y
        self.name = rng.choice(variants)

    @property
    def sprite(self) -> str:
        return self.name

    def update(self, speed: float) -> None:
        if self.knocked:
            self.y += C.FALL_SPEED
            if self.y >= C.KNOCKED_OFF_Y:
                self.knocked = False
                self.x, self.y = C.KNOCKED_RESET_X, C.TREE_Y
            return
        self.x -= speed
        if self.x <= self.respawn_at:
            self.x = self.respawn_x
            self.name = self.rng.choice(self.variants)


class Bird(Hazard):
    """Chim bay qua một lần rồi biến mất (`gone`).
    Tầng "high" lượn trên cao, chỉ trúng khi đang nhảy; "head" ngang đầu
    (phải cúi); "low" sát đất (phải nhảy)."""

    def __init__(self, lane: str) -> None:
        self.anim = Animation(sprites.BIRD)
        self.lane = lane
        self.x, self.y = C.BIRD_SPAWN_X, C.BIRD_LANE_Y[lane]
        self.rising = True

    @property
    def sprite(self) -> str:
        return self.anim.frame

    @property
    def gone(self) -> bool:
        return self.x < C.BIRD_EXIT_X

    @property
    def on_ground_layer(self) -> bool:
        return self.lane != "high"

    def update(self, speed: float) -> None:
        self.anim.tick()
        self.x -= speed
        if self.lane != "high":
            return
        self.y += -C.BIRD_BOB_SPEED if self.rising else C.BIRD_BOB_SPEED
        if self.y <= C.BIRD_MIN_Y:
            self.rising = False
        if self.y >= C.BIRD_MAX_Y:
            self.rising = True


class Kunai(Hazard):
    """Phi tiêu bay ngang tầm đầu: cúi để né. Bị dép trúng thì bay vọt lên."""

    on_ground_layer = True

    def __init__(self) -> None:
        self.anim = Animation(sprites.KUNAI)
        self.x, self.y = C.KUNAI_START

    @property
    def sprite(self) -> str:
        return self.anim.frame

    def update(self, speed: float) -> None:
        self.anim.tick()
        if self.knocked:
            self.y -= C.FALL_SPEED
        else:
            self.x -= speed
        if self.x < C.KUNAI_EXIT_X:
            self.x = C.KUNAI_RESPAWN_X
        if self.y <= 0:
            self.knocked = False
            self.x, self.y = C.KUNAI_KNOCKED_RESET_X, C.KUNAI_START[1]


class Meteor(Hazard):
    """Thiên thạch rơi chéo, bay ngang cột của khủng long (x = DINO_X) ở độ cao
    `cross_y` sau đúng METEOR_LEAD_FRAMES frame. Bay khỏi màn thì `gone`."""

    hitbox_inset = C.METEOR_HITBOX_INSET

    def __init__(self, frames: sprites.Frames, cross_y: int) -> None:
        self.anim = Animation(frames)
        self.cross_y = cross_y
        dx, dy = C.METEOR_VELOCITY
        self.x = C.DINO_X - dx * C.METEOR_LEAD_FRAMES
        self.y = cross_y - dy * C.METEOR_LEAD_FRAMES

    @property
    def sprite(self) -> str:
        return self.anim.frame

    @property
    def needs_duck(self) -> bool:
        return self.cross_y > C.METEOR_STAND_SAFE_Y

    @property
    def gone(self) -> bool:
        return self.x <= C.METEOR_OUT_X or self.y >= C.METEOR_OUT_Y

    def update(self) -> None:
        self.anim.tick()
        dx, dy = C.METEOR_VELOCITY
        self.x += dx
        self.y += dy


# ---------------------------------------------------------------- Đồ nhặt
class Drifter(Body):
    """Trôi sang trái, ra khỏi màn thì quay lại ở độ cao ngẫu nhiên."""

    def __init__(self, start: Tuple[int, int], respawn: Tuple[int, int],
                 rng: random.Random) -> None:
        self.x, self.y = start
        self.respawn_at, self.respawn_x = respawn
        self.rng = rng

    def update(self, speed: float) -> None:
        self.x -= speed
        if self.x < self.respawn_at:
            self.x = self.respawn_x
            self.y = self.rng.randint(*C.PICKUP_Y_RANGE)
            self._on_respawn()

    def _on_respawn(self) -> None:
        pass

    def collect(self) -> Ammo:
        self.x = C.COLLECTED_X
        return self.ammo

    @property
    def ammo(self) -> Ammo:
        raise NotImplementedError


class Coin(Drifter):
    """Đồng xu: +1 lượt nhảy đôi."""

    def __init__(self, rng: random.Random) -> None:
        super().__init__(C.COIN_START, C.COIN_RESPAWN, rng)
        self.anim = Animation(sprites.COIN)

    @property
    def sprite(self) -> str:
        return self.anim.frame

    @property
    def ammo(self) -> Ammo:
        return Ammo.COIN

    def update(self, speed: float) -> None:
        self.anim.tick()
        super().update(speed)


class WeaponCrate(Drifter):
    """Hộp vũ khí: +1 lượt súng, dép hoặc lửa."""

    ICONS = {Ammo.GUN: sprites.GUN_ICON, Ammo.SANDAL: sprites.SANDAL_ICON,
             Ammo.FIRE: sprites.FIRE_ICON}

    def __init__(self, rng: random.Random) -> None:
        super().__init__(C.ITEM_START, C.ITEM_RESPAWN, rng)
        self._ammo = Ammo.GUN

    @property
    def sprite(self) -> str:
        return self.ICONS[self._ammo]

    @property
    def ammo(self) -> Ammo:
        return self._ammo

    def _on_respawn(self) -> None:
        self._ammo = self.rng.choice(list(self.ICONS))
