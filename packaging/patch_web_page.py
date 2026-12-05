"""Sửa trang index.html do pygbag sinh ra: giữ tỉ lệ khung game và nét pixel.

Trang gốc cho canvas giãn 100% theo khung trình duyệt nên game 600×300 bị méo
(ví dụ thành hình vuông trên màn 4:3). `object-fit: contain` giữ tỉ lệ, phần
thừa thành viền. Chạy: python packaging/patch_web_page.py <đường-dẫn-index.html>
"""
import sys
from pathlib import Path

MARKER = "/* trex-canvas-fit */"
STYLE = f"""<style>
    {MARKER}
    canvas.emscripten {{
        object-fit: contain;        /* giữ tỉ lệ 2:1, không kéo méo */
        image-rendering: pixelated; /* phóng to vẫn sắc nét kiểu pixel art */
    }}
</style>
</head>"""


def main(path: Path) -> None:
    html = path.read_text(encoding="utf-8")
    if MARKER in html:
        return
    if "</head>" not in html:
        sys.exit(f"Không tìm thấy </head> trong {path}")
    path.write_text(html.replace("</head>", STYLE, 1), encoding="utf-8")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
