"""Scenario text coverage from tools/debug/scriptpos.lua logs (docs/re/debug.md §Text read log).

    python -X utf8 tools/debug/scriptcover.py LOGDIR [--strings work/qa/cover/strings_scn.tsv] [--tree build/files]

Writes STRINGS (one "id<TAB>key" per scenario message, key = part << 20 | first line) and, for every LOGDIR/**/log.txt
holding POS lines, a sibling `cover/log.txt` with one "TEXT key" per message whose lines the interpreter stood on.
Then: python -X utf8 $SKILL/scripts/textcover.py LOGDIR STRINGS --waive docs/text_unshown.tsv
Positions are byte offsets into the script text the run loaded, so pass the tree of the build that ran (--tree).
"""
import argparse
import bisect
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import scenario  # noqa: E402

BASE = 0x8000F800
POS = re.compile(r'^POS \d+ ([0-9A-F]{2}) ([0-9A-F]+)', re.M)


def part_names():
    """part byte -> 'S27_1' from the loader's table 0x800FD778 (part - 0x48)."""
    exe = (ROOT / 'work/disc/tree/SLPS_020.15').read_bytes()
    out = {}
    for i in range(37):
        p = struct.unpack_from('<I', exe, 0x800FD778 - BASE + 4 * i)[0]
        name = exe[p - BASE:exe.index(b'\0', p - BASE)].decode('ascii', 'replace')
        if re.fullmatch(r'\d\d_\d+', name):
            out[0x48 + i] = 'S' + name
    return out


def tables(trees):
    """sid -> (line start offsets, [(first, last, id)])"""
    out = {}
    for sid, _, ents, ti in scenario.scripts(trees):
        text = scenario.text_of(ents[ti])
        starts = [0] + [m.end() for m in re.finditer(rb'\r\n', text)]
        out[sid] = (starts, [(m.first, m.last, m.id) for m in scenario.parse(text, sid)])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('logdir')
    ap.add_argument('--strings', default=str(ROOT / 'work/qa/cover/strings_scn.tsv'))
    ap.add_argument('--tree', default=str(ROOT / 'build/files'))
    a = ap.parse_args()
    names = part_names()
    part_of = {v: k for k, v in names.items()}
    tab = tables((Path(a.tree), ROOT / 'work/disc/tree'))
    key = {}
    for sid, (_, msgs) in tab.items():
        for first, _, mid in msgs:
            key[mid] = (part_of[sid] << 20) | first
    Path(a.strings).parent.mkdir(parents=True, exist_ok=True)
    Path(a.strings).write_text(''.join(f'{i}\t{k:X}\n' for i, k in key.items()), encoding='utf-8')
    total = set()
    for log in Path(a.logdir).rglob('log.txt'):
        if log.parent.name == 'cover':
            continue
        hits = set()
        for part, pos in POS.findall(log.read_text(encoding='utf-8', errors='replace')):
            sid = names.get(int(part, 16))
            if sid not in tab:
                continue
            starts, msgs = tab[sid]
            line = bisect.bisect_right(starts, int(pos, 16)) - 1
            i = bisect.bisect_right(msgs, (line, 1 << 30)) - 1      # msgs are sorted by first line
            if i >= 0 and msgs[i][0] <= line <= msgs[i][1]:
                hits.add(key[msgs[i][2]])
        if hits:
            (log.parent / 'cover').mkdir(exist_ok=True)
            (log.parent / 'cover/log.txt').write_text(''.join(f'TEXT {k:X}\n' for k in sorted(hits)), encoding='utf-8')
            total |= hits
    print(f'{len(key)} messages, {len(total)} reached in {a.logdir}')


if __name__ == '__main__':
    main()
