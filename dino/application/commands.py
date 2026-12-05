"""Lệnh của người chơi, độc lập với bàn phím/thiết bị nhập."""
import enum


class Command(enum.Enum):
    START_OR_JUMP = "start_or_jump"  # bắt đầu/chơi lại ở màn chờ, nhảy khi đang chơi
    JUMP = "jump"
    DOUBLE_JUMP = "double_jump"
    DUCK = "duck"
    BREATHE_FIRE = "breathe_fire"
    SHOOT = "shoot"
    THROW_SANDAL = "throw_sandal"
    TOGGLE_PAUSE = "toggle_pause"
    TOGGLE_MUTE = "toggle_mute"
    QUIT = "quit"  # vòng lặp game xử lý, session bỏ qua
