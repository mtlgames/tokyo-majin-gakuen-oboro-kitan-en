"""Pairs files for lines that never went through a reviewer here (filled by sister reuse, never in a batch).

    python -X utf8 tools/reusepairs.py [--size 120] [--only EXE,ITEM,...]

An id counts as reviewed when it appears in any work/tl/b*.pairs.txt (as a '>>' line or as context). The rest are
grouped by file kind, in script order, and written as work/tl/r<NNN>.pairs.txt (batches.pairs format, English from
script/en). Prints one line per file: name, kind, count, first..last id. Review them with docs/reviewer-brief.md.
"""
import argparse, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batches as b  # noqa: E402


def reviewed():
    seen = set()
    for f in b.TL.glob('b*.pairs.txt'):
        for l in f.read_text('utf-8').splitlines():
            m = re.match(r'^(?:>>|  ) (\S+) \|', l)
            if m:
                seen.add(m.group(1))
    return seen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--size', type=int, default=120)
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    seen = reviewed()
    groups = {}
    for m in b.all_msgs():
        if m['id'] in seen:
            continue
        kind = m['file'] if m['file'] in b.TABLES or m['file'] == 'CHOICE' else 'S'
        if a.only and kind not in a.only.split(','):
            continue
        groups.setdefault(kind, []).append(m['id'])
    n = 0
    for kind in sorted(groups):
        ids = groups[kind]
        for k in range(0, len(ids), a.size):
            n += 1
            name = f'r{n:03d}'
            chunk = ids[k:k + a.size]
            b.pairs(name, rows=[[i] for i in chunk], out={})
            print(f'{name}\t{kind}\t{len(chunk)}\t{chunk[0]}..{chunk[-1]}')
    print(f'{sum(map(len, groups.values()))} unreviewed ids: ' +
          ', '.join(f'{k} {len(v)}' for k, v in sorted(groups.items())), file=sys.stderr)


if __name__ == '__main__':
    main()
