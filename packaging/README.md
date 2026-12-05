# Đóng gói T-Rex of PTITer

Cần venv có sẵn: `python3 -m venv .venv && .venv/bin/pip install pygame pygbag pyinstaller`

| Bản | Lệnh | Kết quả |
|---|---|---|
| macOS app | `packaging/build_mac.sh` | `dist/T-Rex of PTITer.app` (Dock hiện đúng tên + icon) |
| Web (itch.io) | `packaging/build_web.sh` | `dist/T-Rex-of-PTITer-web.zip` |
| Web, chạy thử | `packaging/build_web.sh --serve` | mở http://localhost:8000 |

## Đăng lên GitHub Pages (tự động)
Workflow `.github/workflows/pages.yml` chạy test, build bản web và đăng lên Pages mỗi lần push lên `master`.
1. Bật một lần: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
2. Push lên `master` (hoặc tab **Actions → Deploy to Pages → Run workflow**).
3. Link: `https://<chủ-repo>.github.io/game-dino-python/`.

## Đăng lên itch.io
1. Tạo project mới, **Kind of project: HTML**.
2. Upload `dist/T-Rex-of-PTITer-web.zip`, tick **This file will be played in the browser**.
3. **Viewport**: 960 × 540 trở lên (trang tự co giãn khung game 600×300 theo tỉ lệ).
4. Bật **Fullscreen button**, lưu ở chế độ Draft để chơi thử trước khi Public.

## Lưu ý
- Bản web cần internet: trình chạy Python được tải từ CDN của pygbag.
- Trình duyệt bắt người chơi bấm/click một lần trước khi game có tiếng.
- Kỷ lục bản web lưu trong localStorage của trình duyệt; bản desktop lưu ở thư mục dữ liệu người dùng.
- `icon.icns`/`icon.png` sinh từ `assets/dino6.png` bằng `packaging/make_icon.py`.
- App macOS chưa ký: lần đầu mở phải chuột phải → Open.
