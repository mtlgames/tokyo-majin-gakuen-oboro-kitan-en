"""Room backgrounds carry each menu label's unselected look baked in: the Japanese in dark glyphs, under the place
the white label sprite is drawn when selected. Find where each label sits in its background.

    python -X utf8 tools/debug/roomshadow.py [ROOM..]

For each room in script/bgtext.json "rooms": slides each label TIM's ink mask over the background pair (256 px
TIM + 64 px strip side by side) and prints the spot where the glyph shape is darkest against its surroundings, as
the "at" [x, y] to store in the spec (searched within 3 px of the stored one). Score near 0 = no baked glyph found (check by eye).
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'tools')]
import bgtext  # noqa: E402
import tim  # noqa: E402


def pair_image(keys, grid=None):
    """Background pair -> RGB image, the strip right of the main part (or the parts at `grid` offsets)."""
    ims = [tim.image(bgtext.find(k)).convert('RGB') for k in keys]
    grid = grid or [(sum(i.width for i in ims[:n]), 0) for n in range(len(ims))]
    out = Image.new('RGB', (max(x + i.width for i, (x, _) in zip(ims, grid)),
                            max(y + i.height for i, (_, y) in zip(ims, grid))))
    for i, xy in zip(ims, grid):
        out.paste(i, tuple(xy))
    return out


def ink(key):
    """Label TIM -> 'L' mask of its ink (not background / transparent)."""
    t = bgtext.find(key)
    _, empty = bgtext.background(t)
    m = Image.new('L', (t['w'] * 2, t['h']))
    m.putdata([0 if v in empty else 255 for v in t['pix']])
    return m


def locate(bg, mask, near=None):
    """(x, y, score): offset where the mask's pixels are darkest relative to a 3-px ring around them."""
    # normalised cross-correlation of the ink mask with the background's darkness over the label's whole rect
    lum = np.asarray(bg.convert('L'), dtype=np.float64)
    m = np.asarray(mask.filter(ImageFilter.GaussianBlur(1)), dtype=np.float64)
    m = m - m.mean()
    H, W = lum.shape
    h, w = m.shape
    oh, ow = H - h + 1, W - w + 1
    dot = np.zeros((oh, ow))
    for v in range(h):
        for u in range(w):
            if m[v, u]:
                dot += m[v, u] * lum[v:v + oh, u:u + ow]
    ii = np.pad(lum, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    i2 = np.pad(lum ** 2, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    win = lambda a: a[h:, w:] - a[:-h, w:] - a[h:, :-w] + a[:-h, :-w]
    n = h * w
    std = np.sqrt(np.maximum(win(i2) / n - (win(ii) / n) ** 2, 1e-6))
    score = dot / (np.sqrt((m ** 2).sum()) * std * np.sqrt(n))
    if near:    # dark hair and shadows elsewhere can score better: search only around the label's column
        keep = np.full(score.shape, np.inf)
        r = near[2] if len(near) > 2 else 12
        y0, x0 = max(near[1] - r, 0), max(near[0] - r, 0)
        keep[y0:near[1] + r + 1, x0:near[0] + r + 1] = 0
        score = score + keep
    y, x = np.unravel_index(np.argmin(score), score.shape)
    return int(x), int(y), round(float(score[y, x]), 1)


def preview(out):
    """Label corner of every room after bgtext.rooms(), 2x, one sheet."""
    spec = json.loads((ROOT / 'script/bgtext.json').read_text('utf-8'))
    res = {t['off']: (t, p) for t, p in bgtext.rooms(spec)}
    names = [n for n in spec['rooms'] if n != '_']
    sheet = Image.new('RGB', (3 * 220, (len(names) + 2) // 3 * 230))
    for i, n in enumerate(names):
        pr = spec['rooms'][n]['pair']
        x0 = min(lab['at'][0] for lab in spec['rooms'][n]['labels'])
        im = Image.new('RGB', (320, 224))
        for k, x in zip(pr, (0, 256)):
            t = bgtext.find(k)
            t, p = res.get(t['off'], (t, t['pix']))
            im.paste(tim.image(dict(t, pix=p)).convert('RGB'), (x, 0))
        box = (0, 0, 110, 115) if x0 < 100 else (205, 0, 315, 115)
        sheet.paste(im.crop(box).resize((220, 230), Image.NEAREST), (i % 3 * 220, i // 3 * 230))
    sheet.save(out)
    print(out)


def main():
    if sys.argv[1:2] == ['--preview']:
        return preview(sys.argv[2])
    spec = json.loads((ROOT / 'script/bgtext.json').read_text('utf-8'))
    for name, room in spec['rooms'].items():
        if name == '_' or sys.argv[1:] and name not in sys.argv[1:]:
            continue
        bg = pair_image(room['pair'], room.get('grid'))
        for lab in room['labels']:     # a new room: give a rough "at" [x, y, radius] read off a screenshot
            at = lab.get('at')
            print(name, lab['tim'], locate(bg, ink(lab['tim']), at if at and len(at) > 2 else at and [*at, 3]))


if __name__ == '__main__':
    main()
