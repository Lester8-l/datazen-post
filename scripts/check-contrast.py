#!/usr/bin/env python3
"""Check contrast on a dark card, or measure actual text boxes on a text-free render.

    python check-contrast.py out/
    python check-contrast.py out/ --regions contrast.json

The region manifest maps PNG basenames to a background PNG (relative to the
manifest) and boxes in exported pixels. Both PNGs must have the same dimensions.
"""
import argparse
import json
from pathlib import Path

try:
    from PIL import Image, ImageColor
except ImportError:
    raise SystemExit("需要 Pillow：python -m pip install Pillow") from None


def linear(value):
    channel = value / 255
    return channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4


R = [0.2126 * linear(value) for value in range(256)]
G = [0.7152 * linear(value) for value in range(256)]
B = [0.0722 * linear(value) for value in range(256)]


def luminance(rgb):
    red, green, blue = rgb
    return R[red] + G[green] + B[blue]


def ratio(one, other):
    low, high = sorted((one, other))
    return (high + 0.05) / (low + 0.05)


def percentile(values, fraction):
    values.sort()
    position = (len(values) - 1) * fraction
    left = int(position)
    right = min(left + 1, len(values) - 1)
    return values[left] + (values[right] - values[left]) * (position - left)


def near_accent(rgb):
    """淺赭 #F2C4A6 嘅強調色大字。亮度約 0.61，唔夠 0.62 門檻，
    唔剔走就會被當成底色，令封面同收尾誤報「亮位偏低」。"""
    red, green, blue = rgb
    return abs(red - 242) < 40 and abs(green - 196) < 40 and abs(blue - 166) < 40


def global_contrast(path):
    with Image.open(path) as image:
        values = [light for rgb in image.convert("RGB").getdata()
                  if (light := luminance(rgb)) < 0.62 and not near_accent(rgb)]
    if len(values) < 1000:
        return None
    median = percentile(values, .50)
    bright = percentile(values, .98)
    return ratio(1, median), ratio(1, bright)


def region_contrasts(png, manifest_path, rule, minimum):
    try:
        background = manifest_path.parent / rule["background"]
        regions = rule["regions"]
        if not isinstance(regions, list) or not regions:
            raise ValueError("冇文字區域。")
        with Image.open(png) as final, Image.open(background) as source:
            if source.size != final.size:
                raise ValueError(f"文字底圖同成品尺寸唔一致：{source.size} / {final.size}。")
            image = source.convert("RGB")
        for region in regions:
            name = region["label"]
            x, y, width, height = region["box"]
            if not all(type(v) is int for v in (x, y, width, height)):
                raise ValueError(f"{name} 嘅座標要用整數像素。")
            if min(x, y) < 0 or min(width, height) < 1 or x + width > image.width or y + height > image.height:
                raise ValueError(f"{name} 嘅座標超出成品。")
            foreground = luminance(ImageColor.getrgb(region["color"]))
            target = float(region.get("min", minimum))
            if not 1 <= target <= 21:
                raise ValueError(f"{name} 嘅對比門檻要介乎 1 至 21。")
            sampled = [ratio(foreground, luminance(rgb))
                       for rgb in image.crop((x, y, x + width, y + height)).getdata()]
            yield name, percentile(sampled, .05), target
    except (KeyError, TypeError, OSError, ValueError) as problem:
        raise ValueError(f"{png.name}：{problem}") from problem


def collect(paths):
    files = []
    for path in map(Path, paths):
        if path.is_dir():
            files.extend(sorted(path.glob("*.png")))
        elif path.suffix.lower() == ".png":
            files.append(path)
    return files


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("paths", nargs="+", help="PNG 檔案或資料夾")
    ap.add_argument("--min", type=float, default=4.5, help="一般正文最低對比")
    ap.add_argument("--min-large", type=float, default=3.0, help="整卡掃描嘅亮位提示門檻")
    ap.add_argument("--regions", type=Path, help="文字區域同無字底圖嘅 JSON 清單")
    args = ap.parse_args()

    files = collect(args.paths)
    if not files:
        raise SystemExit("找不到 PNG。先跑 export-png.py。")
    failed = False
    try:
        if args.regions:
            manifest = json.loads(args.regions.read_text(encoding="utf-8"))
            for png in files:
                if png.name not in manifest:
                    raise ValueError(f"{png.name} 冇對應文字區域設定。")
                for name, actual, target in region_contrasts(png, args.regions, manifest[png.name], args.min):
                    ok = actual >= target
                    failed |= not ok
                    print(f"{'✓' if ok else '✗'} {png.name} · {name}：{actual:.2f}:1（門檻 {target:g}:1）")
        else:
            print("整卡底色掃描。照片、淺底或局部亮位請用 --regions 檢查實際字框。")
            for png in files:
                result = global_contrast(png)
                if result is None:
                    print(f"△ {png.name}：淺底需要按字框檢查。")
                    continue
                median, bright = result
                ok = median >= args.min
                failed |= not ok
                status = "✗" if not ok else "△" if bright < args.min_large else "✓"
                print(f"{status} {png.name}：底色中位 {median:.2f}:1，亮位 {bright:.2f}:1")
    except (OSError, ValueError) as problem:
        raise SystemExit(f"無法完成對比度檢查：{problem}") from None
    if failed:
        raise SystemExit("有文字區域或底色對比不足，調整後再量。")


if __name__ == "__main__":
    main()
