"""Render MAP.ARC maps: a CELL entry (tile set) composed by the @MAP entry after it.

    python tools/cellmap.py OUTDIR [MAP.ARC] [--only NEW_HASH_FILE]
CELL: 'CELL', u16 tile w, u16 tile h, u16 tile count, u16 layers, u32 @MAP size; one CLUT per layer (256 x
15-bit); tiles (w*h 8bpp). @MAP: '@MAP', u32 layers, u16 cols, u16 rows, (layers-1) u32 (unknown, 0), then
layers x rows x cols u16 tile indices. Format guessed from the bytes (2026-11-22, phase 1 survey); index bits above the tile count
unknown, rendered masked; layer 0, then the others over it with index 0 as transparent, each with its own CLUT.
"""
import struct
import sys
from pathlib import Path

from PIL import Image, ImageOps

import arc


def clut(e, k):
    return [((v & 31) << 3, (v >> 5 & 31) << 3, (v >> 10 & 31) << 3)
            for v in struct.unpack_from('<256H', e, 16 + 512 * k)]


def render(cell, amap):
    tw, th, n, nclut = struct.unpack_from('<4H', cell, 4)
    tiles = 16 + 512 * nclut
    layers, cols, rows = struct.unpack_from('<I2H', amap, 4)
    im = Image.new('RGB', (cols * tw, rows * th))
    for L in range(layers):
        pal = clut(cell, L)
        idx = struct.unpack_from(f'<{cols * rows}H', amap, 8 + 4 * layers + L * cols * rows * 2)
        for k, v in enumerate(idx):
            t = v % n
            if L and t == 0:
                continue
            tile = Image.new('RGB', (tw, th))
            tile.putdata([pal[b] for b in cell[tiles + t * tw * th: tiles + (t + 1) * tw * th]])
            im.paste(tile, (k % cols * tw, k // cols * th))
    return ImageOps.equalize(im)  # CLUT 0 is very dark (in-game light/modulation unknown); stretch to read it


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    src = sys.argv[2] if len(sys.argv) > 2 else 'work/disc/tree/DATA2/MAP.ARC'
    ents = arc.parse(Path(src).read_bytes())[0]
    for i, e in enumerate(ents):
        if e[:4] == b'CELL' and i + 1 < len(ents) and ents[i + 1][:4] == b'@MAP':
            render(e, ents[i + 1]).save(out / f'map_{i:03d}.png')
            print(i)


if __name__ == '__main__':
    main()
