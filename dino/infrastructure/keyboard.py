"""Đổi phím bấm thành `Command`. Muốn đổi phím chỉ sửa bảng KEYMAP."""
from typing import Optional

import pygame

from ..application.commands import Command

KEYMAP = {
    pygame.K_SPACE: Command.START_OR_JUMP,
    pygame.K_UP: Command.JUMP,
    pygame.K_d: Command.DOUBLE_JUMP,
    pygame.K_DOWN: Command.DUCK,
    pygame.K_RIGHT: Command.BREATHE_FIRE,
    pygame.K_s: Command.SHOOT,
    pygame.K_LEFT: Command.THROW_SANDAL,
    pygame.K_p: Command.TOGGLE_PAUSE,
    pygame.K_m: Command.TOGGLE_MUTE,
    pygame.K_ESCAPE: Command.QUIT,
}


def to_command(event: pygame.event.Event) -> Optional[Command]:
    if event.type != pygame.KEYDOWN:
        return None
    return KEYMAP.get(event.key)
