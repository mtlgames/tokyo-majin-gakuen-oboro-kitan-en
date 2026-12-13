r"""Strings in the executable (SLPS_020.15; docs/re/text.md): C literals in two pools, 4-byte aligned, NUL-padded,
reached by pointer tables or lui/addiu pairs. Parsing ported from the sister repo's tools/exe.py (its SLPS_014.32 is
the same engine; this EXE is a rebuild, so every per-string table there, widths, packed labels, keep-Japanese ranges,
must be re-found here in phase 5). English goes back in place, so each fits its slot (the bytes up to the next
string). Rows split by CR or LF as in the Japanese.

Messages: EXE-<RAM address>.

    python -X utf8 tools/exe.py extract      # -> script/ja/EXE.json
    python -X utf8 tools/exe.py roundtrip    # re-encoding the Japanese gives the original EXE
"""
import bisect
import json
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATH = 'SLPS_020.15'
BASE = 0x8000F800                                   # RAM address = file offset + BASE (t_addr 0x80010000)
GP = 0x801068D0                                     # lui/addiu gp at file 0xA6E2C
# file offsets (JP runs: 0x964-0x59B8, 0xF66F4-0xF85C8); code follows the first pool (file 0x8800 = 0x80018000 is a
# jal that decodes as 畸: marking it hung the boot, phase 5)
POOLS = ((0x800, 0x6000), (0xF0000, None))
STR = re.compile(rb'[^\0]+\0')
FULL = re.compile(r'[　-ヿ一-鿿！-～]')
HALF_KANA = re.compile(r'[｡-ﾟ]')
HALF_TEXT = re.compile(r'[ -~｡-ﾟ]+')


def _kana(s):
    """Half-width-kana text: item/technique readings (ｾｲｼｭｳﾑﾗﾏｻ), drawn by the half-width draw on Kenpuuchou's
    status screen; also '%1d_ﾏｽ' (N squares, not flagged kana). Flagged kana: True in the JSON (254)."""
    return bool(HALF_TEXT.fullmatch(s)) and len(HALF_KANA.findall(s)) >= 2
VAR = re.compile(r'pm|pn')                          # name variables, shown {pm} {pn} as in the scenario
# reached by forms code_refs misses: 並び替え閉じる = s7 + 0x12 + 0x1CA0 (addiu chain at 0x8003631C);
EXTRA_REFS = (0x80011CA0,)
# memory-card save titles, compared or written byte for byte, never translated (tests/test_extract.py waives them):
# Kenpuuchou's save title template (the crossover reads a Kenpuuchou card) and this game's own system-data title
DATA = ((0x800F9660, 0x800F9696), (0x800F9698, 0x800F96BE))
# Tables below mapped from the sister's exe.py by identical Japanese text (2026-11-22, phase 5).
# never drawn: the dialogue speaker tag is strcmp'd against these 37 names (sister 0x800776B0), so each must equal the
# scenario tag's bytes; build.py fills them from the glossary Speakers table (sister 0x80104C18 + 0x2F38)
SPEAKERS = (0x80107B50, 0x80107C70)
# drawn only through the save card header's 2/3-width converter (glyphs.micro): 名前 (header builds 0x80027C88,
# 0x8002B70C, 0x8002BBC0, each drawn by 0x8001E198)
MICRO = {0x80106B58}
# hub-room greetings: 【name】text, then \r and full-width spaces that hang row 2 under the text, as story dialogue
GREET = (0x800106E4, 0x80010CD0)
# stay Japanese whatever script/en holds: name-entry kana/A-Z grids (typing reads the code under the cursor), the two
# digit tables, the birthday grid (full-width-space columns)
KEEP_JP = ((0x800145E0, 0x80014940), (0x80013EBC, 0x80013EC0), (0x8001518C, 0x80015190),
           (0x80014BBC, 0x80014C7C))
