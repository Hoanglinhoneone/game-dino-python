import unittest

from dino.domain import config as C
from dino.domain import sprites
from dino.domain.difficulty import scroll_speed
from dino.domain.entities import Bird, Dino, Meteor

from tests.helpers import clear_hazards, new_world


def run(world, frames):
    for _ in range(frames):
        clear_hazards(world)
        world.step()


class DinoMovementTest(unittest.TestCase):
    def test_jump_returns_exactly_to_ground(self):
        world = new_world()
        self.assertTrue(world.jump())
        run(world, 5)
        self.assertLess(world.dino.y, C.GROUND_Y)
        self.assertFalse(world.jump(), "không được nhảy khi đang ở trên không")
        run(world, 60)
        self.assertEqual(world.dino.y, C.GROUND_Y)

    def test_double_jump_costs_one_coin(self):
        world = new_world()
        world.jump()
        run(world, 3)
        self.assertTrue(world.double_jump())
        run(world, 120)
        self.assertEqual(world.dino.y, C.GROUND_Y)
        self.assertEqual(world.inventory.coin, C.START_AMMO - 1)

    def test_double_jump_needs_a_coin(self):
        world = new_world()
        world.inventory.coin = 0
        world.jump()
        run(world, 3)
        self.assertFalse(world.double_jump())

    def test_pressing_duck_again_extends_the_duck(self):
        world = new_world()
        world.duck()
        run(world, 20)
        world.duck()
        run(world, 20)
        self.assertTrue(world.dino.ducking, "40 frame sau vẫn đang cúi nhờ bấm lần 2")
        run(world, 10)
        self.assertFalse(world.dino.ducking)

    def test_duck_lowers_hitbox_then_stands_up(self):
        world = new_world()
        world.duck()
        run(world, 1)
        self.assertEqual(world.dino.position[1], C.DUCK_Y)
        run(world, 30)
        self.assertFalse(world.dino.ducking)


class WeaponTest(unittest.TestCase):
    def test_weapon_spends_ammo_when_used(self):
        world = new_world()
        self.assertTrue(world.shoot())
        self.assertEqual(world.inventory.gun, C.START_AMMO - 1)
        self.assertFalse(world.shoot(), "đạn đang bay thì chưa bắn tiếp được")

    def test_no_weapon_in_the_air(self):
        world = new_world()
        world.jump()
        run(world, 2)
        self.assertFalse(world.breathe_fire())
        self.assertEqual(world.inventory.fire, C.START_AMMO)

    def test_no_weapon_without_ammo(self):
        world = new_world()
        world.inventory.sandal = 0
        self.assertFalse(world.throw_sandal())

    def test_jumping_puts_out_the_fire(self):
        world = new_world()
        world.breathe_fire()
        world.jump()
        run(world, 1)
        self.assertFalse(world.fire.active)

    def test_bullet_knocks_tree_and_tree_becomes_harmless(self):
        world = new_world()
        clear_hazards(world)
        tree = world.trees[0]
        world.shoot()
        tree.x, tree.y = 200, C.TREE_Y
        for _ in range(40):
            tree.x += C.SCROLL_SPEED  # giữ cây đứng yên để đạn bay tới
            world.step()
            if tree.knocked:
                break
        self.assertTrue(tree.knocked)
        self.assertFalse(tree.dangerous)
        self.assertFalse(world.gun.active, "đạn biến mất khi trúng cây")

    def test_sandal_knocks_kunai_upwards(self):
        world = new_world()
        clear_hazards(world)
        world.throw_sandal()
        world.kunai.x, world.kunai.y = 130, C.KUNAI_START[1]
        world.step()
        self.assertTrue(world.kunai.knocked)
        self.assertTrue(world.sandal.dropped)


class CollisionAndPickupTest(unittest.TestCase):
    def test_touching_a_tree_ends_the_game(self):
        world = new_world()
        clear_hazards(world)
        world.trees[0].x = C.DINO_X + C.SCROLL_SPEED
        world.step()
        self.assertFalse(world.alive)

    def test_ducking_dodges_the_kunai(self):
        world = new_world()
        clear_hazards(world)
        world.duck()
        world.kunai.x = C.DINO_X + C.SCROLL_SPEED
        world.step()
        self.assertTrue(world.alive)

    def test_picking_up_a_crate_adds_ammo(self):
        world = new_world()
        clear_hazards(world)
        world.crate.x, world.crate.y = C.DINO_X + C.SCROLL_SPEED, C.GROUND_Y
        before = world.inventory.count(world.crate.ammo)
        kind = world.crate.ammo
        world.step()
        self.assertEqual(world.inventory.count(kind), before + 1)
        self.assertEqual(world.crate.x, C.COLLECTED_X)

    def test_score_counts_frames(self):
        world = new_world()
        run(world, 10)
        self.assertEqual(world.score, 10)


class MeteorTest(unittest.TestCase):
    def test_meteor_crosses_dino_column_at_its_height(self):
        meteor = Meteor(sprites.METEOR_A, cross_y=60)
        for _ in range(C.METEOR_LEAD_FRAMES):
            meteor.update()
        self.assertEqual((meteor.x, meteor.y), (C.DINO_X, 60))

    def test_every_meteor_height_is_dodgeable(self):
        """Cúi luôn né được mọi độ cao; độ cao "đứng yên được" thì đứng yên cũng né được."""
        world = new_world()
        heights = {h for _, _, _, choices in C.METEOR_WAVES for h in choices}
        for cross_y in sorted(heights):
            for stance in ("duck", "stand"):
                with self.subTest(cross_y=cross_y, stance=stance):
                    if stance == "stand" and cross_y > C.METEOR_STAND_SAFE_Y:
                        continue
                    world.dino = Dino()
                    if stance == "duck":
                        world.dino.ducking = True
                    meteor = Meteor(sprites.METEOR_A, cross_y)
                    hit = False
                    while not meteor.gone:
                        meteor.update()
                        hit = hit or world.hits(world.dino, meteor)
                    self.assertFalse(hit)

    def test_high_meteor_still_hits_standing_dino(self):
        world = new_world()
        meteor = Meteor(sprites.METEOR_A, max(h for *_, hs in C.METEOR_WAVES for h in hs))
        self.assertTrue(meteor.needs_duck)
        hit = False
        while not meteor.gone:
            meteor.update()
            hit = hit or world.hits(world.dino, meteor)
        self.assertTrue(hit, "viên bay thấp phải buộc người chơi cúi")


