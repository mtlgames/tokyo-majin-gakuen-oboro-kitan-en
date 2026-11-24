"""Where the EXE code builds an address (lui + addiu/ori, or $gp + offset), with a disassembly around each use.

    python -X utf8 tools/debug/xref.py 0x80012454 [0x80012468 ..] [--before 8] [--after 24]
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import exe  # noqa: E402
from skill import SKILL  # noqa: E402

sys.path.insert(0, f'{SKILL}/scripts')
from disasm import dis  # noqa: E402  (capstone MIPS, skill scripts/disasm.py)


def uses(data, target):
    """[word index of the addiu/ori/load that completes target]."""
    words = struct.unpack_from(f'<{len(data) // 4}I', data)
    out = []
    for i, w in enumerate(words):
        if w >> 26 in (0x09, 0x23, 0x21, 0x20, 0x24, 0x25, 0x22, 0x26) and (w >> 21) & 31 == 28:
            if exe.GP + (w & 0xFFFF) - (0x10000 if w & 0x8000 else 0) == target:
                out.append(i)
        if w >> 26 != 0x0F:
            continue
        rt = (w >> 16) & 31
        for k in exe._paths(words, i):
            for j, x in enumerate(words[k:k + 11]):
                op = x >> 26
                if op in (0x09, 0x0D, 0x20, 0x21, 0x23, 0x24, 0x25, 0x22, 0x26) and (x >> 21) & 31 == rt:
                    lo = x & 0xFFFF
                    a = ((w & 0xFFFF) << 16) + (lo - 0x10000 if op != 0x0D and lo & 0x8000 else lo)
                    if a & 0xFFFFFFFF == target:
                        out.append(k + j)
                    break
                if op == 0x0F and (x >> 16) & 31 == rt:
                    break
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('addr', nargs='+')
    ap.add_argument('--before', type=int, default=8)
    ap.add_argument('--after', type=int, default=24)
    a = ap.parse_args()
    data = exe.load()
    for t in a.addr:
        t = int(t, 16)
        for i in uses(data, t):
            print(f'== {t:08X} used at {i * 4 + exe.BASE:08X}')
            print('\n'.join(dis(data, exe.BASE, 'mips', (i - a.before) * 4 + exe.BASE, a.before + a.after)))