# label sets drawn whole, then blitted in 12 px slices: {id: cells per label}; English is 'a|b|..', each label padded
# to its cells (a condensed strip when pairs don't fit). Cells from the sister's PACKED by identical Japanese
# (measured there); the rest split per Japanese word (each word is a run of whole 12 px cells, so any slicing at word
# boundaries still lines up; phase 8 checks each on screen).
PACKED = {'EXE-80011C68': (7, 4, 2),        # 敵味方切り替え 並び替え 終了 (unit list footer)
          'EXE-80011C84': (4, 3, 6),        # 詳細表示 閉じる ユニット選択
          'EXE-80011CA0': (4, 3),           # 並び替え 閉じる
          'EXE-80011ACC': (4, 4, 2),        # 【属性】【種別】なし
          'EXE-80011B40': (4, 4),           # 【属性】【種別】
          'EXE-80014EB4': (2, 2),           # 下取 購入 (shop)
          'EXE-80014588': (2, 5, 2, 4),     # 苗字, 名前: the name-entry boxes sit on the spaces after each label
          'EXE-8001456C': (3, 10),          # あだ名 (nickname entry)
          'EXE-80014534': (3, 10),          # 出身地 (hometown entry)
          'EXE-80014550': (13,),            # 　　月　　日生まれ　　　型: month/day/blood boxes on cells 0-1, 3-4, 9-11
          'EXE-80011BAC': (4, 5, 4, 4, 4),  # 　武器 装飾品１ 装飾品２ header, values drawn on the spaces
          # 0x80092660 (sister) strcpys 福袋・ then strcats a god into a 16-byte buffer, drawn in a 7-cell field;
          # the slot here holds 7 bytes (sister 4 cells): 3
          'EXE-80107CF4': (3,), 'EXE-80107CFC': (3,), 'EXE-80107D04': (3,), 'EXE-80107D0C': (3,),
          'EXE-80107D14': (3,),
          'EXE-800143CC': (1,) * 9,         # 愛同喜友悩悲怒冷無 emotion row: one cell per emotion
          'EXE-80013FCC': (1,) * 9,         # 無愛悩喜友同悲冷怒
          'EXE-80011628': (2, 2, 3),        # 種類 習得 未習得
          'EXE-80011A7C': (2, 4),           # 決定 取り消し
          'EXE-800143E0': (2, 1, 1, 2),     # 自動 遅 速 ログ (message speed)
          'EXE-80106C60': (1, 1, 1),        # 強 弱 点
          'EXE-80013A20': (3, 2, 3),        # 警　告 はい いいえ = the cold-boot no-card warning
          # fortune (占う) screen: plain 'Save  Back' drew "ackF" (phase 8 tour); stars are picked by cell
          'EXE-80013E00': (5, 3, 2, 4),     # フラグ切替 セーブ 戻る 感情変更
          'EXE-80013DE4': (9, 2, 1, 1),     # エピローグフラグ　 なし ☆ ★
          # sound room: △ draws cells 0-3 (自動演奏), ○ cells 2-3 (演奏)
          'EXE-80013D68': (2, 2, 1, 2, 2, 2, 7)}  # 自動 演奏 中 停止 戻る 再生 ランダム演奏中


WORDS = re.compile(r'[ぁ-ヶ一-鿿Ａ-Ｚａ-ｚ｡-ﾟ]')


def keep_jp(m):
    """True for strings English never replaces: the tables above, and symbol-only strings (digit tables, blanks,
    【 】 drawn around the speaker tag: marking 【 made the tag read 'D0Fuyou ]', phase 5)."""
    a = int(m['id'][4:], 16)
    return any(lo <= a < hi for lo, hi in KEEP_JP + DATA) or not WORDS.search(m['text'])


def width(m):
    """Widest Japanese row in cells (a name variable counts as glyphs.NAME_CELLS; half-width kana as half)."""
    import glyphs
    var = re.compile(r'\{(pm|pn)\}')

    def w(r):
        return (len(re.sub(r'[ -~｡-ﾟ]', '', var.sub('', r))) + (len(re.findall(r'[ -~｡-ﾟ]', var.sub('', r))) + 1) // 2
                + len(var.findall(r)) * glyphs.NAME_CELLS['pm'])
    return max(w(r) for r in re.split('\r\n|\r', m['text']))


def marker(m):
    """Marker build: the id's last hex digits, as many as the Japanese width holds."""
    return m['id'][-min(4, 2 * width(m)):]


def _runs():
    """{address: run width}: one-line strings packed together (gaps < RUN_GAP) form a list (item, unit, club,
    terrain names...); each is drawn in the list's field, as wide as its widest Japanese (sister TABLES).
    shortcut: assumes each list shares one left-aligned field; phase 8 checks each screen, measure if one clips"""
    ja = json.loads((ROOT / 'script/ja/EXE.json').read_text('utf-8'))
    one = sorted((int(m['id'][4:], 16), m) for m in ja if not re.search('\r', m['text']) and not keep_jp(m))
    runs, out, prev = [], {}, None
    for a, m in one:
        if prev is None or a - prev >= RUN_GAP:
            runs.append([])
        runs[-1].append((a, width(m)))
        prev = a
    for r in runs:
        w = max(x for _, x in r)
        out.update((a, w) for a, _ in r)
    # pointer tables: strings whose pointer words sit within one record (PTR_GAP) of each other share a list, so a
    # name stored among others (炎の剣, a combo, among the enemy names) gets its list's field too
    exe = load()
    by = {a: m for a, m in one}
    locs = sorted((o, a) for a, os_ in pointers(exe).items() if a in by and not by[a].get('kana') for o in os_)
    tables, prev = [], None
    for o, a in locs:
        if prev is None or o - prev > PTR_GAP:
            tables.append(set())
        tables[-1].add(a)
        prev = o
    for t in tables:
        w = max(width(by[a]) for a in t)
        out.update((a, max(out.get(a, 0), w)) for a in t)
    return out


