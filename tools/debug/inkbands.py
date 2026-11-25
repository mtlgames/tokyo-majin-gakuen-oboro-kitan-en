"""Row bands of letter-coloured pixels in a TIM, to place bgtext boxes.

    python -X utf8 tools/debug/inkbands.py SYSTEM.ARC@0x3dc7000 [--kind red|dark|bright|white] [--x0 N --x1 N]

Prints y0-y1 and the x extent of each band of rows holding pixels of that kind (bgtext.TEXT) inside [x0, x1].
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bgtext  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('key')
ap.add_argument('--kind', default='red')
ap.add_argument('--x0', type=int, default=0)
ap.add_argument('--x1', type=int, default=9999)
ap.add_argument('--gap', type=int, default=2, help='blank rows that end a band')
a = ap.parse_args()
t = bgtext.find(a.key)
if t['bpp'] == 4:
    t = bgtext.as8(t)
w, h = t['w'] * 2, t['h']
cols, _ = bgtext.palette(t)
hit = {i for i, c in enumerate(cols) if bgtext.TEXT[a.kind](*c)}
rows = []
for y in range(h):
    xs = [x for x in range(max(a.x0, 0), min(a.x1 + 1, w)) if t['pix'][y * w + x] in hit]
    rows.append((min(xs), max(xs)) if xs else None)
print(f'{a.key} {w}x{h}')
y = 0
while y < h:
    if rows[y] is None:
        y += 1
        continue
    y0, xs, blank = y, [], 0
    while y < h and blank <= a.gap:
        if rows[y]:
            xs.append(rows[y])
            blank, y1 = 0, y
        else:
            blank += 1
        y += 1
    print(f'  y {y0}-{y1}  x {min(x for x, _ in xs)}-{max(x for _, x in xs)}')
