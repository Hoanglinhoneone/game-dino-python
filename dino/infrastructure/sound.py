"""Phát âm thanh bằng pygame.mixer; cài đặt port `SoundPlayer`."""
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

import pygame

from ..application.ports import Sound

# Mỗi âm là một chuỗi file phát nối nhau trên cùng một kênh
FILES: Dict[Sound, Tuple[str, ...]] = {
    # Dùng bản .ogg (chuyển từ .mp3/.wav gốc): trình duyệt nào cũng phát được
    Sound.JUMP: ("quack_5.ogg",),
    Sound.DIE: ("punch.ogg", "te.ogg"),  # tiếng va chạm rồi tiếng "té" báo thua
}


class PygameSoundPlayer:
    def __init__(self, folder: Path, enabled: Optional[Iterable[Sound]] = None) -> None:
        """`enabled`: chỉ nạp những âm này (None = tất cả)."""
        wanted = set(FILES) if enabled is None else set(enabled)
        self._sounds: Dict[Sound, List[pygame.mixer.Sound]] = {}
        for sound in wanted:
            try:
                self._sounds[sound] = [pygame.mixer.Sound(str(folder / name))
                                       for name in FILES[sound]]
            except pygame.error:
                pass  # máy không có thiết bị âm thanh: game vẫn chạy, chỉ im lặng

    def play(self, sound: Sound) -> None:
        clips = self._sounds.get(sound)
        if not clips:
            return
        channel = clips[0].play()
        if channel is None:
            return
        for clip in clips[1:]:
            channel.queue(clip)  # chỉ xếp được 1 file chờ; đủ cho chuỗi 2 file
