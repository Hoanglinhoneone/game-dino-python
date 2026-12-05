"""Tạo icon app (.icns cho macOS, .ico cho Windows) từ sprite khủng long có sẵn.

Phóng to kiểu "điểm ảnh" (không làm mờ) cho hợp phong cách pixel art.
Chạy: .venv/bin/python packaging/make_icon.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

import pygame

ROOT = Path(__file__).resolve().parent.parent
SPRITE = ROOT / "assets" / "dino6.png"
OUT = ROOT / "packaging" / "build"
ICNS_SIZES = (16, 32, 128, 256, 512)
ICO_SIZE = 256
PADDING = 0.12  # chừa lề quanh khủng long, tính theo cạnh icon


def square_icon(sprite: pygame.Surface, side: int) -> pygame.Surface:
    inner = int(side * (1 - 2 * PADDING))
    scale = inner / max(sprite.get_size())
    size = (max(1, round(sprite.get_width() * scale)), max(1, round(sprite.get_height() * scale)))
    icon = pygame.Surface((side, side), pygame.SRCALPHA)
    scaled = pygame.transform.scale(sprite, size)  # nearest-neighbour: giữ cạnh pixel sắc
    icon.blit(scaled, scaled.get_rect(center=(side // 2, side // 2)))
    return icon


def main() -> None:
    pygame.init()
    sprite = pygame.image.load(str(SPRITE))
    OUT.mkdir(parents=True, exist_ok=True)
    pygame.image.save(square_icon(sprite, ICO_SIZE), str(OUT / "icon.png"))
    if sys.platform == "darwin":
        with tempfile.TemporaryDirectory() as tmp:
            iconset = Path(tmp) / "icon.iconset"
            iconset.mkdir()
            for size in ICNS_SIZES:
                pygame.image.save(square_icon(sprite, size), str(iconset / f"icon_{size}x{size}.png"))
                pygame.image.save(square_icon(sprite, size * 2),
                                  str(iconset / f"icon_{size}x{size}@2x.png"))
            subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(OUT / "icon.icns")],
                           check=True)
    print("icon:", *sorted(p.name for p in OUT.glob("icon.*")))


if __name__ == "__main__":
    main()
