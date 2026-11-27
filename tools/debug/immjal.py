"""EXE spots that load a small immediate into a register and the jal that follows (for "who loads ARC entry N").

    python -X utf8 tools/debug/immjal.py 0x1f0 [0x1e1 ..] [--within 6]
Prints: address, register, the next jal target within N instructions (or '-').
"""
import argparse
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 0x8000F800


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('imm', nargs='+')
    ap.add_argument('--within', type=int, default=6)
    a = ap.parse_args()
    want = {int(x, 16) for x in a.imm}
    d = (ROOT / 'work/disc/tree/SLPS_020.15').read_bytes()
    w = struct.unpack_from(f'<{len(d) // 4}I', d)
    for i, x in enumerate(w):
        if x >> 26 in (9, 13) and (x >> 21) & 31 == 0 and x & 0xFFFF in want:
            j = next((k for k in range(i - 1, min(i + a.within, len(w))) if w[k] >> 26 == 3), None)
            tgt = f'{(w[j] & 0x3FFFFFF) << 2 | 0x80000000:08X}' if j is not None else '-'
            print(f'{BASE + i * 4:08X} imm {x & 0xFFFF:#x} r{(x >> 16) & 31} jal {tgt}')


if __name__ == '__main__':
    main()
