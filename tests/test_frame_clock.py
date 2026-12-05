import random
import unittest

from dino.infrastructure.frame_clock import FixedStepClock

STEP = 1 / 60


def steps_in_one_second(refresh_hz, jitter=0.0, seed=0):
    """Tổng số bước game sau 1 giây vẽ ở `refresh_hz` khung hình/giây."""
    rng = random.Random(seed)
    clock = FixedStepClock(STEP)
    now, total = 0.0, clock.steps(0.0)
    for _ in range(round(refresh_hz)):
        now += 1 / refresh_hz + rng.uniform(-jitter, jitter)
        total += clock.steps(now)
    return total


class FixedStepClockTest(unittest.TestCase):
    def test_game_runs_60_steps_a_second_on_any_screen(self):
        for hz in (30, 50, 60, 75, 120, 144):
            with self.subTest(hz=hz):
                self.assertAlmostEqual(steps_in_one_second(hz), 61, delta=1)

    def test_60hz_with_timer_jitter_is_exactly_one_step_each_frame(self):
        clock = FixedStepClock(STEP)
        rng = random.Random(1)
        now = 0.0
        clock.steps(now)
        counts = []
        for _ in range(600):
            now += STEP + rng.uniform(-0.001, 0.001)
            counts.append(clock.steps(now))
        self.assertEqual(set(counts), {1}, "không lúc 0 lúc 2 bước gây giật")

    def test_long_pause_does_not_fast_forward_the_game(self):
        clock = FixedStepClock(STEP, max_steps=4)
        clock.steps(0.0)
        self.assertEqual(clock.steps(5.0), 4, "quay lại tab sau 5 giây: chỉ bù tối đa 4 bước")
        self.assertEqual(clock.steps(5.0 + STEP), 1)


if __name__ == "__main__":
    unittest.main()
