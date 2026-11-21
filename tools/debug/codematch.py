"""Find a sister-EXE function in this EXE by a masked code match (jal targets, lui/addiu/ori/lw/sw immediates and
branch offsets ignored), and print the immediates that differ: re-finds addresses and buffer sizes the sister traced.

    python -X utf8 tools/debug/codematch.py SISTER_EXE 0x8004D130 [--len 0x100] [--base 0x8000F800]
Both EXEs use RAM = file offset + 0x8000F800 (PS-X EXE header 0x800, t_addr 0x80010000).
"""
import argparse
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def words(b):
    return struct.unpack(f'<{len(b) // 4}I', b[:len(b) // 4 * 4])


def mask(w):
    op = w >> 26
    if op in (2, 3):                    # j / jal: target
        return w & 0xFC000000
    if op in (1, 4, 5, 6, 7) or op >= 8:  # branches, immediates, loads/stores: drop the 16-bit field
        return w & 0xFFFF0000
    return w


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('sister')
    ap.add_argument('addr', type=lambda s: int(s, 0))
    ap.add_argument('--len', type=lambda s: int(s, 0), default=0x100)
    ap.add_argument('--base', type=lambda s: int(s, 0), default=0x8000F800)
    ap.add_argument('--exe', default=str(ROOT / 'work/disc/tree/SLPS_020.15'))
    a = ap.parse_args()
    sis, me = Path(a.sister).read_bytes(), Path(a.exe).read_bytes()
    o = a.addr - a.base
    pat = [mask(w) for w in words(sis[o:o + a.len])]
    mine = words(me)
    mm = [mask(w) for w in mine]
    hits = [k for k in range(len(mm) - len(pat)) if mm[k:k + len(pat)] == pat]
    print(f'{len(hits)} hit(s):', ' '.join(f'{k * 4 + a.base:08X}' for k in hits))
    sw = words(sis[o:o + a.len])
    for k in hits[:1]:
        for i, (x, y) in enumerate(zip(sw, mine[k:k + len(pat)])):
            if x != y:
                print(f'  +{i * 4:03X} sister {x:08X} here {y:08X}')
    assert mask(0x0C000000 | 5) == 0x0C000000 and mask(0x24040118) == 0x24040000   # jal / addiu masked


if __name__ == '__main__':
    main()
