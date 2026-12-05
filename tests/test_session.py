import ast
import unittest
from pathlib import Path

import tempfile

from dino.application.commands import Command
from dino.application.ports import InMemoryHighScoreStore, Sound
from dino.application.session import GAME_OVER_LOCK_FRAMES, GameSession
from dino.application.view import IDLE_SCENE, Phase
from dino.domain import config as C
from dino.domain.entities import Bird
from dino.infrastructure.high_score import JsonHighScoreStore

from tests.helpers import new_world


class RecordingSound:
    def __init__(self):
        self.played = []

    def play(self, sound):
        self.played.append(sound)


def kill(session):
    """Thả một con chim sát đất vào mặt khủng long (vũ khí không hạ được chim)."""
    bird = Bird("low")
    bird.x = C.DINO_X + 6
    session.world.birds.append(bird)
    session.tick()


def wait_for_restart(session):
    for _ in range(GAME_OVER_LOCK_FRAMES):
        session.tick()


class GameSessionTest(unittest.TestCase):
    def setUp(self):
        self.sound = RecordingSound()
        self.session = GameSession(new_world, self.sound)

    def test_starts_on_menu_with_idle_scene(self):
        view = self.session.view()
        self.assertIs(view.hud.phase, Phase.MENU)
        self.assertEqual(view.sprites, IDLE_SCENE)

    def test_only_space_starts_the_game(self):
        self.session.handle(Command.JUMP)
        self.assertIs(self.session.phase, Phase.MENU)
        self.session.handle(Command.START_OR_JUMP)
        self.assertIs(self.session.phase, Phase.PLAYING)

    def test_menu_ignores_weapons(self):
        self.session.handle(Command.SHOOT)
        self.session.handle(Command.START_OR_JUMP)
        self.assertFalse(self.session.world.gun.active)

    def test_death_goes_to_game_over_and_keeps_high_score(self):
        self.session.handle(Command.START_OR_JUMP)
        for _ in range(5):
            self.session.tick()
        kill(self.session)
        self.assertIs(self.session.phase, Phase.GAME_OVER)
        self.assertEqual(self.session.last_score, 6)
        self.assertEqual(self.session.high_score, 6)
        self.assertIn(Sound.DIE, self.sound.played)

    def test_restart_gives_a_fresh_world(self):
        self.session.handle(Command.START_OR_JUMP)
        self.session.handle(Command.SHOOT)
        kill(self.session)
        old_world = self.session.world
        wait_for_restart(self.session)
        self.session.handle(Command.START_OR_JUMP)
        self.assertIsNot(self.session.world, old_world)
        self.assertEqual(self.session.world.score, 0)
        self.assertEqual(self.session.world.inventory.gun, 3)
        self.assertEqual(self.session.high_score, 1)

    def test_jump_plays_sound(self):
        self.session.handle(Command.START_OR_JUMP)
        self.session.handle(Command.START_OR_JUMP)
        self.assertEqual(self.sound.played, [Sound.JUMP])


class GameOverDialogTest(unittest.TestCase):
    def setUp(self):
        self.session = GameSession(new_world, RecordingSound(), InMemoryHighScoreStore(3))
        self.session.handle(Command.START_OR_JUMP)
        for _ in range(9):
            self.session.tick()
        kill(self.session)

    def test_world_freezes_on_death(self):
        before = self.session.view().sprites
        for _ in range(30):
            self.session.tick()
        self.assertEqual(self.session.view().sprites, before, "khung hình đứng yên khi thua")
        self.assertEqual(self.session.world.score, 10)

    def test_dialog_shows_score_and_new_record(self):
        over = self.session.view().hud.game_over
        self.assertEqual((over.score, over.high_score, over.new_record), (10, 10, True))

    def test_space_restarts_only_after_the_lock(self):
        self.session.handle(Command.START_OR_JUMP)
        self.assertIs(self.session.phase, Phase.GAME_OVER, "đang nhảy lỡ tay thì không chơi lại")
        self.assertFalse(self.session.view().hud.game_over.can_restart)
        wait_for_restart(self.session)
        self.session.handle(Command.JUMP)
        self.session.handle(Command.DUCK)
        self.assertIs(self.session.phase, Phase.GAME_OVER, "chỉ Space mới chơi lại")
        self.session.handle(Command.START_OR_JUMP)
        self.assertIs(self.session.phase, Phase.PLAYING)
        self.assertIsNone(self.session.view().hud.game_over)

    def test_old_record_is_not_new(self):
        wait_for_restart(self.session)
        self.session.handle(Command.START_OR_JUMP)
        kill(self.session)
        over = self.session.view().hud.game_over
        self.assertEqual((over.score, over.high_score, over.new_record), (1, 10, False))


