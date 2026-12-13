"""English text -> script bytes, widths and word wrap (port of the NDS repo's glyphs.py).

The renderer steps a fixed 12 px cell per SJIS character and reads 12x11 glyphs from the EXE (font.py), so English is
drawn as letter pairs: each pair gets a glyph (two 6 px letters from font/latin.txt) under a JIS level-2 kanji code
that no original game text uses (font/reserved.txt). ASCII letters in a script line are commands, so English never
goes in as ASCII; name variables ({pm}) stay commands.
"""
import re
from pathlib import Path

import font

ROOT = Path(__file__).resolve().parents[1]
LATIN_TXT = ROOT / 'font/latin.txt'
RESERVED_TXT = ROOT / 'font/reserved.txt'
CELL = 12
# name variables, and printf conversions (EXE 地下%s階: pair-encoded, "B%sF" showed literally) kept as raw ASCII
TOKEN = re.compile(r'\{(pr\d+|pm|pn|pa)\}|(%\d*[sd])')
_SPLIT = re.compile(r'(\{(?:pr\d+|pm|pn|pa)\}|%\d*[sd])')
NAME_CELLS = {'pm': 3, 'pn': 3, 'pa': 6}     # name entry boxes: surname 3, given 3, nickname 6 (seen 2026-10-26)
PR_CELLS = 7                                 # shortcut: longest cast name 7 chars (as NDS)
NORMALIZE = str.maketrans({'‘': "'", '’': "'", '“': '"', '”': '"', '—': '--', '–': '-', '…': '...', ' ': ' '})


def load_latin(path=LATIN_TXT) -> dict:
    """'=<hex> <advance>' then 12 rows (NDS format); row 0 is blank in every glyph and is dropped -> 11 rows."""
    out, lines, i = {}, path.read_text().splitlines(), 0
    while i < len(lines):
        if lines[i].startswith('='):
            code = lines[i][1:].split()[0]
            rows = lines[i + 1:i + 13]
            assert len(rows) == 12 and '#' not in rows[0] and all(len(r) <= 6 for r in rows), code
            out[chr(int(code, 16))] = [r.ljust(6, '.') for r in rows[1:]]
            i += 13
        else:
            i += 1
    return out


def _pool():
    reserved = set(RESERVED_TXT.read_text('utf-8')) if RESERVED_TXT.exists() else set()
    pool = []
    for code in range(0x989F, 0xEAA5):
        lead, trail = code >> 8, code & 0xFF
        if 0xA0 <= lead <= 0xDF or not 0x40 <= trail <= 0xFC or trail == 0x7F:
            continue
        try:
            ch = bytes([lead, trail]).decode('cp932')
        except UnicodeDecodeError:
            continue
        if ch not in reserved and not any(font.jis_index(code)[1] in r for r in font.NAME_RUNS):
            pool.append(ch)
    return pool


LATIN = load_latin() if LATIN_TXT.exists() else {}
POOL = _pool()
PAIRS = {}                  # 'ab' -> borrowed kanji, in order of first use (build-time)


# Pairs ending in a blank half ('s ') all take codes under one SJIS lead byte (the one with most pool codes): the
# choice menu (build.CHOICE_HALF) moves a row 3 px right when its last code has this lead, which centres odd-length
# English (the game centres by cells)
HALF_LEAD = 0x9B
POOLS = {True: [c for c in POOL if c.encode('cp932')[0] == HALF_LEAD],
         False: [c for c in POOL if c.encode('cp932')[0] != HALF_LEAD]}
USED = {True: 0, False: 0}
END_CODES = set()           # HALF_LEAD codes the tag_end() cells took (out of USED order)


def half_blank(pair) -> bool:
    return isinstance(pair, str) and pair[1] == ' ' and pair[0] != ' '


TAG_ENDS = set()            # tag_end() cells: HALF_LEAD codes too, which build.TAG_END tests


def tag_end(c: str) -> tuple:
    """The cell for an odd-length speaker name's last letter with the closing bracket right after it: 】's full-height
    shape, 2 px wide (ink at 6-7), so 4 px stay clear before the text's first cell (a 3 px ']' left 3: "[Fuyou]For")."""
    bracket = ['##'] + ['.#'] * 9 + ['##']
    rows = tuple(a + b + '....' for a, b in zip(LATIN[c], bracket))
    TAG_ENDS.add(rows)
    return rows


def tag(name: str) -> bytes:
    """A speaker name inside a 【 】 tag. An odd-length name ends in a tag_end() cell (a HALF_LEAD code), after which
    the engine draws no 】 cell (build.TAG_END): no half-cell gap before the bracket."""
    name = normalize(name)
    if len(name) % 2 == 0:
        return encode(name)
    return encode(name[:-1]) + pair_code(tag_end(name[-1])).encode('cp932')


def tag_cells(name: str) -> int:
    """Cells of 【name】 as drawn: the 】 cell is dropped after a tag_end()."""
    return 2 + cells(name) - len(normalize(name)) % 2


