r"""Leftover Japanese in the BUILT disc: Japanese runs (tools/jpinv.py: kana-bearing SJIS, 4+ chars) that sit inside
extracted text (tools/textcov.extracted) and are byte-identical to the original at the same offset, i.e. text the
build never replaced. The release gate's jp_left step; $SKILL's jp_left.py on the raw .bin only finds media noise.
Japanese kept on purpose is listed in docs/jp_known.tsv ("path<TAB>entry<TAB>offset<TAB>why", entry/offset `*` = any).

    python -X utf8 tools/jp_build.py [--tree build/files]    # exit 1 if any run is left
"""
import argparse
import sys
from pathlib import Path

import arc
import exe
import jpinv
import textcov

ROOT = Path(__file__).resolve().parents[1]
ORIG = ROOT / 'work/disc/tree'
KNOWN = ROOT / 'docs/jp_known.tsv'


def entry(tree, path, key):
    p = tree / path if (tree / path).exists() else ORIG / path
    data = p.read_bytes()
    if key is None:
        return data
    k = key if isinstance(key, tuple) else (key,)
    data = arc.parse(data)[0][k[0]]
    return arc.parse(data)[0][k[1]] if len(k) > 1 else data


def known():
    rows = [ln.split('\t') for ln in KNOWN.read_text('utf-8').splitlines() if ln.strip() and not ln.startswith('#')] \
        if KNOWN.exists() else []
    return lambda path, key, o: any(r[0] == path and r[1] in ('*', str(key)) and r[2] in ('*', hex(o)) for r in rows)


def kept(path, o):
    """EXE ranges kept Japanese by design: exe.KEEP_JP (name-entry kana grids, full-width digit/letter pickers) and
    exe.DATA (memory-card save titles, read by the BIOS as SJIS)."""
    return path == exe.PATH and any(a <= o + exe.BASE < b for a, b in exe.KEEP_JP + exe.DATA)


def left(tree):
    keep, out = known(), []
    for (path, key), c in textcov.extracted(ORIG).items():
        try:
            new, old = entry(tree, path, key), entry(ORIG, path, key)
        except (IndexError, AssertionError):
            continue
        for o, s in jpinv.runs(new, 4):
            if not any('ぁ' <= ch <= 'ヶ' or '一' <= ch <= '龥' for ch in s) or kept(path, o):
                continue    # full-width spaces / symbols only, or kept by design
            inside = c == textcov.ALL or any(a <= o < b for a, b in c)
            if inside and old[o:o + len(s.encode('cp932'))] == s.encode('cp932') and not keep(path, key, o):
                out.append((path, key, o, s))
    return out


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--tree', type=Path, default=ROOT / 'build/files')
    bad = left(ap.parse_args().tree)
    for path, key, o, s in bad:
        print(f'JP {path}\t{key}\t{o:#x}\t{s[:40]}')
    print('jp_build', 'ok' if not bad else f'{len(bad)} Japanese runs left')
    sys.exit(1 if bad else 0)
