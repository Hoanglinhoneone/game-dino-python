"""Vẽ một `FrameView` ra màn hình pygame: sprite trước, chữ HUD sau,
và hộp thoại điểm đè lên khung hình đã dừng khi thua."""
from pathlib import Path
from typing import Dict, Optional, Tuple

import pygame

from ..application.view import FrameView, GameOverView, HudView, Phase
from ..infrastructure.image_store import ImageStore

FONT_SIZE = 20
BIG_FONT_SIZE = 34
SMALL_FONT_SIZE = 14
TEXT_COLOR = (0, 0, 0)

# Chữ trên màn hình (font 04B_19 chỉ có chữ in hoa ASCII)
MENU_TEXT = "PRESS SPACE TO START"
# Bảng phím ở màn chờ: (phím, hành động), chia nhóm theo cột
MOVE_TITLE, MOVE_CONTROLS = "MOVE", (("SPACE/UP", "JUMP"), ("D", "DOUBLE JUMP"), ("DOWN", "DUCK"))
ATTACK_TITLE, ATTACK_CONTROLS = "ATTACK", (("RIGHT", "FIRE"), ("S", "SHOOT"), ("LEFT", "SANDAL"))
SYSTEM_CONTROLS = (("P", "PAUSE"), ("M", "MUTE"))
QUIT_CONTROL = ("ESC", "QUIT")  # chỉ bản desktop
PAUSED_TITLE = "PAUSED"
RESUME_HINT = "PRESS P OR SPACE TO RESUME"
MUTED_TEXT = "MUTED"
GAME_OVER_TITLE = "GAME OVER"
SCORE_LABEL = "SCORE"
BEST_LABEL = "BEST"
NEW_BEST_TEXT = "NEW BEST!"
RESTART_HINT = "PRESS SPACE TO RESTART"
LOCKED_HINT = "..."

# Hộp thoại thua
DIM_COLOR = (0, 0, 0, 120)            # lớp tối phủ khung hình đã dừng
PANEL_SIZE = (360, 190)
MENU_PANEL_SIZE = (440, 232)
MENU_COLUMN_GAP = 56             # khoảng cách giữa 2 cột phím ở màn chờ
MENU_KEY_GAP = 12                # khoảng cách giữa phím và hành động
MENU_ROW_HEIGHT = 26
KEY_COLOR = (200, 40, 40)
DIVIDER_COLOR = (200, 195, 180)
PAUSE_PANEL_SIZE = (360, 120)
PANEL_COLOR = (250, 247, 238)
PANEL_BORDER = (40, 40, 40)
PANEL_RADIUS = 14
TITLE_COLOR = (200, 40, 40)
RECORD_COLOR = (220, 140, 0)
HINT_COLOR = (90, 90, 90)
TEXT_CACHE_LIMIT = 256  # số ảnh chữ giữ lại; đầy thì xóa hết làm lại (điểm đổi liên tục)


