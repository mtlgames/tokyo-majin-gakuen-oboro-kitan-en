"""Text-region crops of tour frames for visual-QA verdicts, tiled into pages readable at 1:1.

    python -X utf8 tools/debug/textstrip.py work/qa/tour s27_1 s27_2 .. --out work/qa/strips [--rect 0,168,320,72] [--zoom 1]

Crops `--rect` from every f*.png / final.png in each scene dir, drops near-black crops and exact duplicates
(across all scenes too, so the boot logos every warp passes show once), and tiles the rest 3 across, 10 rows a
page, in scene then frame order, each labelled "scene/frame". Contact sheets show frames at half size, where
12-px text is unreadable.
"""
import argparse
import hashlib
from pathlib import Path

from PIL import Image, ImageDraw


def crops(tour, scenes, rect, zoom):
    x, y, w, h = rect
    seen = set()
    for s in scenes:
        d = Path(tour) / s
        for f in sorted(d.glob("f*.png")) + sorted(d.glob("final.png")):
            c = Image.open(f).convert("RGB").crop((x, y, x + w, y + h))
            if max(c.convert("L").getdata()) < 160:  # no bright pixels: no text
                continue
            k = hashlib.sha1(c.tobytes()).hexdigest()
            if k in seen:
                continue
            seen.add(k)
            yield f"{s}/{f.stem}", c.resize((w * zoom, h * zoom), Image.NEAREST)


def pages(items, cols=3, rows=10):
    items = list(items)
    for p in range(0, len(items), cols * rows):
        part = items[p:p + cols * rows]
        cw, ch = part[0][1].width, part[0][1].height + 10
        img = Image.new("RGB", (cols * (cw + 4), ((len(part) + cols - 1) // cols) * ch), (64, 0, 64))
        d = ImageDraw.Draw(img)
        for i, (name, c) in enumerate(part):
            px, py = (i % cols) * (cw + 4), (i // cols) * ch
            d.text((px, py), name, fill=(255, 255, 0))
            img.paste(c, (px, py + 10))
        yield img


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tour")
    ap.add_argument("scenes", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--rect", default="0,168,320,72")
    ap.add_argument("--zoom", type=int, default=1)
    ap.add_argument("--rows", type=int, default=10, help="rows per page (4 for full frames)")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rect = [int(v) for v in a.rect.split(",")]
    for i, img in enumerate(pages(crops(a.tour, a.scenes, rect, a.zoom), rows=a.rows)):
        p = out / f"strip_{i}.png"
        img.save(p)
        print(p, img.size)


if __name__ == "__main__":
    main()
