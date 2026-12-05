"""Phông nền chạy: nền gần cuộn, mây trôi, đồ trang trí sát đất. Không va chạm."""
import random
from typing import List

from . import config as C
from . import sprites
from .entities import Body, Static


class Scenery:
    def __init__(self, rng: random.Random) -> None:
        self.rng = rng
        self.ground_offset = 0
        self.clouds = [Static(name, x, y) for name, (x, y, _) in zip(sprites.CLOUDS, C.CLOUDS)]
        self.cloud_exit_x = [exit_x for _, _, exit_x in C.CLOUDS]
        self.decor = Static(sprites.DECOR[0], *C.DECOR_START)

    def update(self, speed: float) -> None:
        self.ground_offset -= speed
        if self.ground_offset <= -C.SCREEN_WIDTH:
            self.ground_offset += C.SCREEN_WIDTH

        self.decor.x -= speed
        if self.decor.x < C.DECOR_EXIT_X:
            self.decor.x = C.DECOR_RESET_X
            self.decor.y = self.rng.randint(*C.DECOR_Y_RANGE)
            self.decor.name = self.rng.choice(sprites.DECOR)

        for cloud, exit_x in zip(self.clouds, self.cloud_exit_x):
            cloud.x -= C.CLOUD_SPEED
            if cloud.x < exit_x:
                cloud.x = C.CLOUD_RESET_X

    def bodies(self) -> List[Body]:
        """Theo thứ tự vẽ: nền xa, 2 mảnh nền gần nối nhau, đồ trang trí, mây."""
        return [
            Static(sprites.BG_FAR, 0, 0),
            Static(sprites.BG_NEAR, self.ground_offset, 0),
            Static(sprites.BG_NEAR, self.ground_offset + C.SCREEN_WIDTH, 0),
            self.decor,
            *self.clouds,
        ]