RUN_GAP = 0x40
PTR_GAP = 0x14      # the weapon record stride (name, reading, stats) at 0x800FA35C
RUNS = None
# item names (sister ITEMS, mapped by the same first/last Japanese: 伏姫の刀..太清神丹, 七支刀..牛黄丹): the
# equipment box the sister measured at 7 cells (its status screen, 2026-10-26)
ITEMS = ((0x80012554, 0x80013878), (0x80106E50, 0x801077DC))
ITEM_CELLS = 7
# measured / budgeted fields {(lo, hi): cells}: how each character addresses the hero (sister 0x80104AF4..0x80104B84,
# same Japanese) is dialogue's prNN, budgeted at glyphs.PR_CELLS
FIELDS = {(0x80107A34, 0x80107AC4): 7,
          # Old School floor-select box (seen 2026-11-25, warp oldbldg): the dungeon name sits left of ◀ floor ▶,
          # 50 px from the box edge to the ◀ (the "Old School" strip leaves 7 px); 真旧校舎 5 cells for the
          # 49 px "Old School EX" strip (still clear of the ◀)
          (0x80106B14, 0x80106B15): 4, (0x80010CE8, 0x80010CE9): 5,
          # sound-test BGM titles (warp sound): drawn from x 214, so 9 cells lose 2 px at the screen edge (the
          # Japanese 修羅之道行 ones too); 8 cells end at x 310
          (0x80013BD4, 0x80013D50): 8,
          # shop name plate (warp shop): a fixed 6-cell box, "Kisaragi Antiques" in pairs was cut to "Kisaragi Ant"
          (0x8001158C, 0x8001158D): 6, (0x80015154, 0x80015155): 6}
# labels the game draws left-aligned in a box the Japanese fills {addr: cells}: English centred in it (phase 8 r6
# verdicts: save prompt はい / いいえ boxes, status 装備変更 tab)
CENTRE = {0x80107CA8: 2, 0x80107CB0: 3, 0x800119D4: 4,
          0x80107CCC: 2, 0x80107D50: 2,     # shop 購入 "Buy" (r7: 23/28 px vs JP 23/22)
          0x80107C90: 2,                    # name entry 取消: the bottom button blits 2 cells ("Canc")
          0x80107D30: 2,                    # shop sell header [装備 n/所持 n]: drawn clipped to 2 cells ("Equi")
          0x80014D00: 9, 0x800145A4: 4,
          # battle command menu (技 道具 状態 待機 方陣技 移動): 3-cell strips, shorter English left the old cell
          # showing ("Iteml", "Waitus", worker 13)
          0x80106CF4: 3, 0x80106D04: 3, 0x80106D0C: 3, 0x80106D14: 3, 0x80106D1C: 3,
          # battle system menu (table 0x800F991C): each label blitted at its Japanese width, centred by it
          # ("Retry ||]", "Give Up ||||", "Objectiv", "Gath": worker 13)
          0x80011CEC: 6, 0x80011CE0: 5, 0x80106CEC: 2, 0x80011CD4: 5, 0x80011CC8: 4, 0x80011CBC: 4,
          0x80011CB0: 5,
          # game-over 警告 box 再挑戦しますか？: sized by the string's cells, its frame covered the last letter
          0x80011E54: 8}
# centred on whole letters: odd 3-px shifts take new pair codes, and the spare pool runs must still hold
# tools/namepairs.asm (build.NAMEPAIRS)
SNAP = {0x80106CF4, 0x80106D04, 0x80106D0C, 0x80106D14, 0x80106D1C,
        0x80011CEC, 0x80011CE0, 0x80106CEC, 0x80011CD4, 0x80011CC8, 0x80011CBC, 0x80011CB0}
