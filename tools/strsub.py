"""English captions for the STR videos (MAJINKOU.STR: epilogue montage, name captions + typed subtitles).

    python -X utf8 tools/strsub.py decode MAJINKOU      # jPSXdec -> work/str_en/MAJINKOU_frames/fNNNN.png (once)
    python -X utf8 tools/strsub.py scan MAJINKOU        # caption timing -> script/str/MAJINKOU.tsv (keeps ja/en)
    python -X utf8 tools/strsub.py crops MAJINKOU       # zoomed crops of each caption for transcription
    python -X utf8 tools/strsub.py render MAJINKOU [--only N,..]  # English frames -> work/str_en/MAJINKOU_en/
    python -X utf8 tools/strsub.py build MAJINKOU       # render + jPSXdec partial-replace -> work/str_en/MAJINKOU.STR

build.py calls `english(name)`: the re-encoded STR, rebuilt only when the TSV or this file changed (stamp file).
jPSXdec: tools/jpsxdec/ (github.com/m35/jpsxdec v2.0, needs Java 8+). docs/re/graphics.md "STR videos".
"""
import argparse
import csv
import hashlib
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
TREE = ROOT / 'work/disc/tree'
WORK = ROOT / 'work/str_en'
JAR = ROOT / 'tools/jpsxdec/jpsxdec_v2.0/jpsxdec.jar'
FONT = ROOT / 'font'
COLS = ['id', 'kind', 'start', 'end', 'x', 'y', 'w', 'h', 'ja', 'en']
SUB_Y = (166, 196)       # subtitle rows (typed, picture-tinted): y 169-177 and 184-192
NAME_Y = (96, 126)       # name caption (white on black)


def tsv_path(name):
    return ROOT / 'script/str' / f'{name}.tsv'


def frames(name):
    return WORK / f'{name}_frames'


