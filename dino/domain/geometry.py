"""Hình học tối thiểu cho va chạm, thay cho pygame.Rect ở tầng domain."""
from dataclasses import dataclass
from typing import Protocol, Tuple


@dataclass(frozen=True)
class Box:
    x: float
    y: float
    w: float
    h: float

    def intersects(self, other: "Box") -> bool:
        """Giống pygame.Rect.colliderect: chạm cạnh không tính, box rỗng không va chạm."""
        if self.w <= 0 or self.h <= 0 or other.w <= 0 or other.h <= 0:
            return False
        return (self.x < other.x + other.w and other.x < self.x + self.w
                and self.y < other.y + other.h and other.y < self.y + self.h)


class SpriteSizes(Protocol):
    """Port: domain cần kích thước ảnh để tính hitbox; tầng ngoài cung cấp."""

    def size(self, sprite: str) -> Tuple[int, int]:
        ...
