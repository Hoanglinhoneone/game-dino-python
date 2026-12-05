"""Nạp toàn bộ ảnh trong assets/ một lần, tra theo tên sprite.

Cài đặt port `SpriteSizes` của domain. Ảnh được `convert_alpha()` để blit nhanh.
"""
from pathlib import Path
from typing import Dict, Tuple

import pygame


class ImageStore:
    def __init__(self, folder: Path) -> None:
        """Phải gọi sau `pygame.display.set_mode` (convert_alpha cần màn hình)."""
        self._images: Dict[str, pygame.Surface] = {
            path.stem: pygame.image.load(str(path)).convert_alpha()
            for path in sorted(folder.glob("*.png"))
        }

    def get(self, sprite: str) -> pygame.Surface:
        try:
            return self._images[sprite]
        except KeyError:
            raise KeyError(f"Không có ảnh assets/{sprite}.png") from None

    def size(self, sprite: str) -> Tuple[int, int]:
        return self.get(sprite).get_size()
