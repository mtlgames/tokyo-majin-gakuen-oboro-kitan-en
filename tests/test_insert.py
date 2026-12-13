"""Phase 5 insertion: letter-pair encoder, per-table encoders, marker build (docs/re/text.md §Insertion)."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT))


def test_letters_fit_half_cell():
    import glyphs
    for c, g in glyphs.LATIN.items():
        assert len(g) == 11 and all(r[5] == '.' for r in g), f'{c!r} inks column 5: runs into its pair neighbour'


def test_rotated_label_meets_at_row_boundary():
    import glyphs
    inv = lambda c: {v: k for k, v in glyphs.PAIRS.items()}[c]
    for word in ('Range', 'Resist'):
        top, bottom = map(inv, glyphs.rotated(word))
        assert '#' in top[-1] or '#' in bottom[0], f'{word}: the two rows leave a gap wider than 1 px'
        assert all(len(r) == glyphs.CELL for r in top + bottom)
    with pytest.raises(ValueError):
        glyphs.rotated('Resistances')


def test_pool_avoids_every_japanese_kanji():
    import font
    import glyphs
    used = set()
    for f in (ROOT / 'script/ja').glob('*.json'):
        used |= {c for m in json.loads(f.read_text('utf-8')) for c in m['text'] + (m.get('speaker') or '')}
    assert not used & set(glyphs.POOL)
    assert len(glyphs.POOL) > 2700          # sister needed 2,608 pairs
    for c in glyphs.POOL[:5] + glyphs.POOL[-5:]:
        assert font.jis_index(int.from_bytes(c.encode('cp932'), 'big'))[0] == font.LEVEL2


def test_encode_pairs():
    import glyphs
    b = glyphs.encode('Hello, {pm}!')
    assert b[8:10] == b'pm' and len(b) == 8 + 2 + 2     # 'Hello, ' + pad -> 4 pairs, then 'pm', then '! '
    assert glyphs.cells('Hello, {pm}!') == 4 + 3 + 1
    with pytest.raises(ValueError):
        glyphs.encode('naïve')


def test_half_blank_pairs_and_centre():
    import glyphs
    # build.CHOICE_HALF finds an odd-length row by its last code's lead byte: only 'x ' pairs (and the speaker tags'
    # tag_end() cells, never in a choice) may use it
    for p, c in glyphs.PAIRS.items():
        assert (c.encode('cp932')[0] == glyphs.HALF_LEAD) == (glyphs.half_blank(p) or p in glyphs.TAG_ENDS), p
    assert glyphs.encode('Yes')[-2] == glyphs.HALF_LEAD and glyphs.encode('No')[-2] != glyphs.HALF_LEAD
    assert len(glyphs.centre('No', 3)) == 4                 # a blank cell, then 'No'
    yes = glyphs.centre('Yes', 2)                           # shifted 3 px on codes of its own
    assert len(yes) == 4 and yes != glyphs.encode('Yes')
    assert glyphs.centre('Yes', 2, snap=True) == glyphs.encode('Yes')


def test_scenario_wrap_and_overflow():
    import scenario as sc
    m = sc.Message('S27_1-0001', 'dialog', 0, 0, '京一', '', 'wc', '', [])
    lines = sc.encode_en(m, 'word ' * 20, {'京一': 'Kyouichi'})
    assert len(lines) == 2 * 2 and lines[0].startswith(b'[ ') and lines[-1].endswith(b'wc')
    with pytest.raises(ValueError):
        sc.encode_en(m, 'word ' * 200, {})


def test_speaker_tag_end():
    # an odd-length name ends in a HALF_LEAD tag_end() cell, after which build.TAG_END draws no 】 cell: row 2 hangs
    # one cell further left, the wrap width (so the rows' pairs) is unchanged
    import glyphs
    import scenario as sc
    odd = glyphs.tag('Fuyou')
    assert len(odd) == 6 and odd[-2] == glyphs.HALF_LEAD and odd[:4] == glyphs.encode('Fuyou')[:4]
    assert glyphs.tag('Kyouichi') == glyphs.encode('Kyouichi')
    assert glyphs.tag_cells('Fuyou') == 4 and glyphs.tag_cells('Kyouichi') == 6
    m = sc.Message('S27_1-0001', 'dialog', 0, 0, '芙蓉', '', 'wc', '', [])
    lines = sc.encode_en(m, 'word ' * 12, {'芙蓉': 'Fuyou'})
    fw = '　'.encode('cp932')
    assert lines[0].startswith(b'[ ' + odd + b' ]') and lines[1].startswith(fw * 4) and lines[1][8:10] != fw


def test_exe_pools_hold_no_code():
    import exe
    assert all(int(m['id'][4:], 16) - exe.BASE < exe.POOLS[0][1] or int(m['id'][4:], 16) - exe.BASE >= exe.POOLS[1][0]
               for m in json.loads((ROOT / 'script/ja/EXE.json').read_text('utf-8')))


def test_tables_encode():
    import event
    import item
    import system
    assert item.encode_en({'id': 'ITEM-000', 'eol': '\r'}, 'a b').count(b'\r') == 0
    assert len(event.encode_en({'id': 'EVENT-0000', 'field': 'surname'}, 'Houraiji')) == 6   # condensed strip
    assert [len(x) for x in event.encode_en({'id': 'EVENT-0000', 'field': 'surname'}, 'Nameless Ninja')] == [6, 6]
    with pytest.raises(ValueError):
        event.encode_en({'id': 'EVENT-0000', 'field': 'given'}, 'Extraordinarily')
    assert len(event.encode_en({'id': 'EVENT-0000', 'field': 'nickname'}, 'Hi')) == 12
    t = system.encode_en({'id': 'TRIAL-00', 'text': 'あ\n\nい'}, 'One\n\nTwo')
    assert t.count(b'\r\n') == 2
    jp = {'id': 'TRIAL-00', 'text': '\n' * 9 + 'あ'}
    with pytest.raises(ValueError):             # rows 0-8: the 16-cell panel
        system.encode_en(jp, 'x' * 34 + '\n' * 9 + 'y')
    assert system.encode_en(jp, 'x' * 32 + '\n' * 9 + 'y' * 40)   # rows 9+: 20 cells


def test_printf_and_stacked_rows():
    import exe
    import glyphs
    assert b'%s' in glyphs.encode('Depth %s')                       # sprintf must still see %s
    m = {'id': 'EXE-80106C58', 'text': '射\r界', 'slot': 8, 'fixed': False}
    assert exe.encode_en(m, 'Ran\nge').count(b'\r') == 1           # one strip per stacked row


def test_wrap_balanced():
    """Same row count as greedy, but no one-word last row."""
    import glyphs
    text = 'The rain kept falling on the old school building all night long, drag.'
    greedy = glyphs._greedy(text.split(), lambda k: 17, 0)
    rows = glyphs.wrap(text, 17)
    assert len(greedy[-1]) < 6 and len(rows) == len(greedy) and len(rows[-1]) >= 6
    assert all(glyphs.cells(r) <= 17 for r in rows) and ' '.join(rows) == text


@pytest.mark.slow
def test_code_pair_relocation():
    """A MOVE_CODE string too long for its slot moves and its lui/addiu pair is patched to the new address."""
    import struct
    import exe
    orig = exe.load()
    a = 0x80106B14
    (hi, lo), = exe.code_pairs(orig)[a]
    s = b'\x88\x9f' * 6                     # 12 bytes: the slot holds 8; a spare run takes it
    dirty = bytearray(orig)
    dirty[0xF0000:0xF0040] = b'\xff' * 64   # spare runs hold leftover glyph bytes, not zeros
    new = exe.rebuild(bytes(dirty), {f'EXE-{a:08X}': s}, spare=[(0xF0000, 64)])
    got = (struct.unpack_from('<H', new, hi)[0] << 16) + struct.unpack_from('<h', new, lo)[0]
    assert got != a and new[got - exe.BASE:got - exe.BASE + len(s) + 1] == s + b'\0'


@pytest.mark.slow
def test_english_build_gates():
    """The real script: nothing left Japanese by overflow, and the EXE changes only inside exediff's ranges."""
    import build
    import exe
    import exediff
    import romdiff
    out = build.changes(build.unpack() / 'tree')
    assert (build.ROOT / 'work/overflow.txt').read_text('utf-8') == ''
    orig = exe.load()
    errs, _ = romdiff.check(orig, out[exe.PATH], [range(lo, hi + 1) for lo, hi in exediff.ranges(orig)], [])
    assert errs == []