def pair_code(pair: str) -> str:
    if pair not in PAIRS:
        end = pair in TAG_ENDS
        h = half_blank(pair) or end
        pool, code = POOLS[h], None
        if end:     # from the pool's shortest runs of adjacent glyphs: the long ones stay whole (build: namepairs.asm)
            code = next((c for c in _end_order() if c not in END_CODES and c not in pool[:USED[h]]), None)
            END_CODES.add(code)
        else:
            while USED[h] < len(pool) and pool[USED[h]] in END_CODES:
                USED[h] += 1
            if USED[h] < len(pool):
                code = pool[USED[h]]
                USED[h] += 1
        if code is None:
            raise ValueError(f'out of pair codes ({len(pool)}{" half-blank" if h else ""})')
        PAIRS[pair] = code
    return PAIRS[pair]


def _end_order(_cache=[]):
    """HALF_LEAD codes for tag_end(): the shortest runs of adjacent font glyphs first, each from its back."""
    if not _cache:
        runs = []
        for c in POOLS[True]:
            o = font.offset(int.from_bytes(c.encode('cp932'), 'big'))
            if runs and runs[-1][-1][0] + font.SIZE == o:
                runs[-1].append((o, c))
            else:
                runs.append([(o, c)])
        _cache += [c for r in sorted(runs, key=len) for _, c in reversed(r)]
    return _cache


def spare_codes() -> list:
    """Pool codes no pair took, in code order (build: EXE string relocation and the stubs)."""
    taken = set(PAIRS.values())
    return [c for c in POOL if c not in taken]


def pair_rows(pair) -> list:
    if isinstance(pair, tuple):         # a cell of a condensed strip (strip())
        return list(pair)
    a, b = (LATIN[c] for c in pair)
    return [ra + rb for ra, rb in zip(a, b)]


def _condensed(c: str, ink: int, caps: int = 4) -> list:
    """Glyph c trimmed to its ink, inner columns OR-merged down to `ink` wide (capitals keep `caps`, m/w theirs,
    i/l and punctuation 1)."""
    g = LATIN[c]
    cols = [x for x in range(6) if any(r[x] == '#' for r in g)]
    if not cols:
        return ['.' * 2 for _ in g]             # space: 2 px
    x0, x1 = cols[0], cols[-1]
    rows = [r[x0:x1 + 1] for r in g]
    w = x1 - x0 + 1
    if c in "il!|.,:;'":
        return ['#' if '#' in r else '.' for r in rows]
    ink = caps if c.isupper() else ink
    if w > ink and c not in 'mwMW':
        k = w - ink + 1                          # merge columns 1..k into one
        rows = [r[0] + ('#' if '#' in r[1:1 + k] else '.') + r[1 + k:] for r in rows]
    return rows


