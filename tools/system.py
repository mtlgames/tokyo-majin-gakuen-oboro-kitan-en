r"""Text blocks in DATA2/SYSTEM.ARC (docs/re/text.md). Plain SJIS, no compression. One script/ja/<KIND>.json each:

  COMBO     entries 82-118: combo (方陣技) incantations, sister tools/combo.py format: one CRLF line per spoken box,
            'r' = row break inside a box, 'e' ends the last line.          id COMBO-eee-ll, rows joined by '\n'
  SHOUT     entry 471: battle shouts, 1399 records of 42 bytes padded with ASCII spaces, CRLF after each; the
            record stride is fixed (re-pad on insert), blank records are not messages.      id SHOUT-llll
  TECHDESC  entry 477: technique descriptions, NUL-separated (314 slots, 24 empty), rows split by CR.  TECHDESC-sss
  TRIAL     entry 481: 修行 challenge screens behind a u32 LE offset table (first = table size, last = end);
            each ends in CRLF + 0x1A (one in 0x1A only).                    id TRIAL-cc, CRLF rows joined by '\n'
  CREDITS   entry 496: staff roll, same offset table, 7 chunks.            id CREDITS-cc, CRLF rows joined by '\n'

    python -X utf8 tools/system.py extract      # -> script/ja/{COMBO,SHOUT,TECHDESC,TRIAL,CREDITS}.json
    python -X utf8 tools/system.py roundtrip    # re-encoding all the Japanese gives the original SYSTEM.ARC
"""
import json
import struct
import sys
from pathlib import Path

import arc

ROOT = Path(__file__).resolve().parents[1]
PATH = 'DATA2/SYSTEM.ARC'
COMBO = range(82, 119)
SHOUT, TECHDESC, TRIAL, CREDITS = 471, 477, 481, 496
SHOUT_W = 42
EOF = '\x1a'


def load(tree=ROOT / 'work/disc/tree'):
    return arc.parse((tree / PATH).read_bytes())


def _d(b):
    s = b.decode('cp932')
    assert '\n' not in s.replace('\r\n', ''), s   # CRLF-only rows, so '\n' maps back exactly
    return s.replace('\r\n', '\n')


def _e(s):
    return s.replace('\n', '\r\n').encode('cp932')


def _combo_lines(entry):
    body = entry.rstrip(b'\0')
    assert body.endswith(b'e\r\n'), body[-8:]
    return body[:-3].split(b'\r\n')


def _chunks(entry):
    head = struct.unpack_from('<I', entry)[0]
    offs = struct.unpack_from(f'<{head // 4}I', entry)
    return [entry[a:b] for a, b in zip(offs, offs[1:])]


def _join_chunks(chunks):
    offs = [4 * (len(chunks) + 1)]
    for c in chunks:
        offs.append(offs[-1] + len(c))
    return struct.pack(f'<{len(offs)}I', *offs) + b''.join(chunks)


def parse(ents):
    """{kind: [message]}"""
    out = {'COMBO': [{'id': f'COMBO-{ei:03d}-{li:02d}', 'text': ln.decode('cp932').replace('r', '\n')}
                     for ei in COMBO for li, ln in enumerate(_combo_lines(ents[ei]))]}
    recs = ents[SHOUT].rstrip(b'\0').split(b'\r\n')[:-1]
    assert all(len(r) == SHOUT_W for r in recs)
    out['SHOUT'] = [{'id': f'SHOUT-{k:04d}', 'text': r.decode('cp932').rstrip(' ')}
                    for k, r in enumerate(recs) if r.strip()]
    out['TECHDESC'] = [{'id': f'TECHDESC-{k:03d}', 'text': s.decode('cp932').replace('\r', '\n')}
                       for k, s in enumerate(ents[TECHDESC].rstrip(b'\0').split(b'\0')) if s]
    for kind, ei in (('TRIAL', TRIAL), ('CREDITS', CREDITS)):
        out[kind] = []
        for k, c in enumerate(_chunks(ents[ei])):
            s = _d(c)
            end = EOF if s.endswith(EOF) else ''
            out[kind].append({'id': f'{kind}-{k:02d}', 'text': s[:len(s) - len(end)], 'end': end})
    return out


