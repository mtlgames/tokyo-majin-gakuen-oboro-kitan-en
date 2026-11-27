"""Call chain up from an EXE address: containing function start (addiu sp,sp,-N), then every jal to it, recursively.

    python -X utf8 tools/debug/callers.py 0x8008F32C [--depth 4]
Also lists function-pointer words equal to a function start (tables: mode init/update, callbacks).
"""
import argparse
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASE = 0x8000F800


def func_start(words, addr):
    i = (addr - BASE) // 4
    while i > 0:
        w = words[i]
        if w >> 16 == 0x27BD and w & 0x8000:     # addiu sp, sp, -N
            return BASE + 4 * i
        i -= 1
    return None


def callers(words, target):
    jal = 0x0C000000 | ((target & 0x0FFFFFFF) >> 2)
    calls = [BASE + 4 * i for i, w in enumerate(words) if w == jal]
    ptrs = [BASE + 4 * i for i, w in enumerate(words) if w == target]
    return calls, ptrs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('addr', type=lambda s: int(s, 0))
    ap.add_argument('--depth', type=int, default=4)
    ap.add_argument('--exe', default=str(ROOT / 'work/disc/tree/SLPS_020.15'))
    a = ap.parse_args()
    data = Path(a.exe).read_bytes()             # RAM = file offset + BASE (header included)
    words = struct.unpack_from(f'<{len(data) // 4}I', data)
    seen = set()

    def walk(addr, d):
        f = func_start(words, addr)
        if f is None or f in seen:
            print('  ' * d + f'{addr:08X} in {f and hex(f)} (seen)')
            return
        seen.add(f)
        calls, ptrs = callers(words, f)
        print('  ' * d + f'{addr:08X} in func {f:08X}: jal from {[hex(c) for c in calls]} ptr at {[hex(p) for p in ptrs]}')
        if d < a.depth:
            for c in calls:
                walk(c, d + 1)
    walk(a.addr, 0)


if __name__ == '__main__':
    main()
