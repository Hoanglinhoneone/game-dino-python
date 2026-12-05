"""Composition root: nơi duy nhất lắp các tầng lại với nhau và chạy vòng lặp game."""
from __future__ import annotations

import asyncio
import random
import sys
import time
from pathlib import Path
from typing import Optional

import pygame

from .application.commands import Command
from .application.ports import Sound, SoundPlayer
from .application.session import GameSession
from .domain import config
from .domain.world import World
from .application.ports import HighScoreStore
from .infrastructure.high_score import BrowserHighScoreStore, JsonHighScoreStore
from .infrastructure.frame_clock import FixedStepClock
from .infrastructure.image_store import ImageStore
from .infrastructure.keyboard import to_command
from .infrastructure.sound import PygameSoundPlayer
from .infrastructure.user_data import user_data_dir
from .presentation.renderer import PygameRenderer

# Thư mục chứa assets/, sound/, font. Khi đóng gói bằng PyInstaller, dữ liệu nằm ở sys._MEIPASS.
ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
TITLE = "T-REX OF PTITER"
DATA_FOLDER = "TRexOfPTITer"  # tên thư mục dữ liệu của người chơi (kỷ lục)
ICON_SPRITE = "dino6"
FPS = 60
# Code gốc tắt tiếng nhảy (nghe dồn dập); chỉ phát tiếng thua. Thêm Sound.JUMP để bật lại.
SOUNDS_ENABLED = (Sound.DIE,)
# Bản web (pygbag) chạy Python trong trình duyệt: sys.platform là "emscripten"
WEB = sys.platform == "emscripten"
HIGH_SCORE_KEY = "trex_of_ptiter.high_score"  # khóa localStorage của bản web


def main(max_frames: Optional[int] = None) -> None:
    """Bản desktop. `max_frames` chỉ dùng để chạy thử tự động."""
    asyncio.run(run(max_frames))


async def run(max_frames: Optional[int] = None) -> None:
    """Vòng lặp game, dạng async để trình duyệt được vẽ lại sau mỗi frame (pygbag)."""
    pygame.init()
    pygame.display.set_caption(TITLE)
    pygame.display.set_icon(_window_icon(ROOT / "assets" / f"{ICON_SPRITE}.png"))
    # SCALED: phóng to theo tỉ lệ khi kéo giãn cửa sổ. Trên web trang tự co giãn canvas.
    flags = 0 if WEB else pygame.SCALED | pygame.RESIZABLE
    screen = pygame.display.set_mode((config.SCREEN_WIDTH, config.SCREEN_HEIGHT), flags)
    clock = pygame.time.Clock()

    images = ImageStore(ROOT / "assets")
    sound: SoundPlayer = PygameSoundPlayer(ROOT / "sound", SOUNDS_ENABLED)
    rng = random.Random()
    scores = _high_score_store()
    renderer = PygameRenderer(screen, images, ROOT / "04B_19.TTF", show_quit=not WEB)
    session = GameSession(lambda: World(images, rng), sound, scores)

    steps = FixedStepClock(1 / FPS)
    frames = 0
    running = True
    while running and (max_frames is None or frames < max_frames):
        if not WEB:
            clock.tick(FPS)  # trên web trình duyệt tự giữ nhịp vẽ; chờ thêm chỉ làm rớt khung
        changed = frames == 0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.WINDOWFOCUSLOST:
                session.pause()
            command = to_command(event)
            if command is Command.QUIT:
                running = WEB  # trên web không có cửa sổ để đóng: bỏ qua Esc
            elif command is not None:
                session.handle(command)
                changed = True

        for _ in range(steps.steps(time.perf_counter())):
            session.tick()
            changed = True
        if changed:  # web gọi vòng lặp nhanh hơn nhịp game: khung không đổi thì khỏi vẽ lại
            renderer.render(session.view())
            pygame.display.flip()
        frames += 1
        await asyncio.sleep(0)  # nhường trình duyệt; trên desktop gần như không tốn gì

    pygame.quit()


def _high_score_store() -> HighScoreStore:
    if WEB:
        return BrowserHighScoreStore(HIGH_SCORE_KEY)
    return JsonHighScoreStore(user_data_dir(DATA_FOLDER) / "highscore.json",
                              legacy_path=ROOT / "highscore.json")


def _window_icon(path: Path) -> pygame.Surface:
    """Đặt sprite khủng long vào giữa một ô vuông trong suốt (icon phải vuông)."""
    sprite = pygame.image.load(str(path))
    side = max(sprite.get_size())
    icon = pygame.Surface((side, side), pygame.SRCALPHA)
    icon.blit(sprite, sprite.get_rect(center=(side // 2, side // 2)))
    return icon


if __name__ == "__main__":
    main()
