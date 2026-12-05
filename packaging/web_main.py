# Điểm vào của bản web: pygbag cần một main.py có asyncio.run(...) ở cấp trên cùng.
import asyncio

# pygbag chỉ quét import của chính file này để biết phải tải thư viện nào,
# nên phải import pygame ở đây dù file không dùng tới.
import pygame  # noqa: F401

from dino.main import run

asyncio.run(run())
