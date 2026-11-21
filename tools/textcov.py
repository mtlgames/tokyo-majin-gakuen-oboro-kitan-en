r"""Text coverage on the ORIGINAL disc (work/disc/tree): every Japanese run tools/jpinv.py finds (kana-bearing SJIS,
4+ chars) lies inside an extracted message or a waived region. Waived: image data (an entry or sub-archive entry that
starts with a TIM / CLUT / CELL / ATM1 header, whose pixels fall in the SJIS ranges), DUMMY (disc padding), the
EXE's memory-card titles (exe.DATA). Line-level coverage of the scenario text entries is scenario.py roundtrip's
UNCOVERED check; here the whole entry counts as extracted.

    python -X utf8 tools/textcov.py       # prints each uncovered run; exit 1 if any
"""
import struct
import sys
from pathlib import Path

import arc
import exe as exe_mod
import item
import jpinv
import scenario
import system

ROOT = Path(__file__).resolve().parents[1]
IMAGE = (b'\x10\0\0\0', b'\x11\0\0\0', b'CELL', b'0MTA', b'1MTA')
SUBARC = b'\0\x08\0\0'
ALL = 'all'


def _image(e):
    """Image data: a TIM / CLUT / CELL / sprite set, or a container (sub-archive, or a u32 offset table whose first
    word is its own size, as SYSTEM.ARC 478 uses) holding only those."""
    if e[:4] in IMAGE:
        return True
    try:
        if e[:4] == SUBARC:
            return all(_image(s) for s in arc.parse(e)[0])
        head = struct.unpack_from('<I', e)[0]
        offs = struct.unpack_from(f'<{head // 4}I', e) + (len(e),) if 4 <= head <= 0x400 and head % 4 == 0 else ()
        return bool(offs) and list(offs) == sorted(offs) and offs[-1] <= len(e) and \
            all(_image(e[a:b]) for a, b in zip(offs, offs[1:]) if e[a:b].strip(b'\0'))
    except (AssertionError, struct.error):
        return False


def extracted(tree):
    """{(disc path, entry index or None): ALL or [(start, end)]}: what the extractors cover."""
    out = {}
    for sid, path, ents, ti in scenario.scripts((tree,)):
        out[(path, ti)] = ALL
        out[(path, ti - 1)] = [(o, o + len(t.encode('cp932'))) for _, o, t in scenario.choices(ents[ti - 1], sid)]
    for i in range(len(arc.parse((tree / 'DATA2/EVENT.ARC').read_bytes())[0])):
        out[('DATA2/EVENT.ARC', i)] = ALL           # event.parse takes every text record (unknown ids raise)
    for _, ei, si, _ in item.slots(item.load(tree)[0]):
        out[('DATA2/ITEM.ARC', ei if si is None else (ei, si))] = ALL
    for ei in list(system.COMBO) + [system.SHOUT, system.TECHDESC, system.TRIAL, system.CREDITS]:
        out[(system.PATH, ei)] = ALL
    ex = exe_mod.load(tree)
    out[(exe_mod.PATH, None)] = [(exe_mod.offset(m['id']), exe_mod.offset(m['id']) + len(exe_mod.raw(m['text'])))
                                 for m in exe_mod.parse(ex)] + \
        [(a - exe_mod.BASE, b - exe_mod.BASE) for a, b in exe_mod.DATA]
    return out


def uncovered(tree=ROOT / 'work/disc/tree', cov=None):
    """[(disc path, entry, offset, text)] of the runs nobody extracted or waived (cov: extracted(tree))."""
    cov = extracted(tree) if cov is None else cov
    bad = []

    def check(path, key, data):
        c = cov.get((path, key))
        if c == ALL:
            return
        if c is None and key is not None and data[:4] == SUBARC and not _image(data):
            for si, s in enumerate(arc.parse(data)[0]):
                check(path, (key, si), s)
            return
        if c is None and (_image(data) or path == 'DUMMY'):
            return
        for o, s in jpinv.runs(data, 4):
            if not any(a <= o < b for a, b in c or ()):
                bad.append((path, key, o, s))

    for p in sorted(tree.rglob('*')):
        if not p.is_file() or p.suffix.upper() in ('.XA', '.STR') or 'SOUND' in p.parts:
            continue
        path, data = p.relative_to(tree).as_posix(), p.read_bytes()
        try:
            ents = arc.parse(data)[0] if p.suffix.upper() == '.ARC' else None
        except Exception:
            ents = None
        if ents is None:
            check(path, None, data)
        else:
            for i, e in enumerate(ents):
                check(path, i, e)
    return bad


if __name__ == '__main__':
    bad = uncovered()
    for path, key, o, s in bad:
        print(f'UNCOVERED {path}:{key} {o:#x} {s[:40]}')
    print('coverage', 'ok' if not bad else f'{len(bad)} uncovered runs')
    sys.exit(1 if bad else 0)
