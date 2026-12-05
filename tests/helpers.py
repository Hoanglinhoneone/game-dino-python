"""Đồ dùng chung cho test: kích thước ảnh thật đọc thẳng từ header PNG, không cần pygame."""
import random
import struct
from pathlib import Path
from typing import Dict, Tuple

from dino.domain.world import World

ASSETS = Path(__file__).resolve().parent.parent / "assets"


class PngSizes:
    def __init__(self) -> None:
        self._sizes: Dict[str, Tuple[int, int]] = {}
        for path in ASSETS.glob("*.png"):
            with path.open("rb") as f:
                header = f.read(24)
            self._sizes[path.stem] = struct.unpack(">II", header[16:24])

    def size(self, sprite: str) -> Tuple[int, int]:
        return self._sizes[sprite]


SIZES = PngSizes()


def new_world(seed: int = 0) -> World:
    return World(SIZES, random.Random(seed))


def clear_hazards(world: World) -> None:
    """Đẩy mọi thứ nguy hiểm thật xa để test một luật riêng lẻ."""
    for hazard in world.hazards():
        hazard.x = 10_000
    world.birds.clear()
    world.meteors.clear()
