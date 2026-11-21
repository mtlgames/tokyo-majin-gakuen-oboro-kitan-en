"""Compact contact sheets of numbered TIMs from a `tim.py sweep` index, for a cheap first-pass text survey.

    python -X utf8 tools/timsheet.py work/gfx/sweep/index.tsv OUTDIR FIRST LAST [--per 72] [--cell 104x80]
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tim  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('index')
    ap.add_argument('out')
    ap.add_argument('first', type=int)
    ap.add_argument('last', type=int)
    ap.add_argument('--per', type=int, default=72)
    ap.add_argument('--cell', default='104x80')
    a = ap.parse_args()
    from PIL import Image, ImageDraw
    cw, ch = map(int, a.cell.split('x'))
    root = Path(__file__).resolve().parents[1]
    rows = [l.rstrip('\n').split('\t') for l in open(a.index, encoding='utf-8')]
    rows = [r for r in rows if a.first <= int(r[0]) <= a.last]
    cache = {}
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for s in range(0, len(rows), a.per):
        chunk = rows[s:s + a.per]
        cols = min(12, len(chunk))
        sheet = Image.new('RGB', (cw * cols, ch * -(-len(chunk) // cols)), (40, 40, 60))
        d = ImageDraw.Draw(sheet)
        for k, r in enumerate(chunk):
            f, off = r[1], int(r[2], 16)
            if f not in cache:
                cache[f] = (root / f).read_bytes()
            im = tim.image(tim.parse(cache[f], off))
            im.thumbnail((cw - 2, ch - 10))
            x, y = cw * (k % cols), ch * (k // cols)
            sheet.paste(im, (x + 1, y + 10), im)
            d.text((x + 1, y - 1), r[0], fill=(255, 255, 0))
        name = out / f'c{int(chunk[0][0]):04d}-{int(chunk[-1][0]):04d}.png'
        sheet.save(name)
        print(name)


if __name__ == '__main__':
    main()