def rebuild(ents, new):
    """new: {message id: bytes} (COMBO rows 'r'-joined, SHOUT unpadded, TECHDESC rows CR-joined, TRIAL/CREDITS rows
    CRLF-joined without the end byte) -> the SYSTEM.ARC bytes. Raises ValueError for a shout over its record."""
    ents = list(ents)
    orig = list(ents)
    for ei in COMBO:
        ents[ei] = b'\r\n'.join(new.get(f'COMBO-{ei:03d}-{li:02d}', ln)
                                for li, ln in enumerate(_combo_lines(ents[ei]))) + b'e\r\n'
    recs = ents[SHOUT].rstrip(b'\0').split(b'\r\n')[:-1]
    for k, r in enumerate(recs):
        b = new.get(f'SHOUT-{k:04d}')
        if b is not None:
            if len(b) > SHOUT_W:
                raise ValueError(f'SHOUT-{k:04d}: {len(b)} bytes, the record holds {SHOUT_W}')
            recs[k] = b.ljust(SHOUT_W, b' ')
    ents[SHOUT] = b''.join(r + b'\r\n' for r in recs)
    ents[TECHDESC] = b'\0'.join(new.get(f'TECHDESC-{k:03d}', s)
                                for k, s in enumerate(ents[TECHDESC].rstrip(b'\0').split(b'\0')))
    for kind, ei in (('TRIAL', TRIAL), ('CREDITS', CREDITS)):
        cs = _chunks(ents[ei])
        for k, c in enumerate(cs):
            b = new.get(f'{kind}-{k:02d}')
            if b is not None:
                cs[k] = b + (EOF.encode() if c.endswith(EOF.encode()) else b'')
        ents[ei] = _join_chunks(cs)
    # an entry keeps its original size (sectors) while it fits
    ents = [e.ljust(len(o), b'\0') for e, o in zip(ents, orig)]
    return arc.build(ents, arc.SECTOR)


# {kind: (cells per row, max rows or None = the Japanese row count, row joiner)}; budgets in docs/re/windows.md
FIT = {'COMBO': (21, 3, b'r'), 'SHOUT': (21, 1, b''), 'TECHDESC': (16, 2, b'\r'), 'TRIAL': (20, None, b'\r\n'),
       'CREDITS': (20, None, b'\r\n')}
TRIAL_PANEL = (9, 16)   # TRIAL rows 0-8 sit in the right-hand panel: 16 cells (measured, spiral list screen)


def encode_en(m, en):
    """English for one message -> the bytes rebuild() takes. TRIAL / CREDITS keep their row layout: each '\n' row is
    one screen row (blank rows too), so English gives the rows itself and only over-wide rows wrap."""
    import glyphs
    kind = m['id'].split('-')[0]
    cells, max_rows, join = FIT[kind]
    try:
        if max_rows is None:
            rows = [r for row in en.split('\n') for r in (glyphs.wrap(row, cells) if row.strip() else [row])]
            max_rows = m['text'].count('\n') + 1
        else:
            rows = glyphs.wrap(en, cells)
    except ValueError as e:
        raise ValueError(f'{m["id"]}: {e}') from None
    if len(rows) > max_rows:
        raise ValueError(f'{m["id"]}: needs {len(rows)} rows, holds {max_rows}')
    if kind == 'TRIAL':
        for k, r in enumerate(rows[:TRIAL_PANEL[0]]):
            if glyphs.cells(r) > TRIAL_PANEL[1]:
                raise ValueError(f'{m["id"]}: row {k} is {glyphs.cells(r)} cells, the panel holds {TRIAL_PANEL[1]}')
        # panel rows indented in the English (title, goal) are centred in the panel, as the Japanese ones are
        centred = {glyphs.normalize(r).strip() for r in en.split('\n')[:TRIAL_PANEL[0]] if r[:1] == ' ' and r.strip()}
        rows = [glyphs.centre(r, TRIAL_PANEL[1], snap=True) if k < TRIAL_PANEL[0] and r in centred else r
                for k, r in enumerate(rows)]
    return join.join(r if isinstance(r, bytes) else
                     glyphs.encode(r) if r.strip() else r.encode('ascii') for r in rows)


def roundtrip(tree=ROOT / 'work/disc/tree'):
    ents, hs = load(tree)
    assert hs == arc.SECTOR
    new = {}
    for kind, msgs in parse(ents).items():
        for m in msgs:
            t = m['text']
            new[m['id']] = (t.replace('\n', 'r').encode('cp932') if kind == 'COMBO' else
                            t.replace('\n', '\r').encode('cp932') if kind == 'TECHDESC' else _e(t))
    return rebuild(ents, new) == (tree / PATH).read_bytes()


if __name__ == '__main__':
    if sys.argv[1] == 'extract':
        for kind, msgs in parse(load()[0]).items():
            (ROOT / f'script/ja/{kind}.json').write_text(json.dumps(msgs, ensure_ascii=False, indent=1), 'utf-8',
                                                         newline='\n')
            print(f'wrote script/ja/{kind}.json', len(msgs))
    elif sys.argv[1] == 'roundtrip':
        ok = roundtrip()
        print('roundtrip', 'ok' if ok else 'FAIL')
        sys.exit(0 if ok else 1)
