"""Lưu kỷ lục ra file JSON; cài đặt port `HighScoreStore`."""
import json
from pathlib import Path
from typing import Optional


class JsonHighScoreStore:
    def __init__(self, path: Path, legacy_path: Optional[Path] = None) -> None:
        """`legacy_path`: file cũ (bản trước lưu cạnh code), chỉ đọc khi chưa có file mới."""
        self._path = path
        self._legacy_path = legacy_path

    def load(self) -> int:
        for path in (self._path, self._legacy_path):
            if path is not None and path.exists():
                return self._read(path)
        return 0

    def save(self, score: int) -> None:
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text(json.dumps({"high_score": score}), encoding="utf-8")
        except OSError:
            pass  # không ghi được (thư mục chỉ đọc...): game vẫn chạy tiếp

    @staticmethod
    def _read(path: Path) -> int:
        try:
            return int(json.loads(path.read_text(encoding="utf-8"))["high_score"])
        except (OSError, ValueError, KeyError, TypeError):
            return 0  # file hỏng: coi như chưa có kỷ lục


class BrowserHighScoreStore:
    """Bản web: lưu kỷ lục vào localStorage của trình duyệt, nên tải lại trang vẫn còn.

    `platform.window` là cầu nối tới JavaScript mà pygbag cung cấp; ngoài trình
    duyệt (hoặc khi trình duyệt chặn lưu trữ) thì chỉ giữ trong RAM.
    """

    def __init__(self, key: str) -> None:
        self._key = key
        self._score = 0
        try:
            import platform
            self._storage = platform.window.localStorage
        except (ImportError, AttributeError):
            self._storage = None

    def load(self) -> int:
        try:
            self._score = int(self._storage.getItem(self._key) or 0)
        except Exception:  # cầu nối JS có thể ném lỗi bất kỳ
            pass
        return self._score

    def save(self, score: int) -> None:
        self._score = score
        try:
            self._storage.setItem(self._key, str(score))
        except Exception:
            pass