class DifficultyTest(unittest.TestCase):
    def test_speed_warms_up_ramps_then_caps(self):
        self.assertEqual(scroll_speed(0), C.SCROLL_SPEED)
        self.assertEqual(scroll_speed(C.WARMUP_SCORE), C.SCROLL_SPEED)
        self.assertAlmostEqual(scroll_speed(1000), 6.857, places=2)
        self.assertEqual(scroll_speed(C.MAX_SPEED_SCORE), C.MAX_SPEED)
        self.assertEqual(scroll_speed(99_999), C.MAX_SPEED)
        speeds = [scroll_speed(s) for s in range(0, 5000, 10)]
        self.assertEqual(speeds, sorted(speeds), "tốc độ không bao giờ giảm")

    def test_world_uses_speed_of_current_score(self):
        world = new_world()
        world.score = 2000
        run(world, 1)
        self.assertAlmostEqual(world.speed, scroll_speed(2000))

    def test_warmup_has_only_trees(self):
        world = new_world()
        kunai_x = world.kunai.x
        for _ in range(C.WARMUP_SCORE - 1):
            world.step()
            world.alive = True  # bất tử: chỉ đếm thứ xuất hiện
        self.assertEqual(world.birds, [])
        self.assertEqual(world.meteors, [])
        self.assertGreaterEqual(world.kunai.x, kunai_x,
                                "phi tiêu đứng chờ ngoài màn (chỉ có thể bị lùi ra xa hơn)")

    def test_birds_and_meteors_get_denser(self):
        def count_spawns(spawner, start, frames):
            return sum(len(spawner.tick(s)) for s in range(start, start + frames))

        world = new_world()
        early_birds = count_spawns(world._bird_waves, 500, 1800)
        late_birds = count_spawns(new_world()._bird_waves, 4000, 1800)
        self.assertGreater(late_birds, 2 * early_birds)
        early_meteors = count_spawns(world._meteor_waves, 1000, 1800)
        late_meteors = count_spawns(new_world()._meteor_waves, 4000, 1800)
        self.assertGreater(late_meteors, 3 * early_meteors)

    def test_crates_get_scarce_late(self):
        world = new_world()
        world.score = C.CRATE_SCARCE_SCORE
        run(world, 1)
        self.assertEqual(world.crate.respawn_x, C.CRATE_RESPAWN_X_LATE)


class FairnessTest(unittest.TestCase):
    def test_kunai_never_enters_next_to_a_tree(self):
        """Lỗi gốc: phi tiêu và cây thứ hai xuất phát cùng x=1200."""
        for seed in range(10):
            world = new_world(seed)
            for _ in range(3000):
                world.step()
                world.alive = True
                k = world.kunai
                if k.dangerous and C.DINO_X - 60 < k.x < C.SCREEN_WIDTH:
                    for tree in world.trees:
                        if tree.dangerous:
                            self.assertGreaterEqual(abs(tree.x - k.x), C.SAFE_GAP_X - C.MAX_SPEED,
                                                    f"seed {seed}, score {world.score}")

    def test_duck_bird_is_kept_away_from_trees_but_jump_bird_may_join(self):
        """Chim ngang đầu (bắt cúi) không đi cùng cây (bắt nhảy); chim sát đất thì
        được, vì một cú nhảy qua được cả hai."""
        for lane, kept_apart in (("head", True), ("high", True), ("low", False)):
            with self.subTest(lane=lane):
                world = new_world()
                clear_hazards(world)
                tree = world.trees[0]
                tree.x = C.BIRD_SPAWN_X
                world.birds.append(Bird(lane))
                world._keep_dodgeable()
                gap = abs(world.birds[0].x - tree.x)
                if kept_apart:
                    self.assertGreaterEqual(gap, C.SAFE_GAP_X)
                else:
                    self.assertEqual(gap, 0)

    def test_meteor_moves_to_sky_when_a_tree_forces_a_jump(self):
        world = new_world()
        clear_hazards(world)
        world.score = C.METEOR_WAVES[0][0]
        tree = world.trees[0]
        # cây tới cột khủng long đúng lúc thiên thạch bay ngang
        tree.x = world._ground_x(Meteor(sprites.METEOR_A, 60))
        world._spawn_waves()
        self.assertEqual([m.cross_y for m in world.meteors], [C.METEOR_SKY_Y])

    def test_head_bird_forces_duck_low_bird_forces_jump(self):
        world = new_world()
        for lane, safe_stance in (("head", "duck"), ("low", "jump")):
            with self.subTest(lane=lane):
                bird = Bird(lane)
                bird.x = C.DINO_X
                world.dino = Dino()
                self.assertTrue(world.hits(world.dino, bird), "đứng yên phải trúng")
                if safe_stance == "duck":
                    world.dino.ducking = True
                else:
                    world.dino.y = C.JUMP_PEAK_Y
                self.assertFalse(world.hits(world.dino, bird))


if __name__ == "__main__":
    unittest.main()
