"""Constant arguments at every jal to a function: the last `addiu/ori rX, $zero, imm` or `move rX, $zero` to a0-a3
in the N instructions before each call (and the delay slot).

    python -X utf8 tools/debug/callargs.py 0x800170F8 [--back 12]
Prints: call address, a0..a3 (constant or '?'). SYSTEM.ARC reads: file 0 (table 0x800F924C), a2 = entry.
"""
import argparse
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 0x8000F800


def const_arg(w, i, back, reg):
    for k in [i + 1] + list(range(i - 1, max(i - back, 0), -1)):
        x = w[k]
        op, rs, rt, rd = x >> 26, (x >> 21) & 31, (x >> 16) & 31, (x >> 11) & 31
        if op in (9, 13) and rt == reg:
            return f'{x & 0xFFFF:#x}' if rs == 0 else '?'
        if op == 0 and rd == reg and (x & 0x3F) in (0x21, 0x25):
            return '0' if rs == 0 and rt == 0 else '?'
        if op in (8, 9, 10, 11, 12, 13, 14, 15, 0x20, 0x21, 0x23, 0x24, 0x25) and rt == reg:
            return '?'
        if op == 0 and rd == reg:
            return '?'
    return '?'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('func')
    ap.add_argument('--back', type=int, default=12)
    a = ap.parse_args()
    f = int(a.func, 16)
    d = (ROOT / 'work/disc/tree/SLPS_020.15').read_bytes()
    w = struct.unpack_from(f'<{len(d) // 4}I', d)
    for i, x in enumerate(w):
        if x >> 26 == 3 and ((x & 0x3FFFFFF) << 2 | 0x80000000) == f:
            print(f'{BASE + i * 4:08X}', *(const_arg(w, i, a.back, r) for r in (4, 5, 6, 7)))


if __name__ == '__main__':
    main()