def load(name):
    with open(tsv_path(name), encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    for r in rows:
        assert len(r) == len(COLS) and None not in r.values(), r
    return rows


def save(name, rows):
    p = tsv_path(name)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, COLS, delimiter='\t', lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def jpsxdec(*args):
    WORK.mkdir(parents=True, exist_ok=True)       # jPSXdec writes its *.log files to the cwd
    subprocess.run(['java', '-jar', str(JAR), *map(str, args)], check=True, stdout=subprocess.DEVNULL, cwd=WORK)


def index(name, src):
    idx = WORK / f'{name}.idx'
    WORK.mkdir(parents=True, exist_ok=True)
    jpsxdec('-f', src, '-x', idx)
    return idx


def decode(name):
    out = frames(name)
    jpsxdec('-x', index(name, TREE / f'{name}.STR'), '-i', 0, '-vf', 'png', '-dir', out, '-noaud')
    for f in out.glob('*.png'):          # "<name>.STR[0][0012].png" -> f0012.png
        f.rename(out / f'f{int(f.stem.rsplit("[", 1)[1][:-1]):04d}.png')


def gray(name, i):
    return Image.open(frames(name) / f'f{i:04d}.png').convert('L')


def sub_mask(im):
    """Typed subtitle strokes: brighter than their 7x7 median (the picture under them is dark and soft)."""
    band = im.crop((0, SUB_Y[0], im.width, SUB_Y[1]))
    d = np.asarray(band, int) - np.asarray(band.filter(ImageFilter.MedianFilter(7)), int)
    return d > 20


def name_mask(im, y0=NAME_Y[0], y1=NAME_Y[1]):
    """Name caption strokes: bright pixels well above their 9x9 median (beside the picture, or over its edge)."""
    band = im.crop((0, y0, im.width, y1))
    a = np.asarray(band, int)
    return (a > 120) & (a - np.asarray(band.filter(ImageFilter.MedianFilter(9)), int) > 60)


def runs(flags, gap=2, least=4):
    """[start, end] runs of True allowing `gap` False frames inside; drop runs shorter than `least`."""
    out, cur, miss = [], None, 0
    for i, f in enumerate(flags):
        if f:
            if cur is None:
                cur = [i, i]
            cur[1], miss = i, 0
        elif cur is not None:
            miss += 1
            if miss > gap:
                out.append(cur)
                cur, miss = None, 0
    if cur:
        out.append(cur)
    return [r for r in out if r[1] - r[0] + 1 >= least]


def pages(cnt, a, b):
    """Split a subtitle run where the ink count dips (the box clears, then the next line types in): a dip is a
    frame under 35% of the peak of the 8 frames before it; the split goes at the dip's lowest frame."""
    low = [cnt[i] < 0.35 * max(cnt[max(a, i - 8):i] or [0]) for i in range(a, b + 1)]
    out, s, k = [], a, 0
    while k <= b - a:
        if low[k]:
            j = k
            while j + 1 <= b - a and low[j + 1]:
                j += 1
            cut = a + min(range(k, j + 1), key=lambda t: cnt[a + t])
            if cut - 1 >= s:
                out.append([s, cut - 1])
            s, k = cut + 1, j + 1
        else:
            k += 1
    if s <= b:
        out.append([s, b])
    return out


def bbox(masks, y0):
    m = np.any(masks, axis=0)
    ys, xs = np.nonzero(m)
    return xs.min(), ys.min() + y0, xs.max() - xs.min() + 1, ys.max() - ys.min() + 1


def scan(name):
    n = len(list(frames(name).glob('f*.png')))
    subs, names = [], []
    for i in range(n):
        im = gray(name, i)
        subs.append(sub_mask(im))
        names.append(name_mask(im))
    # the TSV's rects were then corrected by hand (picture specks widen the scanned boxes): never overwrite it
    assert not tsv_path(name).exists(), f'{tsv_path(name)} exists (hand-fixed rects): move it away to rescan'
    old, rows = {}, []
    for kind, masks, y0, least in (('name', names, NAME_Y[0], 20), ('sub', subs, SUB_Y[0], 6)):
        cnt = [int(m.sum()) for m in masks]
        spans = runs([c >= 12 for c in cnt], gap=1 if kind == 'sub' else 3)
        if kind == 'sub':
            spans = [p for a, b in spans for p in pages(cnt, a, b)]
        for a, b in spans:
            if b - a + 1 < least:
                continue
            peak = max(cnt[a:b + 1])
            full = [i for i in range(a, b + 1) if cnt[i] >= 0.6 * peak]   # drop stray specks at the edges
            x, y, w, h = bbox([masks[i] for i in full], y0)
            if kind == 'sub':      # rows are y 169-177 and 184-192; specks of the picture above them are noise
                two = any(masks[i][184 - SUB_Y[0]:193 - SUB_Y[0]].sum() > 20 for i in full)
                y, h = 169, 24 if two else 9
            r = old.get((kind, str(a)), {})
            rows.append({'kind': kind, 'start': a, 'end': b, 'x': x, 'y': y, 'w': w, 'h': h,
                         'ja': r.get('ja', ''), 'en': r.get('en', '')})
    rows.sort(key=lambda r: (int(r['start']), r['kind']))
    for k, r in enumerate(rows):
        r['id'] = f'{name}-{k:03d}'
    save(name, rows)
    print(len(rows), 'captions ->', tsv_path(name))


def crops(name):
    rows = load(name)
    out = WORK / f'{name}_crops'
    out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for r in rows:
        s, e, x, y, w, h = (int(r[k]) for k in ('start', 'end', 'x', 'y', 'w', 'h'))
        fr = e - 1 if r['kind'] == 'sub' else (s + e) // 2   # a subtitle is fully typed just before it clears
        im = Image.open(frames(name) / f'f{fr:04d}.png').crop((x - 3, y - 3, x + w + 3, y + h + 3))
        im = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
        im.save(out / f'{r["id"]}.png')
        tiles.append((r['id'], im))
    for k in range(0, len(tiles), 14):            # contact sheets: id label above each crop
        part = tiles[k:k + 14]
        sh = Image.new('RGB', (700, sum(t.height + 14 for _, t in part)), (60, 0, 60))
        d, y = ImageDraw.Draw(sh), 0
        for i, t in part:
            d.text((2, y), i, fill=(255, 255, 0))
            sh.paste(t, (0, y + 13))
            y += t.height + 14
        sh.save(out / f'sheet_{k // 14}.png')
    print(len(rows), 'crops ->', out)


# ---------------------------------------------------------------- render

def font(file, size):
    return ImageFont.truetype(str(FONT / file), size)


def reveal(name, r):
    """Per frame of a subtitle, the share of each JP row typed so far (rightmost ink / final rightmost ink)."""
    s, e, x, y, w, h = (int(r[k]) for k in ('start', 'end', 'x', 'y', 'w', 'h'))
    out = []
    for i in range(s, e + 1):
        band = gray(name, i).crop((x, y, x + w, y + h))
        m = np.asarray(band, int) - np.asarray(band.filter(ImageFilter.MedianFilter(7)), int) > 20
        cols = np.nonzero(m.sum(0) > 1)[0]
        out.append((cols.max() + 1) / w if len(cols) else 0.0)
    best = 0.0
    for k, v in enumerate(out):          # typing only advances
        best = max(best, v)
        out[k] = best
    return [min(1.0, v / (best or 1)) for v in out]


def ink(name, r, i, thr=8):
    """Pixels in a caption's rect brighter than their 7x7 median by thr (faint: catches text fading out)."""
    x, y, w, h = (int(r[k]) for k in ('x', 'y', 'w', 'h'))
    band = gray(name, i).crop((x, y, x + w, y + h))
    return int((np.asarray(band, int) - np.asarray(band.filter(ImageFilter.MedianFilter(7)), int) > thr).sum())


def tails(name, rows, n):
    """Frames past a caption's scanned end where its text is still fading out with the picture (the scan's
    threshold loses it early; those frames showed Japanese in game) -> {id: [(frame, 0..1 strength)]}.
    Names also get fade-in frames before their start (they slide in from the side)."""
    out = {}
    for k, r in enumerate(rows):
        s, e = int(r['start']), int(r['end'])
        same = [int(q['start']) for q in rows[k + 1:] if (q['kind'] == 'name') == (r['kind'] == 'name')]
        stop = min(same + [n]) - 1                # never into the next caption of the same kind
        ref = max(ink(name, r, i) for i in range(max(s, e - 3), e + 1)) or 1
        got, i = [], e + 1
        while i <= min(stop, e + 30) and ink(name, r, i) > 0.12 * ref:
            got.append((i, min(1.0, ink(name, r, i) / ref)))
            i += 1
        if r['kind'] == 'name':
            prev = [int(q['end']) for q in rows[:k] if q['kind'] == 'name']
            i = s - 1
            while i > max(prev + [-1]) and i >= s - 15 and ink(name, r, i) > 0.12 * ref:
                got.append((i, min(1.0, ink(name, r, i) / ref)))
                i -= 1
        out[r['id']] = got
    return out


def level(name, r, i):
    """Brightness of a name caption in frame i (it fades in and out), 0..1 of white."""
    x, y, w, h = (int(r[k]) for k in ('x', 'y', 'w', 'h'))
    a = np.asarray(gray(name, i).crop((x, y, x + w, y + h)), int)
    return min(1.0, np.percentile(a, 99) / 235)


def cover(im, box, feather=3):
    """Hide the Japanese in box: median-filter it away, then darken the band with soft edges."""
    x0, y0, x1, y1 = box
    sm = im.filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.GaussianBlur(2))
    alpha = Image.new('L', im.size, 0)
    ImageDraw.Draw(alpha).rectangle(box, fill=255)
    alpha = alpha.filter(ImageFilter.GaussianBlur(feather))
    dark = Image.eval(sm, lambda v: v * 45 // 100)
    return Image.composite(dark, im, alpha)


def lines_of(text):
    return text.split('\\n')


# kind -> font size, first row top (from y), row step. rub = a 'sub' with ruby above row 1 (y = ruby top),
# big = the closing scene's larger rows with ruby (y 182-219)
SUB = {'sub': (11, -2, 15), 'rub': (11, 7, 15), 'big': (14, 4, 20)}


def sub_box(r):
    """The area a subtitle covers: the JP rows and the English rows, whichever reach further."""
    x, y, w, h = (int(r[k]) for k in ('x', 'y', 'w', 'h'))
    size, top, step = SUB[r['kind']]
    f = font('LiberationSansNarrow-Regular.ttf', size)
    lines = lines_of(r['en'])
    tag = re.match(r'\[[^\]]*\] ', lines[0])
    indent = f.getlength(tag[0]) if tag else 0
    en_w = max(f.getlength(ln) + (indent if k else 0) for k, ln in enumerate(lines))
    return (max(0, x - 3), y - 3, min(319, max(x + w, x + int(en_w) + 1) + 3),
            max(y + h, y + top + step * len(lines)) + 2), x + en_w


def problems(name):
    """English that runs off the screen (subtitles) or has more rows than the caption allows."""
    out = []
    for r in load(name):
        n = len(lines_of(r['en']))
        if r['kind'] in SUB:
            right = sub_box(r)[1]
            if right > 316 or n > 2:
                out.append(f'{r["id"]}: {n} rows, ends at x {right:.0f} (max 316)')
        elif n != len(lines_of(r['ja'])):
            out.append(f'{r["id"]}: {n} rows for {len(lines_of(r["ja"]))} JP rows')
    return out


def draw_sub(im, r, arg):
    """English subtitle, left-aligned at the JP start; typed in at the JP's pace (arg = (typed share, strength))."""
    frac, lv = arg
    x, y = int(r['x']), int(r['y'])
    size, top, step = SUB[r['kind']]
    f = font('LiberationSansNarrow-Regular.ttf', size)
    d = ImageDraw.Draw(im)
    lines = lines_of(r['en'])
    shown = round(frac * sum(len(ln) for ln in lines))
    tag = re.match(r'\[[^\]]*\] ', lines[0])
    indent = f.getlength(tag[0]) if tag else 0          # later rows start under the text, like the JP
    for k, ln in enumerate(lines):
        part = ln[:max(0, shown)]
        shown -= len(ln)
        if part:
            tx, ty = x + (indent if k else 0), y + top + k * step
            d.text((tx + 1, ty + 1), part, font=f, fill=(0, 0, 0))
            d.text((tx, ty), part, font=f, fill=tuple(round(c * lv) for c in (236, 228, 170)))


def unname(im, r, sliding=False):
    """Remove a name caption's strokes only (it can overlap the picture's edge): pixels above the local
    background (15x15 20th percentile: black beside the picture, the dim picture under its edge), grown by two,
    take the background."""
    x, y, w, h = (int(r[k]) for k in ('x', 'y', 'w', 'h'))
    # the caption slides in from the side as it fades in (over the picture too): 40 px wider where the
    # background is black, and while `sliding` (its first frames) bright strokes anywhere along the row
    box = (0 if sliding else max(0, x - 40), max(0, y - 6),
           im.width if sliding else min(im.width, x + w + 40), min(im.height, y + h + 6))
    part = im.crop(box)
    bg = part.filter(ImageFilter.RankFilter(15, 15 * 15 // 5))
    bgl = np.asarray(bg.convert('L'), int)
    lum = np.asarray(part.convert('L'), int)
    hi = lum - bgl > 14
    inside = np.zeros_like(hi)
    inside[:, max(0, x - 6 - box[0]):x + w + 6 - box[0]] = True
    hi &= inside | (bgl < 20) | (sliding & (lum > 140) & (lum - bgl > 50))
    m = Image.fromarray((hi * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))
    im.paste(Image.composite(bg, part, m), box[:2])


def draw_name(im, r, lv):
    """Name caption (or credit): each line centred on the JP caption, lines spread evenly over its height."""
    x, y, w, h = (int(r[k]) for k in ('x', 'y', 'w', 'h'))
    lines = lines_of(r['en'])
    f = font('LiberationSansNarrow-Regular.ttf', 17 if len(lines) == 1 else 13)
    d = ImageDraw.Draw(im)
    c = round(240 * lv)
    for k, ln in enumerate(lines):
        d.text((x + w / 2, y + h * (k + 0.5) / len(lines)), ln, font=f, fill=(c, c, c), anchor='mm')


def render(name, only=None):
    rows = [r for r in load(name) if r['en']]
    assert rows, f'{tsv_path(name)} has no English yet'
    out = WORK / f'{name}_en'
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    per = {}                           # frame -> [(row, arg)]
    tail = tails(name, rows, len(list(frames(name).glob('f*.png'))))
    for r in rows:
        if only and r['id'] not in only:
            continue
        s, e = int(r['start']), int(r['end'])
        if r['kind'] in SUB:
            for i, fr in zip(range(s, e + 1), reveal(name, r)):
                per.setdefault(i, []).append((r, (fr, 1.0)))
            for i, lv in tail[r['id']]:
                per.setdefault(i, []).append((r, (1.0, lv)))
        else:
            for i in [*range(s, e + 1), *(i for i, _ in tail[r['id']])]:
                per.setdefault(i, []).append((r, level(name, r, i)))
    for i, items in sorted(per.items()):
        im = Image.open(frames(name) / f'f{i:04d}.png').convert('RGB')
        for r, _ in items:
            if r['kind'] in SUB:
                im = cover(im, sub_box(r)[0])
            else:
                unname(im, r, sliding=i < int(r['start']) + 10)
        for r, arg in items:
            (draw_sub if r['kind'] in SUB else draw_name)(im, r, arg)
        im.save(out / f'f{i:04d}.png')
    print(len(per), 'frames ->', out)
    return out, sorted(per)


def stamp(name):
    h = hashlib.sha1(tsv_path(name).read_bytes() + Path(__file__).read_bytes())
    return h.hexdigest()


def build(name):
    out, done = render(name)
    xml = WORK / f'{name}_replace.xml'
    # whole-frame <replace>: jPSXdec 2.0's <partial-replace> decoded the new macroblocks at about half contrast
    # (blocky grey squares) on this video; a whole frame re-encodes at qscale 2 and fits
    body = ''.join(f'  <replace frame="{i}">{(out / f"f{i:04d}.png").as_posix()}</replace>\n' for i in done)
    xml.write_text(f'<?xml version="1.0"?>\n<str-replace version="0.3">\n{body}</str-replace>\n', 'utf-8')
    dst = WORK / f'{name}.STR'
    shutil.copyfile(TREE / f'{name}.STR', dst)
    jpsxdec('-x', index(name + '_en', dst), '-i', 0, '-replaceframes', xml)
    (WORK / f'{name}.stamp').write_text(stamp(name))
    print(dst)
    return dst


def english(name):
    """build.py: the English STR bytes, rebuilt if the TSV or this tool changed since the last build."""
    dst, st = WORK / f'{name}.STR', WORK / f'{name}.stamp'
    if not (dst.exists() and st.exists() and st.read_text() == stamp(name)):
        if not frames(name).exists():
            decode(name)
        build(name)
    return dst.read_bytes()


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['decode', 'scan', 'crops', 'render', 'build', 'check'])
    ap.add_argument('name')
    ap.add_argument('--only', help='render: comma-separated caption ids')
    a = ap.parse_args()
    if a.cmd == 'render':
        render(a.name, set(a.only.split(',')) if a.only else None)
    elif a.cmd == 'check':
        p = problems(a.name)
        print(*p, sep='\n')
        sys.exit(1 if p else 0)
    else:
        globals()[a.cmd](a.name)
    sys.exit(0)
