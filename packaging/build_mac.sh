#!/usr/bin/env bash
# Đóng gói bản macOS: dist/T-Rex of PTITer.app (Dock hiện đúng tên game và icon).
# Chạy từ thư mục gốc repo: packaging/build_mac.sh
set -euo pipefail
cd "$(dirname "$0")/.."

APP_NAME="T-Rex of PTITer"
PY=.venv/bin/python

$PY packaging/make_icon.py
$PY -m PyInstaller --noconfirm --clean --windowed \
  --name "$APP_NAME" \
  --icon "$PWD/packaging/build/icon.icns" \
  --osx-bundle-identifier "com.ptiter.trex" \
  --add-data "$PWD/assets:assets" \
  --add-data "$PWD/sound:sound" \
  --add-data "$PWD/04B_19.TTF:." \
  --distpath dist --workpath packaging/build/pyinstaller --specpath packaging/build \
  t-rex.py

echo "Xong: dist/$APP_NAME.app"
