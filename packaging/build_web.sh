#!/usr/bin/env bash
# Đóng gói bản web bằng pygbag: dist/T-Rex-of-PTITer-web.zip (upload lên itch.io).
# Trang web để chạy/đăng GitHub Pages nằm ở packaging/build/web/build/web/.
# Chạy từ thư mục gốc repo: packaging/build_web.sh   (thêm --serve để chạy thử ở localhost:8000)
# Python mặc định là .venv/bin/python; trên CI đặt PYTHON=python.
set -euo pipefail
cd "$(dirname "$0")/.."

PY="${PYTHON:-.venv/bin/python}"
SRC=packaging/build/web   # pygbag gói MỌI file trong thư mục này, nên chỉ chép đúng thứ game cần

"$PY" packaging/make_icon.py
rm -rf "$SRC" && mkdir -p "$SRC/sound"
cp packaging/web_main.py "$SRC/main.py"
cp -R dino "$SRC/"
find "$SRC/dino" -name __pycache__ -type d -prune -exec rm -rf {} +
cp -R assets "$SRC/"
cp sound/*.ogg "$SRC/sound/"
cp 04B_19.TTF "$SRC/"
cp packaging/build/icon.png "$SRC/favicon.png"

if [[ "${1:-}" == "--serve" ]]; then
  "$PY" -m pygbag --title "T-Rex of PTITer" --ume_block 0 "$SRC"
else
  "$PY" -m pygbag --title "T-Rex of PTITer" --build --archive "$SRC"
  "$PY" packaging/patch_web_page.py "$SRC/build/web/index.html"
  (cd "$SRC/build/web" && zip -q ../web.zip index.html)   # cập nhật trang đã sửa vào gói zip
  mkdir -p dist && cp "$SRC/build/web.zip" "dist/T-Rex-of-PTITer-web.zip"
  echo "Xong: dist/T-Rex-of-PTITer-web.zip (upload lên itch.io)"
fi
