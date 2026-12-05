"""World: một ván chơi. Gom các đối tượng và áp luật: điều khiển, va chạm,
nhặt đồ, tính điểm, độ khó tăng dần. Đây là nơi duy nhất biết "cái gì đụng cái gì".

Ván mới = World mới, nên không còn đoạn reset hàng chục biến bằng tay.
"""
from __future__ import annotations

import random
from typing import Dict, List, Optional, Sequence

from . import config as C
from . import sprites
from .difficulty import WaveSpawner, scroll_speed, waves_from_config
from .entities import Bird, Body, Coin, Dino, Hazard, Kunai, Meteor, Tree, WeaponCrate
from .geometry import Box, SpriteSizes
from .inventory import Ammo, Inventory
from .scenery import Scenery
from .weapons import FireBreath, Gun, Sandal, Weapon

METEOR_LOOKS = (sprites.METEOR_A, sprites.METEOR_B, (sprites.METEOR_STATIC,))
MUST_JUMP, NO_JUMP = "must_jump", "no_jump"


class World:
    def __init__(self, sizes: SpriteSizes, rng: Optional[random.Random] = None) -> None:
        self._sizes = sizes
        self._rng = rng = rng or random.Random()

        self.speed = scroll_speed(0)
        self.score = 0
        self.alive = True
        self.inventory = Inventory()

        self.scenery = Scenery(rng)
        self.dino = Dino()
        self.trees = [Tree(sprites.TREES_A, C.TREE_LANE_A, rng),
                      Tree(sprites.TREES_B, C.TREE_LANE_B, rng)]
        self.kunai = Kunai()
        self.birds: List[Bird] = []
        self.meteors: List[Meteor] = []
        self._bird_waves = WaveSpawner(waves_from_config(C.BIRD_WAVES), rng)
        self._meteor_waves = WaveSpawner(waves_from_config(C.METEOR_WAVES), rng)
        self.coin = Coin(rng)
        self.crate = WeaponCrate(rng)

        self.fire = FireBreath()
        self.gun = Gun()
        self.sandal = Sandal()
        # Vũ khí nào hạ được cái gì
        self._targets: Dict[Weapon, Sequence[Hazard]] = {
            self.fire: self.trees,
            self.gun: self.trees,
            self.sandal: [*self.trees, self.kunai],
        }

    # ------------------------------------------------------------ điều khiển
    def jump(self) -> bool:
        return self.dino.jump()

    def double_jump(self) -> bool:
        return self.dino.double_jump(self.inventory.coin)

    def duck(self) -> None:
        self.dino.duck()

    def breathe_fire(self) -> bool:
        return self._use(self.fire)

    def shoot(self) -> bool:
        return self._use(self.gun)

    def throw_sandal(self) -> bool:
        return self._use(self.sandal)

    def _use(self, weapon: Weapon) -> bool:
        """Chỉ dùng được khi đứng trên đất, vũ khí đang rảnh và còn đạn."""
        if weapon.active or not self.dino.on_ground:
            return False
        if not self.inventory.take(weapon.ammo):
            return False
        weapon.trigger()
        return True

    # ------------------------------------------------------------ mỗi frame
    def step(self) -> None:
        if not self.alive:
            return
        self.speed = speed = scroll_speed(self.score)

        self.scenery.update(speed)
        for tree in self.trees:
            tree.update(speed)

        if self.dino.update():
            self.inventory.take(Ammo.COIN)
        if self.dino.jumping:
            self.fire.cancel()  # nhảy thì tắt lửa

        for weapon in self._targets:
            weapon.update(speed)
        self._resolve_weapon_hits()

        self._spawn_waves()
        if self.score >= C.UNLOCK_KUNAI_SCORE:
            self.kunai.update(speed)
        for bird in self.birds:
            bird.update(speed)
        for meteor in self.meteors:
            meteor.update()
        self.birds = [b for b in self.birds if not b.gone]
        self.meteors = [m for m in self.meteors if not m.gone]
        self._keep_dodgeable()

        if self.score >= C.CRATE_SCARCE_SCORE:
            self.crate.respawn_x = C.CRATE_RESPAWN_X_LATE
        self.coin.update(speed)
        self.crate.update(speed)
        self._collect_pickups()

        self.score += 1
        self.alive = not self._dino_is_hit()

    def _spawn_waves(self) -> None:
        for lane in self._bird_waves.tick(self.score):
            self.birds.append(Bird(lane))
        for cross_y in self._meteor_waves.tick(self.score):
            meteor = Meteor(self._rng.choice(METEOR_LOOKS), cross_y)
            if self._conflicts_at(self._ground_x(meteor), NO_JUMP):
                # Bay qua đúng lúc có cây buộc phải nhảy: đẩy lên tầng trời, nhảy không chạm
                meteor = Meteor(meteor.anim.frames, C.METEOR_SKY_Y)
            self.meteors.append(meteor)

    # Luật công bằng: thứ BUỘC nhảy (cây, chim sát đất) và thứ CẤM nhảy (phi tiêu,
    # chim ngang đầu/trên cao, thiên thạch tầng thấp) không bao giờ tới cùng lúc.
    def _stance(self, hazard: Hazard) -> Optional[str]:
        if isinstance(hazard, Tree) or (isinstance(hazard, Bird) and hazard.lane == "low"):
            return MUST_JUMP
        if isinstance(hazard, Meteor) and hazard.cross_y <= C.METEOR_JUMP_SAFE_Y:
            return None
        return NO_JUMP

    def _ground_x(self, hazard: Hazard) -> float:
        """Vị trí quy đổi về "trên mặt đất": thiên thạch tính theo lúc nó bay
        ngang cột khủng long, đổi ra quãng đường ở tốc độ hiện tại."""
        if isinstance(hazard, Meteor):
            frames_left = (hazard.x - C.DINO_X) / -C.METEOR_VELOCITY[0]
            # tốc độ còn tăng trong lúc chờ: lấy tốc độ trung bình của quãng đó
            average_speed = scroll_speed(self.score + int(frames_left / 2))
            return C.DINO_X + average_speed * frames_left
        return hazard.x

    def _conflicts_at(self, x: float, stance: str, ignore: Optional[Hazard] = None,
                      only_left_of: Optional[float] = None) -> bool:
        for other in self.hazards():
            if other is ignore or not other.dangerous:
                continue
            other_stance = self._stance(other)
            if other_stance is None or other_stance == stance:
                continue
            ox = self._ground_x(other)
            if ox < C.DINO_X - C.SAFE_GAP_X:
                continue  # đã qua khỏi khủng long
            if only_left_of is not None and not isinstance(other, (Tree, Meteor)) and ox >= only_left_of:
                continue  # vật đi sau sẽ tự lùi, tránh hai vật đẩy nhau mãi
            if abs(ox - x) < self._stance_switch_gap():
                return True
        return False

    def _stance_switch_gap(self) -> float:
        """Đổi từ cúi sang nhảy cần đứng dậy hết (DUCK_FRAMES) rồi lấy đà: càng nhanh càng phải xa."""
        return max(C.SAFE_GAP_X, self.speed * (C.DUCK_FRAMES + C.REACTION_FRAMES))

    def _keep_dodgeable(self) -> None:
        """Vật cản chưa vào màn mà sẽ tới cùng lúc với một vật đòi tư thế ngược lại
        thì lùi ra sau, nên luôn có một cách né: nhảy, đứng yên hoặc cúi."""
        movers = sorted((h for h in self.hazards()
                         if not isinstance(h, Meteor) and h.dangerous and h.x >= C.SCREEN_WIDTH),
                        key=lambda h: h.x)
        for mover in movers:
            stance = self._stance(mover)
            while (self._conflicts_at(mover.x, stance, ignore=mover, only_left_of=mover.x)
                   or (stance == MUST_JUMP and self._too_soon_after_a_jump(mover))):
                mover.x += C.SAFE_GAP_PUSH

    def _too_soon_after_a_jump(self, mover: Hazard) -> bool:
        """Hai thứ cùng bắt nhảy: sát nhau thì một cú nhảy qua cả hai; còn không
        thì phải cách đủ xa để kịp đáp đất và nhảy cú thứ hai."""
        clearance = self.speed * C.JUMP_FRAMES + C.SAFE_GAP_X
        for other in self.hazards():
            if other is mover or not other.dangerous or self._stance(other) != MUST_JUMP:
                continue
            gap = mover.x - other.x
            if C.JUMP_CLUSTER_X < gap < clearance:
                return True
        return False

    def _resolve_weapon_hits(self) -> None:
        for weapon, targets in self._targets.items():
            if not weapon.active:
                continue
            for target in targets:
                if target.dangerous and self.hits(weapon, target):
                    target.knock()
                    weapon.on_hit()

    def _collect_pickups(self) -> None:
        for pickup in (self.coin, self.crate):
            if self.hits(self.dino, pickup):
                self.inventory.add(pickup.collect())

    def _dino_is_hit(self) -> bool:
        return any(hazard.dangerous and self.hits(self.dino, hazard)
                   for hazard in self.hazards())

    # ------------------------------------------------------------ truy vấn
    def hazards(self) -> List[Hazard]:
        return [*self.trees, self.kunai, *self.birds, *self.meteors]

    def box(self, body: Body) -> Box:
        x, y = body.position
        w, h = self._sizes.size(body.sprite)
        inset_w, inset_h = w * body.hitbox_inset, h * body.hitbox_inset
        return Box(x + inset_w, y + inset_h, w - 2 * inset_w, h - 2 * inset_h)

    def hits(self, a: Body, b: Body) -> bool:
        return self.box(a).intersects(self.box(b))

    def bodies(self) -> List[Body]:
        """Mọi thứ cần vẽ, theo thứ tự từ dưới lên."""
        weapons = [w for w in (self.fire, self.gun, self.sandal) if w.active]
        return [
            *self.scenery.bodies(),
            *self.trees,
            self.dino,
            *weapons,
            *self.birds,
            self.kunai,
            self.coin,
            self.crate,
            *self.meteors,
        ]
