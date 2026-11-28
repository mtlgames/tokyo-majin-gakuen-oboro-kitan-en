"""Inspect room erasure before lettering and palette mapping.

    python -X utf8 tools/debug/roomfill.py OUT [ROOM ...]

Writes original/mask/fill/final PNGs and pixel hashes for regression comparisons.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import bgtext  # noqa: E402
import inpaint  # noqa: E402
import tim  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('out', type=Path)
    ap.add_argument('rooms', nargs='*')
    ap.add_argument('--shift-config', type=Path, help='draft room-name -> shift options, without changing the spec')
    args = ap.parse_args()
    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    spec = json.loads(bgtext.SPEC.read_text('utf-8'))
    if args.shift_config:
        for name, options in json.loads(args.shift_config.read_text('utf-8')).items():
            spec['rooms'][name].update(fill='shift', shift=options)
    original_fill = bgtext.fill
    hashes = {}
    for name, room in spec['rooms'].items():
        if name == '_' or args.rooms and name not in args.rooms:
            continue

        def capture(img, hole, polys, **kwargs):
            img.save(out / f'{name}-original.png')
            hole.save(out / f'{name}-mask.png')
            ban = Image.new('L', img.size)
            for p in polys:
                ImageDraw.Draw(ban).polygon([tuple(v) for v in p], fill=255)
            forbid = ndi.distance_transform_edt(np.array(ban) == 0) <= 4
            effective = ndi.distance_transform_edt(np.array(hole) == 0) <= inpaint.DILATION
            effective_img = Image.fromarray(effective.astype(np.uint8) * 255)
            effective_img.save(out / f'{name}-effective-mask.png')
            overlay = Image.blend(img, Image.new('RGB', img.size, (255, 0, 255)), 0.4)
            Image.composite(overlay, img, effective_img).save(out / f'{name}-mask-overlay.png')
            detail = inpaint._background_detail(np.array(img), effective | forbid)
            result = original_fill(img, hole, polys, **kwargs)
            result.save(out / f'{name}-fill.png')
            if kwargs.get('method') == 'shift':
                trace = []
                check = inpaint.shift_fill(np.array(img), effective, effective | forbid,
                                           kwargs.get('shift') or {}, trace)
                assert np.array_equal(check, np.array(result))
                (out / f'{name}-donors.json').write_text(json.dumps(trace, indent=2) + '\n', encoding='utf-8')
                print(f'  {len(trace)} shift donors -> {out / f"{name}-donors.json"}')
            print(f'{name}: detail={detail:.3f}, method={kwargs.get("method", "patch")}, hole={hole.getbbox()}')
            return result

        bgtext.fill = capture
        result = bgtext.rooms(dict(spec, rooms={name: room}))
        pixels = {t['off']: p for t, p in result}
        parts = [bgtext.find(k) for k in room['pair']]
        grid = room.get('grid') or [(0, 0), (parts[0]['w'] * 2, 0)]
        final = Image.new('RGB', (max(x + t['w'] * 2 for t, (x, _) in zip(parts, grid)),
                                  max(y + t['h'] for t, (_, y) in zip(parts, grid))))
        packed = []
        for t, xy in zip(parts, grid):
            px = pixels.get(t['off'], t['pix'])
            packed.append(px)
            final.paste(tim.image(dict(t, pix=px)).convert('RGB'), tuple(xy))
        final.save(out / f'{name}-final.png')
        hashes[name] = hashlib.sha1(b''.join(packed)).hexdigest()
        print(f'  bpp={[t["bpp"] for t in parts]}, final sha1={hashes[name]}')
    bgtext.fill = original_fill
    (out / 'hashes.json').write_text(json.dumps(hashes, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
