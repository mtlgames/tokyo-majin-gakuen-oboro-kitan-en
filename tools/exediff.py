"""romdiff the built EXE against the original: bytes may change only in the string pools, the pair-pool glyphs of
the font, the build's EXE_PATCH words and the lui/addiu words of relocated code-referenced strings (exe.MOVE_CODE).

    python -X utf8 tools/exediff.py        # after build.py; exit = romdiff's (0 clean)
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools'))
import exe  # noqa: E402
import font  # noqa: E402
import glyphs  # noqa: E402
from build import EXE_PATCH  # noqa: E402


def ranges(orig):
    out = [(lo, (hi or len(orig)) - 1) for lo, hi in exe.POOLS]
    offs = [font.offset(int.from_bytes(c.encode('cp932'), 'big')) for c in glyphs.POOL]
    out += [(o, o + font.SIZE - 1) for o in offs]
    out += [(a - font.EXE_BASE, a - font.EXE_BASE + 3) for a, _, _ in EXE_PATCH]
    strings = {exe.offset(m['id']) + exe.BASE for m in exe.parse(orig)}
    out += [(o, o + 3) for a, os_ in exe.pointers(orig).items() if a in strings for o in os_]   # repointed
    for a, ps in exe.code_pairs(orig).items():
        if a in exe.MOVE_CODE:
            out += [(o, o + 3) for p in ps for o in p]
    merged = []         # adjacent glyph slots merge, or the command line gets too long
    for lo, hi in sorted(out):
        if merged and lo <= merged[-1][1] + 1:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    return merged


if __name__ == '__main__':
    orig = exe.load()
    args = [f'{lo:X}-{hi:X}' for lo, hi in ranges(orig)]
    new = ROOT / 'build/files' / exe.PATH
    f = ROOT / 'work/exediff_ranges.txt'
    f.write_text('\n'.join(args) + '\n')
    r = subprocess.run([sys.executable, '-X', 'utf8', str(ROOT / 'tools/romdiff.py'),
                        str(ROOT / 'work/disc/tree' / exe.PATH), str(new), *args])
    sys.exit(r.returncode)
