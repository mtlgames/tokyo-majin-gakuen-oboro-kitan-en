"""Message-box ink extents per frame, for the width gate (docs/re/windows.md).

    python -X utf8 tools/debug/inkrows.py DIR [--y0 195] [--y1 240]
For each frame where the page-wait arrow (blue, x 270-310) appears, prints the frame and each text row as
(top, bottom, leftmost x, rightmost x) of white ink. The arrow itself inks x 283-289 of the last row.
"""
import argparse
from pathlib import Path

from PIL import Image


def rows(im, y0, y1):
    ext = {}
    for y in range(y0, y1):
        xs = [x for x in range(im.width) if min(im.getpixel((x, y))) > 200]
        if xs:
            ext[y] = (min(xs), max(xs))
    groups, cur = [], []
    for y in sorted(ext):
        if cur and y - cur[-1] > 2:
            groups.append(cur)
            cur = []
        cur.append(y)
    if cur:
        groups.append(cur)
    return [(g[0], g[-1], min(ext[y][0] for y in g), max(ext[y][1] for y in g)) for g in groups]


def arrow(im, y0, y1):
    return sum(1 for x in range(270, 310) for y in range(y0, y1)
               if (lambda p: p[2] > 180 and p[0] < 120)(im.getpixel((x, y)))) > 8


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('dir')
    ap.add_argument('--y0', type=int, default=195)
    ap.add_argument('--y1', type=int, default=240)
    a = ap.parse_args()
    prev = False
    for f in sorted(Path(a.dir).glob('f*.png')):
        im = Image.open(f).convert('RGB')
        on = im.size == (320, 240) and arrow(im, a.y0, a.y1)
        if on and not prev:
            print(f.stem, rows(im, a.y0, a.y1))
        prev = on
