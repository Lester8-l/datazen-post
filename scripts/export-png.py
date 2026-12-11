#!/usr/bin/env python3
"""Export deck cards to fresh, validated PNGs via headless Chrome.

Usage:
    python export-png.py deck.html
    python export-png.py deck.html --out release/ --scale 2

Serve the deck locally so its assets and fonts use the same URLs as the preview.
Render into a temporary directory and publish only after every card is verified.
"""
import argparse
import json
import os
import pathlib
import re
import shutil
import struct
import subprocess
import tempfile

import _serve
from _cards import read_cards
from _formats import dimensions


CHROME_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium",
    "/usr/bin/chromium-browser",
]


ISOLATE = """
<style>
  html,body{margin:0!important;padding:0!important;background:#fff!important;overflow:hidden!important}
  .toolbar,.controls,.btn-edit,.btn-pdf,.hint,[data-noexport]{display:none!important}
  .deck{display:block!important;gap:0!important;margin:0!important;padding:0!important;max-width:none!important}
  .card-wrap:not(:has(%s)),.card:not(%s){display:none!important}
  .card-wrap:has(%s){display:block!important;margin:0!important;padding:0!important;gap:0!important;zoom:1!important}
  .card{box-shadow:none!important;margin:0!important;transform:none!important}
</style>
</head>"""
INVALID_NAME = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
PNG_HEADER = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
PNG_END = b"\x00\x00\x00\x00IEND\xaeB\x60\x82"


def find_browser(explicit=None):
    if explicit:
        return explicit
    for p in CHROME_CANDIDATES:
        if pathlib.Path(p).exists():
            return p
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    home = pathlib.Path.home() / ".agent-browser" / "browsers"
    if home.exists():
        for exe in home.glob("chrome-*/chrome.exe"):
            return str(exe)
    raise SystemExit("找不到 Chrome / Edge，請用 --chrome <path> 指定。")



def card_names(raw):
    names = [card.filename for card in read_cards(raw)]
    for name in names:
        if not name or name[-1] in ". " or INVALID_NAME.search(name) or pathlib.PureWindowsPath(name).is_reserved():
            raise ValueError(f"卡片 data-filename 缺失或包含無效檔名：{name!r}。")
    if len({name.casefold() for name in names}) != len(names):
        raise ValueError("卡片 data-filename 重複，請逐張設定唯一檔名。")
    return names


def isolate(raw, name):
    selector = ".card[data-filename=" + json.dumps(name, ensure_ascii=False) + "]"
    if "</head>" not in raw:
        raise ValueError("deck HTML 需要有 </head>。")
    return raw.replace("</head>", ISOLATE % (selector, selector, selector), 1)


def validate_png(path, expected):
    try:
        with path.open("rb") as png:
            header = png.read(24)
            if len(header) != 24 or not header.startswith(PNG_HEADER):
                raise ValueError("瀏覽器冇產生有效 PNG。")
            size = struct.unpack(">II", header[16:24])
            if size != expected:
                raise ValueError(f"尺寸 {size[0]}×{size[1]}，預期 {expected[0]}×{expected[1]}。")
            png.seek(-len(PNG_END), os.SEEK_END)
            if png.read() != PNG_END:
                raise ValueError("PNG 寫入未完成。")
    except OSError as problem:
        raise ValueError("搵唔到今次產生嘅 PNG，或者檔案無法讀取。") from problem


def render_card(raw, name, root, base, staging, browser, width, height, scale, wait):
    page = None
    png = staging / (name + ".png")
    try:
        # Keep this page beside the deck so relative image and font URLs still resolve.
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=root,
                                         prefix=".dz-render-", suffix=".html", delete=False) as file:
            page = pathlib.Path(file.name)
            file.write(isolate(raw, name))
        command = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            f"--user-data-dir={staging / 'browser-profile'}",
            "--run-all-compositor-stages-before-draw",
            f"--force-device-scale-factor={scale}",
            f"--window-size={width},{height}",
            f"--virtual-time-budget={wait}",
            f"--screenshot={png}",
            _serve.url(base, page, root),
        ]
        result = subprocess.run(command, capture_output=True, text=True, encoding="utf-8",
                                errors="replace", timeout=max(45, wait / 1000 + 30))
        if result.returncode:
            details = result.stderr.strip()[-240:]
            raise ValueError(f"瀏覽器匯出失敗（exit {result.returncode}）。{details}")
        validate_png(png, (width * scale, height * scale))
    except subprocess.TimeoutExpired as problem:
        raise ValueError("瀏覽器匯出逾時。") from problem
    finally:
        if page is not None:
            page.unlink(missing_ok=True)
    return png


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("deck")
    ap.add_argument("--out", default=None, help="輸出目錄（預設 deck 同層 out/）")
    ap.add_argument("--chrome", default=None)
    ap.add_argument("--width", type=int, help="覆寫畫布寬度，預設按 HTML 已選版型")
    ap.add_argument("--height", type=int, help="覆寫畫布高度，預設按 HTML 已選版型")
    ap.add_argument("--scale", type=int, default=1, help="device scale factor，2 = 2160×2700")
    ap.add_argument("--wait", type=int, default=15000)
    args = ap.parse_args()
    deck = pathlib.Path(args.deck).resolve()
    root = deck.parent
    out_dir = pathlib.Path(args.out).resolve() if args.out else root / "out"
    browser = find_browser(args.chrome)
    try:
        raw = deck.read_text(encoding="utf-8")
        width, height = dimensions(raw, args.width, args.height)
        if min(width, height, args.scale, args.wait) < 1:
            ap.error("寬、高、倍數同等候時間都要大過 0。")
        names = card_names(raw)
        out_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix=".dz-export-", dir=out_dir, ignore_cleanup_errors=True) as scratch:
            staging = pathlib.Path(scratch)
            with _serve.serve(root) as base:
                files = []
                for name in names:
                    try:
                        files.append(render_card(raw, name, root, base, staging, browser,
                                                 width, height, args.scale, args.wait))
                    except (ValueError, OSError) as problem:
                        raise ValueError(f"{name}：{problem}") from problem
            for png in files:
                png.replace(out_dir / png.name)
        print(f"✓ 已匯出並核對 {len(names)} 張 {width * args.scale}×{height * args.scale} PNG：{out_dir}")
        print("  " + "、".join(name + ".png" for name in names))
    except (OSError, ValueError) as problem:
        raise SystemExit(f"匯出失敗：{problem}") from None


if __name__ == "__main__":
    main()
