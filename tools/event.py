"""Battle and character data strings (DATA2/EVENT.ARC, MSCD bytecode; docs/re/text.md). From the sister repo's
tools/event.py; the record ids differ on this disc.

Entry 0 = character table (33-37: surname, given name, their half-width-kana readings, nickname) and the technique
table (75 name, 76 reading); entries 1-189 = one battle each (3 goal, 4 place, 33-37 unit names, 75/76 techniques
again). The same string recurs in many battles, so the text is keyed by (field, Japanese): one message per
distinct pair, applied to every occurrence.

    python -X utf8 tools/event.py extract      # -> script/ja/EVENT.json
    python -X utf8 tools/event.py roundtrip    # rebuilding every block from the Japanese gives the original
"""
import json
import sys
from pathlib import Path

import arc
import mscd

ROOT = Path(__file__).resolve().parents[1]
PATH = 'DATA2/EVENT.ARC'
FIELD = {3: 'goal', 4: 'place', 33: 'surname', 34: 'given', 35: 'surname-kana', 36: 'given-kana', 37: 'nickname',
         75: 'tech', 76: 'tech-kana'}


def load(tree=ROOT / 'work/disc/tree'):
    return arc.parse((tree / PATH).read_bytes())


def parse(ents):
    """[{id, field, text, count}] in order of first use; empty strings left out."""
    seen = {}
    for e in ents:
        for op, rid, pay in mscd.parse(e):
            if op == 8 and pay:
                key = (FIELD[rid], pay.decode('cp932'))
                seen[key] = seen.get(key, 0) + 1
    return [{'id': f'EVENT-{k:04d}', 'field': f, 'text': t, 'count': n} for k, ((f, t), n) in enumerate(seen.items())]


def rebuild(ents, new, force=False):
    """new: {message id: bytes, or (surname, given) for a split name} -> the EVENT.ARC bytes. force: re-encode
    unchanged blocks too (roundtrip)."""
    new = {(m['field'], m['text']): new[m['id']] for m in parse(ents) if m['id'] in new}
    out = []
    for e in ents:
        recs = mscd.parse(e)
        nr = [(op, rid, new.get((FIELD.get(rid), pay.decode('cp932')), pay) if op == 8 and pay else pay)
              for op, rid, pay in recs]
        for i, (op, rid, pay) in enumerate(nr):
            if isinstance(pay, tuple):
                if nr[i + 1] != (8, 34, b''):
                    raise ValueError(f'split name {pay!r}: the unit has a given name')
                nr[i], nr[i + 1] = (op, rid, pay[0]), (8, 34, pay[1])
        out.append(mscd.build(nr, e) if force or nr != recs else e)
    return arc.build(out, arc.SECTOR)


# bytes without NUL, strcpy sizes re-traced on this EXE (docs/re/text.md §EVENT field sizes): unit record 0x8004CBB0
# +1 surname / +8 given (7 B each), nickname 6 slots; technique 0x8004CE48 23-byte fields; place 0x8004BFE4 into the
# 24-byte buffer 0x8010B4C0 (an array starts at 0x8010B4D8; the sister's was 40 B). Battle goals are kept as a
# pointer (no buffer): 16 B = the widest Japanese goal (8 cells, docs/re/windows.md), wider English a condensed strip
LIMIT = {'surname': 6, 'given': 6, 'nickname': 12, 'tech': 22, 'place': 23, 'goal': 16}


# the hero's default name (緋勇 龍麻): the name-entry screen draws each cell in a box of its own, so a strip cut
# mid-letter showed "Ta'" and ":sv"; these split at letters instead (Ta|tsu|ma)
HERO = {'EVENT-0520', 'EVENT-0521'}


def _name(en, hero=False):
    """A name as letter pairs, or as a condensed strip when pairs need more than the 6-byte field (sister); a hero
    name too long for pairs gets a cell per syllable-sized chunk (the extra letters in the middle cells, condensed)."""
    import glyphs
    b = glyphs.encode(en)
    k = LIMIT['surname'] // 2
    if len(b) <= LIMIT['surname']:
        return b
    if hero:
        extra = sorted(range(k), key=lambda j: abs(2 * j - (k - 1)))[:len(en) % k]        # centre-out
        sizes = [len(en) // k + (j in extra) for j in range(k)]
        chunks = [en[sum(sizes[:j]):sum(sizes[:j + 1])] for j in range(k)]
        try:
            return b''.join(glyphs.encode(c) if len(c) <= 2 else glyphs.strip(c, 1).encode('cp932') for c in chunks)
        except ValueError:
            pass                    # a chunk too wide for its cell: one strip after all
    return glyphs.strip(en, k).encode('cp932')


def encode_en(m, en):
    """bytes; a too-wide surname -> (surname, given) split at '|' or the last space/hyphen that fits, for units
    whose given record is empty. The name caption draws given + space + surname (D1, build.NAME_STUB), so the
    first part goes in the given record."""
    import glyphs
    if m['field'] not in ('surname', 'given'):
        b = glyphs.encode(en)
        if m['field'] == 'nickname':
            # name entry keeps stale slots after the NUL and packs them in (sister "Hi-chan 園"): pad every slot
            b += '　'.encode('cp932') * ((LIMIT['nickname'] - len(b)) // 2)
        if m['field'] in ('place', 'goal') and len(b) > LIMIT[m['field']]:
            # shortcut: condensed strip over the buffer's 11 codes; phase 8 checks the battle-start panel
            b = glyphs.strip(en, LIMIT[m['field']] // 2).encode('cp932')
        if len(b) > LIMIT.get(m['field'], len(b)):
            raise ValueError(f'{m["id"]}: {len(b)} bytes, the {m["field"]} field holds {LIMIT[m["field"]]}')
        return b
    if '|' in en:
        a, b = en.split('|')
        return _name(b), _name(a)
    try:
        return _name(en, m['id'] in HERO)
    except ValueError:
        if m['field'] == 'surname':
            for k in reversed([k for k, c in enumerate(en) if c in ' -']):
                try:
                    return _name(en[k + 1:]), _name(en[:k])
                except ValueError:
                    continue
        raise ValueError(f'{m["id"]}: {en!r} fits no {LIMIT[m["field"]]}-byte name field') from None


def roundtrip(tree=ROOT / 'work/disc/tree'):
    ents, hs = load(tree)
    assert hs == arc.SECTOR
    new = {m['id']: m['text'].encode('cp932') for m in parse(ents)}
    return rebuild(ents, new, force=True) == (tree / PATH).read_bytes()


if __name__ == '__main__':
    if sys.argv[1] == 'extract':
        msgs = parse(load()[0])
        (ROOT / 'script/ja/EVENT.json').write_text(json.dumps(msgs, ensure_ascii=False, indent=1), 'utf-8',
                                                   newline='\n')
        print('wrote script/ja/EVENT.json', len(msgs), 'strings')
    elif sys.argv[1] == 'roundtrip':
        ok = roundtrip()
        print('roundtrip', 'ok' if ok else 'FAIL')
        sys.exit(0 if ok else 1)