def strip(text: str, max_cells: int, max_px: int = 0) -> str:
    """text drawn as one condensed proportional strip (1 px gaps) over <= max_cells codes (and <= max_px if
    given), for name fields too short for letter pairs. Tries 4 px letters, then 3 px. Raises ValueError when even
    that is too wide."""
    text = normalize(text)
    for ink in (4, 3):
        glyphs = [_condensed(c, ink) for c in text]
        width = sum(len(g[0]) for g in glyphs) + len(glyphs) - 1
        if width <= (max_px or max_cells * CELL):
            break
    else:
        raise ValueError(f'{text!r}: {width} px, a {max_cells}-cell name field holds {max_cells * CELL}')
    rows = ['.'.join(g[y] for g in glyphs) for y in range(11)]
    n = -(-width // CELL)
    rows = [r.ljust(n * CELL, '.') for r in rows]
    return ''.join(pair_code(tuple(r[k * CELL:(k + 1) * CELL] for r in rows)) for k in range(n))


# The save card header (名前 + hero name, LV, time) goes through a 2/3-width converter (0x8001E488: each 3 px of a
# glyph row -> (p0|p1), p2), so a Latin letter keeps 3 px and N reads as H, m as a block ("Hame"). Its label gets 3-px
# letters of its own, rows 2-8. shortcut: only the "Name" label's letters; add more if another header label needs them
MICRO = {'N': ['#.#', '##.', '###', '.##', '#.#', '#.#', '#.#'],
         'a': ['', '', '##.', '..#', '###', '#.#', '###'],
         'm': ['', '', '##.', '###', '#.#', '#.#', '#.#'],
         'e': ['', '', '.#.', '#.#', '###', '#..', '.##'],
         ' ': [''] * 7}


def micro(text: str) -> bytes:
    """text in MICRO letters on codes of its own: each letter's 3 px on columns 0, 2, 4 of its 6, which the
    converter keeps as they are (a full-size draw would show them spaced out)."""
    text += ' ' * (len(text) % 2)

    def half(c):
        return [(r[0] + '.' + r[1] + '.' + r[2] + '.') if r else '......'
                for r in [''] * 2 + MICRO[c] + [''] * 2]
    return b''.join(pair_code(tuple(a + b for a, b in zip(half(text[k]), half(text[k + 1])))).encode('cp932')
                    for k in range(0, len(text), 2))


def rotated(text: str) -> list:
    """text as a condensed strip turned 90° anticlockwise (read bottom to top) down two stacked 1-cell rows, for a
    vertical label one cell wide (射/界). Each row shows 11 px under a blank line, so the word splits at a 1 px
    gap between letters and that blank line stands in for it. Returns the two codes, top row first.
    shortcut: two rows only (the only stacked labels seen); generalise if a 3-row label turns up."""
    text = normalize(text)
    for ink, caps in ((4, 4), (3, 4), (3, 3)):
        glyphs = [_condensed(c, ink, caps) for c in text]
        h = ['.'.join(g[y] for g in glyphs) for y in range(11)]
        w = len(h[0])
        # turned: the word's first column is the bottom row, its top row the left column
        t = [''.join(h[x][w - 1 - y] for x in range(11)) for y in range(w)]
        cuts = [y for y, r in enumerate(t) if '#' not in r and y <= 11 and w - y - 1 <= 11]
        if cuts:
            break
    else:
        raise ValueError(f'{text!r}: {w} px, too long for two turned rows')
    g = min(cuts, key=lambda y: abs(y - (w - y - 1)))
    top, bottom = t[:g], t[g + 1:]
    ink = [x for r in t for x, p in enumerate(r) if p == '#']
    x0, x1 = min(ink), max(ink)
    pad = '.' * ((CELL - (x1 - x0 + 1)) // 2)                           # centred across the cell
    return [pair_code(tuple((pad + r[x0:x1 + 1]).ljust(CELL, '.') for r in rows))
            for rows in (['.' * 11] * (11 - len(top)) + top, bottom + ['.' * 11] * (11 - len(bottom)))]


def normalize(text: str) -> str:
    return text.translate(NORMALIZE)


def _segments(text):
    for part in _SPLIT.split(normalize(text)):
        m = TOKEN.fullmatch(part)
        if m:
            yield m.group(1) or m.group(2), None
        elif part:
            bad = [c for c in part if c not in LATIN]
            if bad:
                raise ValueError(f'unsupported character {bad[0]!r}')
            yield None, part


def encode(text: str) -> bytes:
    out = bytearray()
    for tok, lit in _segments(text):
        if tok:
            out += tok.encode('ascii')
            continue
        lit += ' ' * (len(lit) % 2)
        for i in range(0, len(lit), 2):
            out += pair_code(lit[i:i + 2]).encode('cp932')
    return bytes(out)


def centre(text: str, n: int = 0, snap: bool = False) -> bytes:
    """text centred in n cells (default: its own cell count), for labels the game left-aligns in a box the Japanese
    filled. An odd shift (3 px) draws the letters shifted, on codes of their own; snap=True rounds it to a whole
    letter instead (no new codes). Text with tokens: plain encode()."""
    text = normalize(text)
    n = max(n, cells(text))
    if TOKEN.search(text):
        return encode(text)
    off = (n * CELL - len(text) * 6) // 2
    if snap:
        off = off // 6 * 6
    if off % 6 == 0:            # no blank cells right of the text: labels are left-aligned
        return encode(' ' * (off // 6) + text)
    k1 = -(-(off + len(text) * 6) // CELL)
    rows = [('.' * off + ''.join(LATIN[c][y] for c in text)).ljust(k1 * CELL, '.') for y in range(11)]
    return ''.join(pair_code(tuple(r[k * CELL:(k + 1) * CELL] for r in rows)) for k in range(k1)).encode('cp932')


def cells(text: str) -> int:
    return sum(NAME_CELLS.get(tok, 2 if tok[0] == '%' else PR_CELLS) if tok else (len(lit) + 1) // 2 for tok, lit in _segments(text))


def _greedy(words, width, start):
    rows, row = [], ''
    for word in words:
        cand = f'{row} {word}' if row else word
        if cells(cand) <= width(start + len(rows)):
            row = cand
            continue
        if not row:
            raise ValueError(f'word too wide for row: {word!r}')
        rows.append(row)
        row = word
        if cells(word) > width(start + len(rows)):
            raise ValueError(f'word too wide for row: {word!r}')
    return rows + [row]


def wrap(text: str, max_cells) -> list:
    """max_cells: an int, or a function of the row index (rows that carry a tag are narrower). Balanced: each
    paragraph keeps the greedy row count, wrapped at the narrowest width that still gives it, so the last row isn't
    a one-word stub."""
    width = max_cells if callable(max_cells) else lambda k: max_cells
    rows = []
    for para in normalize(text).split('\n'):
        words = para.split()
        best = _greedy(words, width, len(rows))
        cap = max(cells(r) for r in best)
        while len(best) > 1 and cap > 1:
            cap -= 1
            try:
                cand = _greedy(words, lambda k: min(width(k), cap), len(rows))
            except ValueError:
                break
            if len(cand) != len(best):
                break
            best = cand
        rows += best
    return rows