# name entry (0x8008F054): 0x8001E280 draws these into an off-screen VRAM strip that a sprite blits at the Japanese
# width, so cells right of shorter English showed stale glyphs: pad them with blank cells (これでいいですか？, いいえ).
# Not 終了 0x80107CA0: the bottom button blits it 2 cells wide ("Don" when padded). The tab bar's 終了 is 0x800145A4
# ("  Done  " packed to 3 cells left the 4th cell showing the Hiragana tab's "na").
STRIP = {0x80107CA8, 0x80107CB0, 0x80014D00, 0x800145A4} | SNAP     # battle menus blit at the Japanese width too
# left-aligned lines blitted at the Japanese width (stale striped cells after shorter English): blank cells up to
# {addr: cells}. Shop gear panel: あと個持てます。 / 個数限定商品です。 / 個持っています。 (phase 8 stress_items)
PAD = {0x800151A4: 9, 0x80015164: 9, 0x80015178: 9}
# one-line strings whose leading spaces are kept (wrap() drops them): blank cells under an icon drawn at a fixed cell.
# □× "closes the details" (× on cell 0); shop item header ＜味方/＜攻撃 (7-byte copy) + 用＞　　効果力 (drop icon on
# cells 5-6 of the joined line, 効果力 on 7-9)
LEAD = {0x80011A44, 0x80013A34}


def field_width(m):
    """Cells English may use: the list's field for a one-line string in a run, else the Japanese width."""
    global RUNS
    if RUNS is None:
        RUNS = _runs()
    a = int(m['id'][4:], 16)
    one = '\r' not in m['text']
    item = ITEM_CELLS if any(lo <= a < hi for lo, hi in ITEMS) and one else 0
    field = next((c for (lo, hi), c in FIELDS.items() if lo <= a < hi and one), 0)
    if field:
        return field        # measured: wins over the Japanese width and the run / table guess
    return max(width(m), RUNS.get(a, 0), item)