@pytest.mark.slow
def test_marker_build_changes():
    """Marker build: every EXE_PATCH word matches, pair glyphs land in the EXE font, every scenario file changes."""
    import build
    import font
    import glyphs
    build.MARKER = True
    try:
        out = build.changes(build.unpack() / 'tree')
    finally:
        build.MARKER = False
    exe = out['SLPS_020.15']
    assert sum(p.startswith('DATA2/EX') for p in out) == 34
    pair, ch = next(iter(glyphs.PAIRS.items()))
    o = font.offset(int.from_bytes(ch.encode('cp932'), 'big'))
    assert exe[o:o + font.SIZE] == font.pack(glyphs.pair_rows(pair))


@pytest.mark.slow
def test_bgtext_own_screens():
    """This game's own picture redraws (no "sister" key): each keeps its size, changes, and box sets resolve."""
    import bgtext
    spec = json.loads(bgtext.SPEC.read_text('utf-8'))
    own = [s for s in spec['screens'] if not s.get('sister')]
    assert own
    for item in own:
        t, new = bgtext.redraw(item, spec)
        assert len(new) == len(t['pix']) and new != t['pix'], item['tim']


def test_bgtext_rooms():
    """Room backgrounds: the baked dark Japanese labels go (every room's main part changes, sizes kept), and the
    label sprites they copy the English from all resolve to a redrawn screen."""
    import bgtext
    spec = json.loads(bgtext.SPEC.read_text('utf-8'))
    out = {t['off']: (t, new) for t, new in bgtext.rooms(spec)}
    for name, room in spec['rooms'].items():
        if name == '_':
            continue
        main = int(room['pair'][0].split('@')[1], 16)
        assert main in out, name
    for t, new in out.values():
        assert len(new) == len(t['pix']) and new != t['pix']
