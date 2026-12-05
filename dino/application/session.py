"""GameSession: vòng đời các ván chơi (chờ → chơi → thua → chơi lại),
kỷ lục điểm, và chuyển lệnh người chơi thành thao tác trên World.
"""
from __future__ import annotations

from dataclasses import replace
from typing import Callable, Optional

from ..domain.world import World
from .commands import Command
from .ports import HighScoreStore, InMemoryHighScoreStore, Sound, SoundPlayer
from .view import IDLE_SCENE, FrameView, GameOverView, HudView, Phase, SpriteView

WorldFactory = Callable[[], World]

GAME_OVER_LOCK_FRAMES = 45  # 0,75 giây sau khi thua mới nhận Space để chơi lại


class GameSession:
    def __init__(self, new_world: WorldFactory, sound: SoundPlayer,
                 scores: Optional[HighScoreStore] = None) -> None:
        self._new_world = new_world
        self._sound = sound
        self._scores = scores or InMemoryHighScoreStore()
        self.phase = Phase.MENU
        self.world = new_world()
        self.high_score = self._scores.load()
        self.last_score = 0
        self.new_record = False
        self.paused = False
        self.muted = False
        self._frames_since_death = 0

    # ------------------------------------------------------------ lệnh
    def handle(self, command: Command) -> None:
        if command is Command.TOGGLE_MUTE:
            self.muted = not self.muted
        elif self.phase is Phase.MENU:
            if command is Command.START_OR_JUMP:
                self._start()
        elif self.phase is Phase.GAME_OVER:
            if command is Command.START_OR_JUMP and self.can_restart:
                self._start()
        elif command is Command.TOGGLE_PAUSE:
            self.paused = not self.paused
        elif self.paused:
            if command is Command.START_OR_JUMP:
                self.paused = False  # Space cũng chơi tiếp được (không tính là nhảy)
        else:
            self._handle_playing(command)

    def pause(self) -> None:
        """Tự dừng khi cửa sổ mất focus (chuyển app khác)."""
        if self.phase is Phase.PLAYING:
            self.paused = True

    def _handle_playing(self, command: Command) -> None:
        world = self.world
        if command in (Command.START_OR_JUMP, Command.JUMP):
            if world.jump():
                self._play(Sound.JUMP)
        elif command is Command.DOUBLE_JUMP:
            if world.double_jump():
                self._play(Sound.JUMP)
        elif command is Command.DUCK:
            world.duck()
        elif command is Command.BREATHE_FIRE:
            world.breathe_fire()
        elif command is Command.SHOOT:
            world.shoot()
        elif command is Command.THROW_SANDAL:
            world.throw_sandal()

    @property
    def can_restart(self) -> bool:
        return self._frames_since_death >= GAME_OVER_LOCK_FRAMES

    # ------------------------------------------------------------ mỗi frame
    def tick(self) -> None:
        if self.phase is Phase.GAME_OVER:
            self._frames_since_death += 1
            return
        if self.phase is not Phase.PLAYING or self.paused:
            return
        self.world.step()
        if self.world.alive:
            return
        self._game_over()

    def _game_over(self) -> None:
        self.last_score = self.world.score
        self.new_record = self.last_score > self.high_score
        if self.new_record:
            self.high_score = self.last_score
            self._scores.save(self.high_score)
        self.phase = Phase.GAME_OVER
        self._frames_since_death = 0
        self._play(Sound.DIE)

    def _play(self, sound: Sound) -> None:
        if not self.muted:
            self._sound.play(sound)

    # ------------------------------------------------------------ hiển thị
    def view(self) -> FrameView:
        if self.phase is Phase.MENU:
            return FrameView(IDLE_SCENE, HudView(Phase.MENU, 0, self.high_score,
                                                 muted=self.muted))

        world = self.world
        sprites = tuple(
            SpriteView(body.sprite, int(body.position[0]), int(body.position[1]))
            for body in world.bodies()
        )
        inv = world.inventory
        hud = HudView(self.phase, world.score, max(self.high_score, world.score),
                      inv.coin, inv.fire, inv.gun, inv.sandal,
                      paused=self.paused, muted=self.muted)
        if self.phase is Phase.GAME_OVER:
            # Khung hình dừng đúng lúc chết, hộp thoại điểm đè lên trên
            hud = replace(hud, game_over=GameOverView(
                score=self.last_score,
                high_score=self.high_score,
                new_record=self.new_record,
                can_restart=self.can_restart,
            ))
        return FrameView(sprites, hud)

    def _start(self) -> None:
        self.world = self._new_world()
        self.phase = Phase.PLAYING
        self.new_record = False
        self.paused = False