def encode_en(m, en):
    """English -> slot bytes (pair-encoded, rows joined as in the Japanese, no taller than the Japanese, no wider than
    its field: field_width). A one-line name too wide for pairs becomes a condensed strip (glyphs.strip) on the
    field's cells, so no string grows past the widest Japanese of its list in bytes either (buffers copied by code
    are sized for that)."""
    import glyphs
    if m['id'] in PACKED:
        cells, labels = PACKED[m['id']], en.split('|')
        if len(labels) != len(cells):
            raise ValueError(f'{m["id"]}: packed labels of {cells} cells, got {en!r}')
        jp = [m['text'][sum(cells[:k]):sum(cells[:k + 1])] for k in range(len(cells))]

        def fit(t, c, j):
            # the Japanese fills its cells: centre (save prompt Yes / No, phase 8 r6); a 【tag】 has its value
            # drawn right after it, so it stays left ("ElementNone", r8)
            if len(glyphs.normalize(t)) < 2 * c and '　' not in j and not j.startswith('【'):
                b = glyphs.centre(t, c)
                return b + glyphs.encode('  ') * (c - len(b) // 2)
            return glyphs.encode(t.ljust(2 * c))
        try:        # a label too wide for pairs becomes a condensed strip on its cells
            # a label copied from the Japanese (☆ ★ symbols the font already has) keeps its Japanese bytes
            b = b''.join(t.encode('cp932') if t in m['text'] and len(t) == c else
                         fit(t, c, j) if glyphs.cells(t) <= c else
                         glyphs.strip(t, c).ljust(c, '　').encode('cp932') for t, c, j in zip(labels, cells, jp))
        except ValueError as e:
            raise ValueError(f'{m["id"]}: {e}') from None
        if len(b) >= m['slot']:
            raise ValueError(f'{m["id"]}: {len(b) + 1} bytes, the slot holds {m["slot"]} (packed labels)')
        return b
    w, eol = field_width(m), '\r\n' if '\r\n' in m['text'] else '\r'
    a = int(m['id'][4:], 16)
    if a in CENTRE:
        # wider than the blit: a condensed strip on exactly those cells (battle system menu 集合 = 2 cells)
        b = glyphs.centre(en, CENTRE[a], a in SNAP) if glyphs.cells(en) <= CENTRE[a] else \
            glyphs.strip(en, CENTRE[a]).ljust(CENTRE[a], '　').encode('cp932')
        while a in STRIP and len(b) // 2 < CENTRE[a] and len(b) + 2 < m['slot']:
            b += '　'.encode('cp932')
        if len(b) >= m['slot']:
            raise ValueError(f'{m["id"]}: {len(b) + 1} bytes centred, the slot holds {m["slot"]}')
        return b
    if GREET[0] <= a < GREET[1]:
        # "[Name] text" -> the font's 【 】 around the name (as the story tag, glyphs.tag), the text wrapped beside it in
        # the dialogue box's 2 rows of 20 cells (the one-row Japanese greetings share the box)
        import scenario
        name, body = re.fullmatch(r'\[([^\]]+)\] (.+)', en, re.S).groups()
        tag_cells = glyphs.tag_cells(name)
        rows = glyphs.wrap(body, scenario.ROW_CELLS - tag_cells)
        if len(rows) > scenario.MAX_ROWS:
            raise ValueError(f'{m["id"]}: needs {len(rows)} rows, the greeting box holds {scenario.MAX_ROWS}')
        close = '' if tag_cells == 1 + glyphs.cells(name) else '】'
        return ('【'.encode('cp932') + glyphs.tag(name) + close.encode('cp932') + glyphs.encode(rows[0]) +
                b''.join((eol + '　' * tag_cells).encode('cp932') + glyphs.encode(r) for r in rows[1:]))
    one = not re.search('\r', m['text'])
    n = len(re.split('\r\n|\r', m['text']))
    # bytes the string may take: a fixed slot or an inline copy (NUL included) caps a strip's codes too
    cap = min(m['slot'], m.get('copy', m['slot'])) - 1 if m['fixed'] else None
    strip_cells = min(w, cap // 2) if cap else w
    rowstrip = None
    if SPEAKERS[0] <= a < SPEAKERS[1]:
        rows = [en]
    else:
        try:
            rows = glyphs.wrap(en, w)
        except ValueError as e:
            rows = [None, e]
        lead = len(en) - len(en.lstrip(' '))
        if lead and a in LEAD and len(rows) == 1 and rows[0]:
            # wrap() drops leading spaces; these keep them to clear an icon drawn at a fixed cell
            rows = [' ' * lead + rows[0]]
        if (len(rows) > 1 or cap and rows[0] and len(glyphs.encode(en)) > cap) and one and not VAR.search(m['text']):
            try:
                b = glyphs.strip(en, strip_cells).encode('cp932')
            except ValueError as e:
                raise ValueError(f'{m["id"]}: {e}') from None
            if len(b) >= m['slot'] and m['fixed']:
                raise ValueError(f'{m["id"]}: {len(b) + 1} bytes, the slot holds {m["slot"]} (code-referenced)')
            return b
        if (rows[0] is None or len(rows) > n) and not one and '\n' in en and len(en.split('\n')) <= n:
            # stacked labels (射/界 down the status screen): English rows given with \n, each a condensed strip
            # when letter pairs overflow the row
            try:
                rowstrip = [glyphs.encode(r) if glyphs.cells(r) <= w else glyphs.strip(r, w).encode('cp932')
                            for r in en.split('\n')]
            except ValueError as e:
                raise ValueError(f'{m["id"]}: {e}') from None
        elif rows[0] is None and not one and n == 2 and w == 1 and '\n' not in en:
            # a one-word stacked label (射/界, 1 cell wide): the word turned up the two rows, unsplit
            try:
                rowstrip = [c.encode('cp932') for c in glyphs.rotated(en)]
            except ValueError as e:
                raise ValueError(f'{m["id"]}: {e}') from None
        elif rows[0] is None:
            raise ValueError(f'{m["id"]}: {rows[1]}')
    if rowstrip is None and len(rows) > n:
        raise ValueError(f'{m["id"]}: needs {len(rows)} rows, holds {n}')
    b = glyphs.tag(en) if SPEAKERS[0] <= a < SPEAKERS[1] else glyphs.micro(en) if a in MICRO else \
        eol.encode().join(rowstrip or [glyphs.encode(r) for r in rows])
    # the Japanese label's trailing blank cells separate it from what code draws next ("名前　" + name): keep
    # them when the field and the bytes allow
    pad = len(m['text']) - len(m['text'].rstrip('　'))
    if pad and one and m['text'].strip('　') and rowstrip is None and glyphs.cells(en) + pad <= w:
        p = b + '　'.encode('cp932') * pad
        if len(p) < min(m.get('copy', len(p) + 1), m['slot'] if m['fixed'] else len(p) + 1):
            b = p
    if a in PAD:
        b += '　'.encode('cp932') * max(0, PAD[a] - len(b) // 2)
    if len(b) >= m.get('copy', len(b) + 1):
        raise ValueError(f'{m["id"]}: {len(b) + 1} bytes, code copies {m["copy"]} (inline initialiser)')
    if len(b) >= m['slot'] and m['fixed']:
        raise ValueError(f'{m["id"]}: {len(b) + 1} bytes, the slot holds {m["slot"]} (code-referenced, cannot move)')
    return b


def load(tree=ROOT / 'work/disc/tree'):
    return (tree / PATH).read_bytes()


def refs(exe):
    """{RAM address: number of references}: 32-bit words pointing at it plus lui/addiu (ori) pairs."""
    out = {a: len(o) for a, o in pointers(exe).items()}
    for a in code_refs(exe) + list(EXTRA_REFS):
        out[a] = out.get(a, 0) + 1
    return out


def pointers(exe):
    """{RAM address: [file offsets of the aligned words holding it]}."""
    out = {}
    for i, w in enumerate(struct.unpack_from(f'<{len(exe) // 4}I', exe)):
        if 0x80010000 <= w < 0x80010000 + len(exe):
            out.setdefault(w, []).append(4 * i)
    return out


def code_refs(exe):
    """Addresses built by a lui then an addiu/ori on the same register (within 11 instructions), and string starts
    reached by $gp + offset (addiu, or the loads of an inlined `char buf[] = "..."` copy)."""
    words = struct.unpack_from(f'<{len(exe) // 4}I', exe)
    out = []
    for i, w in enumerate(words):
        if w >> 26 in (0x09, 0x23) and (w >> 21) & 31 == 28:
            a = GP + (w & 0xFFFF) - (0x10000 if w & 0x8000 else 0)
            if POOLS[1][0] + BASE <= a < BASE + len(exe) and a % 4 == 0 and exe[a - BASE - 1] == 0:
                out.append(a)
        if w >> 26 != 0x0F:
            continue
        rt = (w >> 16) & 31
        for k in _paths(words, i):
            for x in words[k:k + 11]:
                op = x >> 26
                if op in (0x09, 0x0D) and (x >> 21) & 31 == rt:
                    lo = x & 0xFFFF
                    out.append((((w & 0xFFFF) << 16) + (lo - 0x10000 if op == 0x09 and lo & 0x8000 else lo))
                               & 0xFFFFFFFF)
                    break
                if op == 0x0F and (x >> 16) & 31 == rt:
                    break
    return out


def code_pairs(exe):
    """{address: [(lui offset, addiu offset)]} for addresses built only as `lui rX, hi` + `addiu rX, rX, lo` with
    nothing between them touching rX, outside any delay slot: the addiu consumes the lui's register, so patching
    both immediates moves that reference and nothing else. Addresses also built any other way are left out."""
    words = struct.unpack_from(f'<{len(exe) // 4}I', exe)
    pairs = {}
    for i, w in enumerate(words):
        rt = (w >> 16) & 31
        if w >> 26 != 0x0F or not rt or len(_paths(words, i)) > 1:
            continue
        for j in range(i + 1, i + 12):
            x = words[j]
            if x >> 26 == 0x09 and (x >> 21) & 31 == rt:
                lo = x & 0xFFFF
                a = (((w & 0xFFFF) << 16) + lo - (0x10000 if lo & 0x8000 else 0)) & 0xFFFFFFFF
                if (x >> 16) & 31 == rt:
                    pairs.setdefault(a, []).append((4 * i, 4 * j))
                break
            if rt in ((x >> 21) & 31, (x >> 16) & 31, (x >> 11) & 31):
                break
    counts = {}
    for a in code_refs(exe):
        counts[a] = counts.get(a, 0) + 1
    # every code reference of the address must be one of these pairs
    return {a: p for a, p in pairs.items() if counts.get(a) == len(p) and a not in EXTRA_REFS}


# code-referenced strings allowed to move (code_pairs patched): only these. Making all 122 pair-built strings movable
# let pack mode relocate every one of them, and the status warp then landed on 剣風帖ロード (2026-11-25, untraced)
MOVE_CODE = {0x80106B14, 0x80010CE8, 0x80106C58, 0x80106C68}


def _paths(words, i):
    """Where to scan for the uses of a lui at word i: the next word, and the branch target too when the lui sits in
    a branch delay slot (the compiler hoists the shared lui there: 0x8005D17C, 0x8008DAB4)."""
    b = words[i - 1]
    op = b >> 26
    if op in (4, 5, 6, 7, 0x14, 0x15, 0x16, 0x17) or (op == 1 and (b >> 16) & 31 in (0, 1, 2, 3)):
        lo = b & 0xFFFF
        return [i + 1, i + lo - (0x10000 if lo & 0x8000 else 0)]
    return [i + 1]


def parse(exe, debug=False):
    """[{id, text, slot, fixed}]: text strings (full-width Japanese, referenced, aligned); slot = bytes up to the
    next one; fixed = code builds its address (lui/addiu), so it can't move. debug: the LF-terminated printf lines
    instead (memory card TTY output, never on screen: their slots are free space)."""
    code, out = set(code_refs(exe)) - (set(code_pairs(exe)) & MOVE_CODE), []
    r = refs(exe)

    def text(o, end):
        if o % 4 or not r.get(o + BASE):
            return None
        try:
            s = exe[o:end].decode('cp932')
        except UnicodeDecodeError:
            return None
        # CRLF rows are on-screen text here (装備袋が一杯です！ dialogs); a bare LF marks a printf line
        # 0xFF (cp932 U+F8F3) is never text: gp words of -1 before 装備 0x80107D30 (shop header) read as one string
        if not (FULL.search(s) and not HALF_KANA.search(s) or _kana(s)) \
                or re.search(r'[\0-\x09\x0b\x0c\x0e-\x1f\x7f-]', s) \
                or ('\n' in s.replace('\r\n', '')) != debug:
            return None
        return s

    for lo, hi in POOLS:
        for m in STR.finditer(exe, lo, hi or len(exe)):
            # a string right after a pointer table shares its run of non-NUL bytes: then try each word in the run
            o = next((o for o in [m.start()] + list(range(m.start() + 4 - m.start() % 4, m.end() - 1, 4))
                      if text(o, m.end() - 1)), None)
            if o is None:
                continue
            s = VAR.sub(r'{\g<0>}', text(o, m.end() - 1))
            # the slot stops at the next byte in use or the next referenced word (an empty string, a zero datum)
            end = m.end()
            while end < len(exe) and exe[end] == 0 and not (end % 4 == 0 and r.get(end + BASE)):
                end += 1
            out.append({'id': f'EXE-{o + BASE:08X}', 'text': s, 'slot': end - o, 'fixed': o + BASE in code})
            if _kana(s) and '%' not in s:       # '%1d_ﾏｽ' is the drawn "N squares" label, not a reading
                out[-1]['kana'] = True
    if not debug:
        for m, n in zip(out, inline_copies(exe, out)):
            if n:
                m['copy'], m['fixed'] = n, True
    return out


LOADS = {0x20: 1, 0x21: 2, 0x23: 4, 0x24: 1, 0x25: 2, 0x22: 'lwl', 0x26: 'lwr'}


def inline_copies(exe, msgs):
    """[bytes copied or 0] per message: `char buf[] = "..."` initialisers, which the compiler turns into lw/lh/lb
    (lwl/lwr) from a literal built by lui (+addiu) or $gp + offset. They copy the Japanese size, NUL included, so
    the English needs its NUL inside that."""
    spans = []
    for m in msgs:
        o = offset(m['id'])
        spans.append((o + BASE, o + BASE + (exe.index(b'\0', o) - o + 4 & ~3)))
    starts = [lo for lo, _ in spans]
    out = [0] * len(msgs)
    words = struct.unpack_from(f'<{len(exe) // 4}I', exe)

    def load(x, base):
        off = x & 0xFFFF
        ea = base + off - (0x10000 if off & 0x8000 else 0)
        n = LOADS[x >> 26]
        end = ea + 1 if n == 'lwl' else (ea | 3) + 1 if n == 'lwr' else ea + n
        k = bisect.bisect_right(starts, ea) - 1
        if k >= 0 and ea < spans[k][1]:
            out[k] = max(out[k], end - spans[k][0])

    for i, w in enumerate(words):
        op = w >> 26
        if op in LOADS and (w >> 21) & 31 == 28:
            load(w, GP)
        # lui $zero is data (a pointer table at 0x800FD858 read as code gave ダーリン a 3-byte "copy")
        if op != 0x0F or not (w >> 16) & 31:
            continue
        for k in _paths(words, i):
            r, base = (w >> 16) & 31, (w & 0xFFFF) << 16
            # 24: the 17-byte 真旧校舎　最下層 copy at 0x80040E58 is unrolled over 19 instructions
            for n, x in enumerate(words[k:k + 24]):
                jmp = words[k + n - 2] if n >= 2 else 0
                if jmp >> 26 == 2 or jmp >> 26 == 0 and jmp & 0x3F == 8 and jmp:
                    break       # past j / jr and its delay slot: another path (ダーリン's false copy at 0x8006B554)
                xo = x >> 26
                if xo in LOADS and (x >> 21) & 31 == r:
                    load(x, base)
                if xo == 0x09 and (x >> 21) & 31 == r:      # addiu t6, v0, lo: follow the base into t6
                    lo = x & 0xFFFF
                    base += lo - (0x10000 if lo & 0x8000 else 0)
                    r = (x >> 16) & 31
                    continue
                if ((x >> 11) & 31 if xo == 0 else (x >> 16) & 31 if 0x08 <= xo < 0x28 else None) == r:
                    break
    return out


def offset(mid):
    return int(mid[4:], 16) - BASE


def raw(text):
    return re.sub(r'\{(pm|pn)\}', r'\1', text).encode('cp932')


def rebuild(exe, new, pack=False, spare=()):
    """new: {message id: bytes (no NUL)} -> the EXE bytes (sister exe.py). Each string is written over its slot,
    NUL-padded; one too long for it moves to the space the others freed (4-aligned, best fit) and its pointers are
    repointed. When the freed tails are too fragmented, pack: every movable new string gives up its slot (adjacent
    free runs merge) and all are placed again, largest first. spare: more (file offset, bytes) runs nothing reads."""
    try:
        return _rebuild(exe, new, pack, spare)
    except ValueError:
        if pack:
            raise
        return _rebuild(exe, new, True, spare)


def _rebuild(exe, new, pack, spare):
    msgs = {m['id']: m for m in parse(exe)}
    debug = parse(exe, debug=True)
    ptrs, pairs, exe = pointers(exe), code_pairs(exe), bytearray(exe)
    free, moving = [[(o + 3) & ~3, n - ((o + 3) & ~3) + o] for o, n in spare], []
    for m in debug if any(len(b) >= msgs[i]['slot'] for i, b in new.items()) else ():
        # printf then prints whatever moved in (letter pairs, no '%'), only to the TTY
        o = offset(m['id'])
        exe[o:o + m['slot']] = bytes(m['slot'])
        free.append([o, m['slot']])
    for mid, b in new.items():
        o, n = offset(mid), msgs[mid]['slot']
        if len(b) < n and (msgs[mid]['fixed'] or not pack):
            exe[o:o + n] = b.ljust(n, b'\0')
            used = (len(b) + 4) & ~3
        else:
            if msgs[mid]['fixed']:
                raise ValueError(f'{mid}: {len(b) + 1} bytes, the slot holds {n} (code-referenced, cannot move)')
            exe[o:o + n] = bytes(n)
            used = 0
            moving.append((mid, b))
        if n - used >= 4:
            free.append([o + used, n - used])
    merged = []
    for g in sorted(free):
        if merged and merged[-1][0] + merged[-1][1] == g[0]:
            merged[-1][1] += g[1]
        else:
            merged.append(g)
    free = merged
    # same English already in place: moved copies point at it (literals are never written to)
    placed = {b: offset(mid) for mid, b in new.items() if (mid, b) not in moving}
    for mid, b in sorted(moving, key=lambda x: -len(x[1])):
        need = (len(b) + 4) & ~3
        if b in placed:
            o = placed[b]
        else:
            gap = min((g for g in free if g[1] >= need), key=lambda g: g[1], default=None)
            if gap is None:
                raise ValueError(f'{mid}: no free space left for {need} bytes')
            o = placed[b] = gap[0]
            exe[o:o + need] = b.ljust(need, b'\0')  # spare runs still hold glyph bytes: write the NUL
            gap[0] += need
            gap[1] -= need
        assert exe[o:o + len(b) + 1] == b + b'\0', f'{mid}: not NUL-terminated at {o + BASE:#x}'
        for p in ptrs.get(offset(mid) + BASE, []):
            exe[p:p + 4] = (o + BASE).to_bytes(4, 'little')
        a = o + BASE
        for hi, lo in pairs.get(offset(mid) + BASE, []):
            struct.pack_into('<H', exe, hi, (a + 0x8000) >> 16 & 0xFFFF)
            struct.pack_into('<H', exe, lo, a & 0xFFFF)
    return bytes(exe)


def roundtrip(tree=ROOT / 'work/disc/tree'):
    exe = load(tree)
    return rebuild(exe, {m['id']: raw(m['text']) for m in parse(exe)}) == exe


if __name__ == '__main__':
    if sys.argv[1] == 'extract':
        msgs = parse(load())
        (ROOT / 'script/ja/EXE.json').write_text(json.dumps(msgs, ensure_ascii=False, indent=1), 'utf-8',
                                                 newline='\n')
        print('wrote script/ja/EXE.json', len(msgs), 'strings')
    elif sys.argv[1] == 'roundtrip':
        ok = roundtrip()
        print('roundtrip', 'ok' if ok else 'FAIL')
        sys.exit(0 if ok else 1)
