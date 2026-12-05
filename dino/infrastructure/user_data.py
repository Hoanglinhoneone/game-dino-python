"""Thư mục dữ liệu riêng của người chơi, theo quy ước từng hệ điều hành.

Không ghi cạnh code: khi đóng gói thành app, thư mục cài đặt thường chỉ đọc.
"""
import os
import sys
from pathlib import Path


def user_data_dir(app_folder: str) -> Path:
    home = Path.home()
    if sys.platform == "darwin":
        base = home / "Library" / "Application Support"
    elif sys.platform == "win32":
        base = Path(os.environ.get("APPDATA") or home / "AppData" / "Roaming")
    else:
        base = Path(os.environ.get("XDG_DATA_HOME") or home / ".local" / "share")
    return base / app_folder
