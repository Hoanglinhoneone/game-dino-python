"""Dữ liệu cho một khung hình: phần vẽ chỉ cần đọc cái này, không chạm vào World."""
from __future__ import annotations

import enum
from dataclasses import dataclass
from typing import Optional, Tuple

from ..domain import sprites


class Phase(enum.Enum):
    MENU = "menu"
    PLAYING = "playing"
    GAME_OVER = "game_over"


@dataclass(frozen=True)
class SpriteView:
    sprite: str
    x: int
    y: int


@dataclass(frozen=True)
class GameOverView:
    """Hộp thoại khi thua."""
    score: int
    high_score: int
    new_record: bool
    can_restart: bool        # mở khóa Space sau một nhịp, tránh lỡ tay bấm nhảy


@dataclass(frozen=True)
class HudView:
    phase: Phase
    score: int
    high_score: int
    coin: int = 0
    fire: int = 0
    gun: int = 0
    sandal: int = 0
    game_over: Optional[GameOverView] = None
    paused: bool = False
    muted: bool = False


@dataclass(frozen=True)
class FrameView:
    sprites: Tuple[SpriteView, ...]
    hud: HudView


# Cảnh đứng yên ở màn chờ và màn thua
IDLE_SCENE: Tuple[SpriteView, ...] = (
    SpriteView(sprites.BG_FAR, 0, 0),
    SpriteView(sprites.BG_NEAR, 0, 0),
    SpriteView(sprites.DINO_IDLE, 14, 190),  # sát mép trái, chừa chỗ cho bảng phím
    SpriteView(sprites.TREE_BIG, 480, 200),
    SpriteView(sprites.TREE_MEDIUM, 250, 250),
    SpriteView(sprites.CLOUDS[0], 500, 30),
    SpriteView(sprites.CLOUDS[1], 300, 20),
    SpriteView(sprites.CLOUDS[2], 30, 20),
    SpriteView(sprites.DINO_FAKE, 350, 200),
    SpriteView(sprites.SKULL, 350, 250),
    SpriteView(sprites.ROCK, 460, 270),
    SpriteView(sprites.EGGS, 400, 230),
    SpriteView(sprites.METEOR_STATIC, 450, 50),
)
