"""Số lượt nhảy đôi và đạn của từng vũ khí."""
import enum
from dataclasses import dataclass

from . import config as C


class Ammo(enum.Enum):
    COIN = "coin"      # nhảy đôi
    FIRE = "fire"
    GUN = "gun"
    SANDAL = "sandal"


@dataclass
class Inventory:
    coin: int = C.START_AMMO
    fire: int = C.START_AMMO
    gun: int = C.START_AMMO
    sandal: int = C.START_AMMO

    def count(self, ammo: Ammo) -> int:
        return getattr(self, ammo.value)

    def add(self, ammo: Ammo, amount: int = 1) -> None:
        setattr(self, ammo.value, self.count(ammo) + amount)

    def take(self, ammo: Ammo) -> bool:
        if self.count(ammo) < 1:
            return False
        self.add(ammo, -1)
        return True
