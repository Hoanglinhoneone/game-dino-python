"""Chạy bước game theo thời gian thật thay vì theo số khung hình vẽ.

Logic game tính theo bước cố định (60 bước/giây). Nếu cứ mỗi khung hình chạy đúng
1 bước thì máy rớt khung hình (hay màn hình 30/120 Hz) sẽ làm game chậm/nhanh theo.
Ở đây mỗi khung hình chạy số bước bằng thời gian đã trôi qua, nên tốc độ luôn đúng.
"""


class FixedStepClock:
    def __init__(self, step_seconds: float, max_steps: int = 4, snap: float = 0.15) -> None:
        """`max_steps`: máy quá chậm thì cho game chậm lại, không nhảy cóc quá xa.
        `snap`: khoảng chênh (theo tỉ lệ một bước) được làm tròn về đúng một bước,
        để màn 60 Hz không lúc chạy 0 lúc chạy 2 bước vì sai số đồng hồ."""
        self._step = step_seconds
        self._max_steps = max_steps
        self._snap = snap * step_seconds
        self._last = None
        self._lag = 0.0

    def steps(self, now: float) -> int:
        """Số bước game cần chạy cho khung hình này; `now` tính bằng giây."""
        if self._last is None:
            self._last = now
            return 1
        elapsed = now - self._last
        self._last = now
        if abs(elapsed - self._step) < self._snap:
            elapsed = self._step
        self._lag = min(self._lag + elapsed, self._max_steps * self._step)
        count = int(self._lag / self._step + 1e-9)
        self._lag -= count * self._step
        return count
