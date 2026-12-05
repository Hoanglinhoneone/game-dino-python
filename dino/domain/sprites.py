"""Tên sprite (= tên file ảnh trong assets/, bỏ đuôi .png) và nhịp animation.

Domain chỉ biết *tên* ảnh, không biết ảnh được nạp/vẽ thế nào.
Animation mô tả bằng (tên ảnh, số frame giữ ảnh) thay vì nhân bản ảnh bằng tay.
"""
from typing import Iterable, Tuple

Frames = Tuple[str, ...]


def expand(spec: Iterable[Tuple[str, int]]) -> Frames:
    """[("a", 3), ("b", 2)] -> ("a", "a", "a", "b", "b")."""
    return tuple(name for name, count in spec for _ in range(count))


# Nền
BG_NEAR = "bg_near"
BG_FAR = "bg_far"
CLOUDS = ("cloud_1", "cloud_2", "cloud_3")

# Khủng long
DINO_IDLE = "dino6"
DINO_FAKE = "dino_fake"
DINO_WALK = expand([("dino1", 4), ("dino2", 5)])
DINO_DUCK = expand([("dino3", 5), ("dino4", 5)] * 3)[:26]  # cúi đúng 26 frame

# Cây xương rồng: 2 hàng cây, mỗi hàng có tỉ lệ ra từng loại khác nhau
TREE_SMALL, TREE_MEDIUM, TREE_BIG = "tree1", "tree2", "tree3"
TREES_A = ("tree1", "tree1", "tree5", "tree5", "tree5", "tree2", "tree5",
           "tree2", "tree3", "tree6", "tree6", "tree3", "tree6", "tree6")
TREES_B = ("tree6", "tree6", "tree2", "tree5", "tree5", "tree5", "tree3",
           "tree6", "tree3", "tree2", "tree2", "tree1", "tree5", "tree5")

# Kẻ địch
BIRD = expand((f"bird_{i}", 2) for i in range(1, 9))
KUNAI = expand([("kunai1", 3), ("kunai1_4", 3)])
METEOR_STATIC = "meteorite_3"
METEOR_A = expand([("meteorite_5", 3), ("meteorite_7", 3)])
METEOR_B = expand([("meteorite_6", 3), ("meteorite_7", 3)])

# Đồ nhặt
COIN = expand((f"coin_{i}", 10) for i in range(1, 5))
GUN_ICON = "gun"
SANDAL_ICON = "sandal"
FIRE_ICON = "fire_item_2"

# Vũ khí đang dùng
GUN_BULLET = expand([("gun_1", 3), ("gun_2", 3), ("gun_3", 70)])
SANDAL_SPIN = expand([("sandal", 10), ("sandal_2", 10), ("sandal_3", 10), ("sandal_4", 10)])
FIRE_BREATH = expand([("fire1", 3), ("fire2", 3), ("fire3", 3), ("fire4", 5), ("fire5", 5)])

# Vật trang trí
SKULL, EGGS, ROCK = "skull", "eggs", "rock5"
DECOR = (SKULL, EGGS, ROCK, TREE_MEDIUM, DINO_FAKE)