class PauseAndMuteTest(unittest.TestCase):
    def setUp(self):
        self.sound = RecordingSound()
        self.session = GameSession(new_world, self.sound)
        self.session.handle(Command.START_OR_JUMP)

    def test_pause_freezes_the_world_and_blocks_moves(self):
        self.session.handle(Command.TOGGLE_PAUSE)
        for _ in range(20):
            self.session.tick()
        self.session.handle(Command.SHOOT)
        self.assertEqual(self.session.world.score, 0)
        self.assertFalse(self.session.world.gun.active)
        self.assertTrue(self.session.view().hud.paused)

    def test_p_or_space_resumes_without_jumping(self):
        for resume in (Command.TOGGLE_PAUSE, Command.START_OR_JUMP):
            with self.subTest(resume=resume):
                self.session.handle(Command.TOGGLE_PAUSE)
                self.session.handle(resume)
                self.assertFalse(self.session.paused)
                self.assertTrue(self.session.world.dino.on_ground)
                self.session.tick()

    def test_losing_focus_pauses_only_while_playing(self):
        self.session.pause()
        self.assertTrue(self.session.paused)
        menu = GameSession(new_world, RecordingSound())
        menu.pause()
        self.assertFalse(menu.paused)

    def test_restart_is_never_paused(self):
        self.session.handle(Command.TOGGLE_PAUSE)
        self.session.handle(Command.TOGGLE_PAUSE)
        kill(self.session)
        wait_for_restart(self.session)
        self.session.handle(Command.START_OR_JUMP)
        self.assertFalse(self.session.paused)

    def test_mute_silences_every_sound(self):
        self.session.handle(Command.TOGGLE_MUTE)
        self.assertTrue(self.session.view().hud.muted)
        self.session.handle(Command.JUMP)
        kill(self.session)
        self.assertEqual(self.sound.played, [])
        self.session.handle(Command.TOGGLE_MUTE)
        wait_for_restart(self.session)
        self.session.handle(Command.START_OR_JUMP)
        self.session.handle(Command.JUMP)
        self.assertEqual(self.sound.played, [Sound.JUMP])

    def test_quit_is_left_to_the_game_loop(self):
        self.session.handle(Command.QUIT)
        self.assertIs(self.session.phase, Phase.PLAYING)


class HighScoreTest(unittest.TestCase):
    def play_and_die(self, session, frames):
        session.handle(Command.START_OR_JUMP)
        for _ in range(frames):
            session.tick()
        kill(session)
        wait_for_restart(session)

    def test_high_score_is_loaded_and_only_saved_when_beaten(self):
        store = InMemoryHighScoreStore(20)
        session = GameSession(new_world, RecordingSound(), store)
        self.assertEqual(session.high_score, 20)
        self.play_and_die(session, 10)
        self.assertEqual(store.score, 20, "ván 11 điểm không ghi đè kỷ lục 20")
        self.play_and_die(session, 40)
        self.assertEqual(store.score, 41)

    def test_json_store_survives_restart_and_bad_files(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "highscore.json"
            self.assertEqual(JsonHighScoreStore(path).load(), 0)
            JsonHighScoreStore(path).save(1234)
            self.assertEqual(JsonHighScoreStore(path).load(), 1234)
            path.write_text("không phải json", encoding="utf-8")
            self.assertEqual(JsonHighScoreStore(path).load(), 0)

    def test_json_store_creates_its_folder_and_reads_the_old_file_once(self):
        with tempfile.TemporaryDirectory() as folder:
            legacy = Path(folder) / "highscore.json"
            JsonHighScoreStore(legacy).save(77)
            new = Path(folder) / "user" / "data" / "highscore.json"
            store = JsonHighScoreStore(new, legacy_path=legacy)
            self.assertEqual(store.load(), 77, "giữ kỷ lục của bản cũ")
            store.save(90)
            self.assertEqual(JsonHighScoreStore(new, legacy_path=legacy).load(), 90)


class ArchitectureTest(unittest.TestCase):
    """Luật phụ thuộc: domain và application không được biết tới pygame
    hay tầng ngoài; domain không được biết tới application."""

    PACKAGE = Path(__file__).resolve().parent.parent / "dino"
    FORBIDDEN = {
        "domain": ("pygame", "dino.application", "dino.infrastructure", "dino.presentation"),
        "application": ("pygame", "dino.infrastructure", "dino.presentation"),
    }

    def imports_of(self, path):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        layer = path.parent.name
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                yield from (alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level:  # import tương đối -> đổi ra tên tuyệt đối
                    base = ["dino", layer][: 3 - node.level] if node.level <= 2 else []
                    yield ".".join(base + ([node.module] if node.module else []))
                else:
                    yield node.module

    def test_dependency_rule(self):
        for layer, forbidden in self.FORBIDDEN.items():
            for path in (self.PACKAGE / layer).glob("*.py"):
                for name in self.imports_of(path):
                    with self.subTest(file=path.name, imports=name):
                        self.assertFalse(name.startswith(forbidden))


if __name__ == "__main__":
    unittest.main()