class PygameRenderer:
    def __init__(self, screen: pygame.Surface, images: ImageStore, font_path: Path,
                 show_quit: bool = True) -> None:
        """`show_quit`: bản web không có Esc để thoát nên ẩn dòng đó đi."""
        self._screen = screen
        system = SYSTEM_CONTROLS + ((QUIT_CONTROL,) if show_quit else ())
        self._system_controls = system
        self._images = images
        self._font = pygame.font.Font(str(font_path), FONT_SIZE)
        self._big_font = pygame.font.Font(str(font_path), BIG_FONT_SIZE)
        self._small_font = pygame.font.Font(str(font_path), SMALL_FONT_SIZE)
        # Dựng chữ thành ảnh khá tốn (nhất là trên web); chữ nào đã dựng thì dùng lại
        self._text_cache: Dict[Tuple[int, str, Tuple[int, int, int]], pygame.Surface] = {}

    def render(self, frame: FrameView) -> None:
        for sprite in frame.sprites:
            self._screen.blit(self._images.get(sprite.sprite), (sprite.x, sprite.y))
        self._draw_hud(frame.hud)

    # ------------------------------------------------------------ HUD
    def _draw_hud(self, hud: HudView) -> None:
        if hud.phase is Phase.MENU:
            self._draw_menu()
            self._draw_muted(hud)
            return
        self._text(f"{BEST_LABEL}: {hud.high_score}", (5, 5))
        self._text(f"{SCORE_LABEL}: {hud.score}", (5, 28))
        self._text(f"FLY: {hud.coin}", (170, 5))
        self._text(f"FIRE: {hud.fire}", (270, 5))
        self._text(f"GUN: {hud.gun}", (370, 5))
        self._text(f"SANDAL: {hud.sandal}", (470, 5))
        if hud.game_over is not None:
            self._draw_game_over(hud.game_over)
        elif hud.paused:
            self._draw_paused()
        self._draw_muted(hud)

    def _draw_menu(self) -> None:
        panel = self._panel(MENU_PANEL_SIZE, dim=False)
        cx = panel.centerx
        self._centered(MENU_TEXT, self._font, TITLE_COLOR, (cx, panel.top + 30))
        self._divider(panel, panel.top + 54)

        # Đo chữ thật để cả khối 2 cột nằm đúng giữa hộp
        columns = ((MOVE_TITLE, MOVE_CONTROLS), (ATTACK_TITLE, ATTACK_CONTROLS))
        widths = [self._column_widths(title, controls) for title, controls in columns]
        total = sum(k + MENU_KEY_GAP + a for k, a in widths) + MENU_COLUMN_GAP
        x = cx - total // 2
        for (title, controls), (key_width, action_width) in zip(columns, widths):
            key_edge = x + key_width
            action_x = key_edge + MENU_KEY_GAP
            self._at(title, self._small_font, TEXT_COLOR, midleft=(action_x, panel.top + 76))
            for row, (key, action) in enumerate(controls):
                y = panel.top + 76 + (row + 1) * MENU_ROW_HEIGHT
                self._at(key, self._small_font, KEY_COLOR, midright=(key_edge, y))
                self._at(action, self._small_font, HINT_COLOR, midleft=(action_x, y))
            x = action_x + action_width + MENU_COLUMN_GAP

        self._divider(panel, panel.bottom - 46)
        self._key_row(self._system_controls, (cx, panel.bottom - 24))

    def _column_widths(self, title: str, controls) -> Tuple[int, int]:
        """(rộng nhất của phần phím, rộng nhất của phần hành động + tiêu đề)."""
        size = self._small_font.size
        key_width = max(size(key)[0] for key, _ in controls)
        action_width = max([size(title)[0]] + [size(action)[0] for _, action in controls])
        return key_width, action_width

    def _key_row(self, controls, center: Tuple[int, int]) -> None:
        """Một hàng "PHÍM hành động" đặt nối nhau, căn giữa."""
        gap = 28
        parts = [(self._render_text(self._small_font, key, KEY_COLOR),
                  self._render_text(self._small_font, action, HINT_COLOR))
                 for key, action in controls]
        width = sum(k.get_width() + 8 + a.get_width() for k, a in parts) + gap * (len(parts) - 1)
        x = center[0] - width // 2
        for key, action in parts:
            self._screen.blit(key, key.get_rect(midleft=(x, center[1])))
            x += key.get_width() + 8
            self._screen.blit(action, action.get_rect(midleft=(x, center[1])))
            x += action.get_width() + gap

    def _divider(self, panel: pygame.Rect, y: int) -> None:
        pygame.draw.line(self._screen, DIVIDER_COLOR, (panel.left + 24, y), (panel.right - 24, y), 2)

    def _draw_paused(self) -> None:
        panel = self._panel(PAUSE_PANEL_SIZE)
        self._centered(PAUSED_TITLE, self._big_font, TEXT_COLOR, (panel.centerx, panel.top + 42))
        self._centered(RESUME_HINT, self._small_font, HINT_COLOR,
                       (panel.centerx, panel.bottom - 30))

    def _draw_muted(self, hud: HudView) -> None:
        if hud.muted:
            image = self._render_text(self._small_font, MUTED_TEXT, TEXT_COLOR)
            width, height = self._screen.get_size()
            self._screen.blit(image, image.get_rect(bottomright=(width - 6, height - 6)))

    def _draw_game_over(self, over: GameOverView) -> None:
        panel = self._panel(PANEL_SIZE)
        cx = panel.centerx
        self._centered(GAME_OVER_TITLE, self._big_font, TITLE_COLOR, (cx, panel.top + 32))
        self._centered(f"{SCORE_LABEL}: {over.score}", self._big_font, TEXT_COLOR,
                       (cx, panel.top + 80))
        if over.new_record:
            self._centered(NEW_BEST_TEXT, self._font, RECORD_COLOR, (cx, panel.top + 120))
        else:
            self._centered(f"{BEST_LABEL}: {over.high_score}", self._font, TEXT_COLOR,
                           (cx, panel.top + 120))
        hint = RESTART_HINT if over.can_restart else LOCKED_HINT
        self._centered(hint, self._font, HINT_COLOR, (cx, panel.bottom - 28))

    def _panel(self, size: Tuple[int, int], dim: bool = True,
               center: Optional[Tuple[int, int]] = None) -> pygame.Rect:
        """Hộp bo góc (mặc định giữa màn hình); `dim` phủ tối khung hình phía sau."""
        width, height = self._screen.get_size()
        if dim:
            shade = pygame.Surface((width, height), pygame.SRCALPHA)
            shade.fill(DIM_COLOR)
            self._screen.blit(shade, (0, 0))
        panel = pygame.Rect((0, 0), size)
        panel.center = center or (width // 2, height // 2)
        pygame.draw.rect(self._screen, PANEL_COLOR, panel, border_radius=PANEL_RADIUS)
        pygame.draw.rect(self._screen, PANEL_BORDER, panel, width=3, border_radius=PANEL_RADIUS)
        return panel

    # ------------------------------------------------------------ chữ
    def _text(self, text: str, pos: Tuple[int, int]) -> None:
        self._screen.blit(self._render_text(self._font, text, TEXT_COLOR), pos)

    def _at(self, text: str, font: pygame.font.Font, color: Tuple[int, int, int],
            **anchor: Tuple[int, int]) -> None:
        image = self._render_text(font, text, color)
        self._screen.blit(image, image.get_rect(**anchor))

    def _centered(self, text: str, font: pygame.font.Font,
                  color: Tuple[int, int, int], center: Tuple[int, int]) -> None:
        image = self._render_text(font, text, color)
        self._screen.blit(image, image.get_rect(center=center))

    def _render_text(self, font: pygame.font.Font, text: str,
                     color: Tuple[int, int, int]) -> pygame.Surface:
        key = (id(font), text, color)
        image = self._text_cache.get(key)
        if image is None:
            if len(self._text_cache) >= TEXT_CACHE_LIMIT:
                self._text_cache.clear()
            image = self._text_cache[key] = font.render(text, True, color)
        return image
