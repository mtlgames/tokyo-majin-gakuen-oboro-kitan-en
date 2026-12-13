"""Build the patched disc: build/tmgok_en.bin/.cue.

    python -X utf8 build.py [--identity]
Steps: check rom.sha1; unpack the disc once (dumpsxiso -> work/disc/tree + layout.xml); write changed files to
build/files/<path>; rebuild with mkpsxiso from a layout whose changed files point at build/files.
--identity builds with no changes and asserts the original SHA-1 (phase 3 test, tests/test_identity.py).
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_rom

MKPSX = ROOT / 'tools/mkpsxiso/mkpsxiso-2.30-win64'
CUE = ROOT / 'rom/Tokyo Majin Gakuen - Oboro Kitan (Japan).cue'
WORK = ROOT / 'work/disc'
OUT = ROOT / 'build'


def orig_sha1() -> str:
    for line in (ROOT / 'rom.sha1').read_text(encoding='utf-8').splitlines():
        if line.strip() and not line.startswith('#'):
            return line.split()[0].lower()
    raise SystemExit('rom.sha1 has no entry')


def unpack(work=WORK):
    """dumpsxiso the original once; regenerable (work/ is gitignored)."""
    if not (work / 'layout.xml').is_file():
        work.mkdir(parents=True, exist_ok=True)
        subprocess.run([MKPSX / 'dumpsxiso.exe', '-x', work / 'tree', '-s', work / 'layout.xml', CUE],
                       check=True, capture_output=True)
    return work


def layout(work, files):
    """The dumped layout with absolute tree paths and each changed file's source pointed at its built copy.
    files: {'DATA2/EX/S27_1.ARC': Path}"""
    xml = (work / 'layout.xml').read_text(encoding='utf-8')
    tree = (work / 'tree').as_posix()
    xml = xml.replace('source="tree"', f'source="{tree}"')
    xml = re.sub(r'<license file="tree/', f'<license file="{tree}/', xml)
    stack, out, seen = [], [], set()
    for line in xml.splitlines():
        m = re.match(r'\s*<dir name="([^"]+)"', line)
        if m and not line.rstrip().endswith('/>'):
            stack.append(m.group(1))
        elif re.match(r'\s*</dir>', line):
            stack.pop()
        m = re.match(r'(\s*<file name="([^"]+)")(.*)', line)
        if m:
            path = '/'.join(stack + [m.group(2)])
            if path in files:
                rest = re.sub(r'\s*source="[^"]*"', '', m.group(3))
                line = f'{m.group(1)} source="{files[path].as_posix()}"{rest}'
                seen.add(path)
        out.append(line)
    missing = set(files) - seen
    assert not missing, f'changed files not in the layout: {sorted(missing)}'
    return '\n'.join(out) + '\n'


# Choice menu 0x8007D0D8 (scenario choices, quiz answers): each row starts at cell (18 - c) / 2 of c cells, plus a
# pixel offset byte (+0x56BF + row) of 6 when c is odd. An odd-length English row ends in a half-blank pair, 3 px
# left of centre: the offset is now 6 * (c & 1) + 4 * (last code's lead byte == glyphs.HALF_LEAD), in place of the
# old odd/even branch (0x8007D2E4-0x8007D328; t1-t4 are free in this loop). Phase 8 r6 verdicts, 2026-11-27.
CHOICE_HALF = [
    (0x8007D2E4, 0x90A20000, 0x90A30000),   # lbu v1, 0(a1)          c (cells in the row)
    (0x8007D2E8, 0x00000000, 0x3C028011),   # lui v0, 0x8011
    (0x8007D2EC, 0x30420001, 0x8C428410),   # lw v0, -0x7BF0(v0)     menu base
    (0x8007D2F0, 0x10400008, 0x00034840),   # sll t1, v1, 1
    (0x8007D2F4, 0x24030006, 0x00461021),   # addu v0, v0, a2        + 0x20000
    (0x8007D2F8, 0x3C028011, 0x00475021),   # addu t2, v0, a3        + row * 0x26
    (0x8007D2FC, 0x8C428410, 0x01495021),   # addu t2, t2, t1
    (0x8007D300, 0x00000000, 0x914B556D),   # lbu t3, 0x556D(t2)     lead byte of the row's last code (halfwords LE)
    (0x8007D304, 0x00511021, 0x30630001),   # andi v1, v1, 1         odd
    (0x8007D308, 0x00461021, 0x00036040),   # sll t4, v1, 1
    (0x8007D30C, 0x0801F4CB, 0x396B009B),   # xori t3, t3, HALF_LEAD
    (0x8007D310, 0xA04356BF, 0x2D6B0001),   # sltiu t3, t3, 1        half
    (0x8007D314, 0x3C028011, 0x00031880),   # sll v1, v1, 2
    (0x8007D318, 0x8C428410, 0x006C1821),   # addu v1, v1, t4        6 * odd
    (0x8007D31C, 0x00000000, 0x000B5880),   # sll t3, t3, 2
    (0x8007D320, 0x00511021, 0x006B1821),   # addu v1, v1, t3        + 4 * half (3 left the 1-px glyph gap on
    (0x8007D324, 0x00461021, 0x00511021),   # addu v0, v0, s1          the right: inkbox 3 px vs 1 on even rows)
    (0x8007D328, 0xA04056BF, 0xA04356BF),   # sb v1, 0x56BF(v0)
]
# Dialogue speaker tag 0x80070CA0: 【 drawn, the name's codes copied cell by cell, then 】: a grid cell (+0x156EA,
# column +0x156CC) and the drawn string 0x80107AD4 (jal 0x8001E280). An odd-length name used to end in a half-blank
# pair, a half-cell gap before 】 ("[Fuyou ]"); it now ends in a glyphs.tag_end() cell ("u]", a HALF_LEAD code), and
# after one the 】 is skipped: no column step, no drawn string (the text's first cell overwrites the grid's 】).
# Room for the test: the column's sign extension dropped (it is small), the row read into t4, "】" = gp + 0x1204.
TAG_END = [
    (0x80070E68, 0x24027A81, 0x906B56E8),   # lbu t3, 0x56E8(v1)     lead byte of the name's last code
    (0x80070E6C, 0xA46256EA, 0x24027A81),   # addiu v0, zero, 0x7A81 】
    (0x80070E70, 0x94A356CC, 0x396B009B),   # xori t3, t3, HALF_LEAD
    (0x80070E74, 0x3C048010, 0x11600013),   # beqz t3, 0x80070EC4    tag_end(): skip the rest
    (0x80070E78, 0x24630001, 0xA46256EA),   # sh v0, 0x56EA(v1)      (delay slot) grid 】
    (0x80070E7C, 0xA4A356CC, 0x94A356CC),   # lhu v1, 0x56CC(a1)     column
    (0x80070E80, 0x00031C00, 0x84AC56CA),   # lh t4, 0x56CA(a1)      row
    (0x80070E84, 0x84A556CA, 0x24630001),   # addiu v1, v1, 1
    (0x80070E88, 0x00031C03, 0xA4A356CC),   # sh v1, 0x56CC(a1)
    (0x80070E8C, 0x00051080, 0x000C1080),   # sll v0, t4, 2
    (0x80070E90, 0x00451021, 0x004C1021),   # addu v0, v0, t4
    (0x80070E98, 0x00451021, 0x004C1021),   # addu v0, v0, t4        21 * row (0x80070E94 sll v0, v0, 2 kept)
    (0x80070EB8, 0x24847AD4, 0x27841204),   # addiu a0, gp, 0x1204   "】" (was lui a0, 0x8010 at E74 + this)
]
# (RAM address, original word, new word) in SLPS_020.15; mapped from the sister's EXE_PATCH by masked code match
# (docs/re/text.md §Captions). Scene captions (fi..foc) drawn across the top instead of down the right edge.
EXE_PATCH = [
    # shadow band: quad (c, r) of char k was x = 278 + 8c, y = 14 + 7r + 14k, 8x7; now transposed
    (0x8006C098, 0x24420116, 0x2442000C),   # addiu v0, v0, 0x116 -> addiu v0, v0, 12   y = 12 + 8c
    (0x8006C0A0, 0xA7A20038, 0xA7A2003A),   # sh v0, 0x38(sp)     -> sh v0, 0x3a(sp)
    (0x8006C0A4, 0x000310C0, 0x00031023),   # sll v0, v1, 3       -> negu v0, v1
    (0x8006C0A8, 0x00431023, 0x30420006),   # subu v0, v0, v1     -> andi v0, v0, 6     6r (r is 0 or 1)
    (0x8006C0AC, 0x2442000E, 0x24420008),   # addiu v0, v0, 14    -> addiu v0, v0, 8    x = 8 + 6r + 12k
    (0x8006C0B4, 0xA7A2003A, 0xA7A20038),   # sh v0, 0x3a(sp)     -> sh v0, 0x38(sp)
    (0x8006C0B8, 0x24020008, 0x24020006),   # addiu v0, zero, 8   -> 6                  w
    (0x8006C0C0, 0x24020007, 0x24020008),   # addiu v0, zero, 7   -> 8                  h
    (0x8006C14C, 0x26B5000E, 0x26B5000C),   # addiu s5, s5, 14    -> 12                 per char
    (0x8006DC60, 0x0C006BFA, 0x0C006C0F),   # jal set rgb1        -> set rgb2: corner colours transpose too
    (0x8006DCA4, 0x0C006C0F, 0x0C006BFA),   # jal set rgb2        -> set rgb1
    # glyphs: char k was x = 0x118, y = 30 + 14k; now x = 20 + 12k, y = 14
    (0x8006E2FC, 0x3C15001E, 0x3C150014),   # lui s5, 30          -> lui s5, 20
    (0x8006E3A4, 0x24040118, 0x00152403),   # addiu a0, zero, 0x118 -> sra a0, s5, 16
    (0x8006E3A8, 0x00152C03, 0x2405000E),   # sra a1, s5, 16      -> addiu a1, zero, 14
    (0x8006E3D4, 0x3C02000E, 0x3C02000C),   # lui v0, 14          -> lui v0, 12
    # Fortune (占う) vertical name columns: names are drawn into VRAM slots 12 px wide, 20 per row at x 0x200, and
    # blitted 12*cells-1 high. Rows were 72 px apart (6 cells), so a longer English name ran into the row below and
    # its blit showed that slot's name ("Kyouichi Hou" + "Kureha"). Rows now 128 px apart: row 0 holds 9 cells,
    # row 1 (8 names, <= 8 cells) ends at y 224, below the labels drawn at (0x200, 0xE8).
    (0x800665B0, 0x000410C0, 0x000411C0),   # sll v0, a0, 3       -> sll v0, a0, 7      draw: VRAM y = 128*row
    (0x800665B4, 0x00441021, 0x00000000),   # addu v0, v0, a0     -> nop
    (0x800665B8, 0x000210C0, 0x00000000),   # sll v0, v0, 3       -> nop
    (0x80066EB0, 0x000810C0, 0x000811C0),   # sll v0, t0, 3       -> sll v0, t0, 7      blit: sprite v
    (0x80066EB4, 0x00481021, 0x00000000),   # addu v0, v0, t0     -> nop
    (0x80066EB8, 0x000210C0, 0x00000000),   # sll v0, v0, 3       -> nop
    # D1 given name first: the name caption 0x80040B5C (status header 0x8002EA08, formation 0x8002DB80, unit panel
    # 0x8004D5A0) built strcpy(rec+1 surname), strcat("　"), strcat(rec+8 given) into sp+0x10. Now NAME_STUB(rec, buf)
    # (jal at 0x80040BB4 written with the stub, see changes()); the rest of the old sequence is nop.
    (0x80040BB0, 0x27A40010, 0x02402021),   # addiu a0, sp, 0x10  -> move a0, s2
    (0x80040BB4, 0x0C02DC72, 0x0C02DC72),   # jal strcpy          -> jal NAME_STUB (written in changes())
    (0x80040BB8, 0x26450001, 0x27A50010),   # addiu a1, s2, 1     -> addiu a1, sp, 0x10
    (0x80040BBC, 0x27A40010, 0), (0x80040BC0, 0x3C058010, 0), (0x80040BC4, 0x0C02DC2A, 0),
    (0x80040BC8, 0x24A56D58, 0), (0x80040BCC, 0x27A40010, 0), (0x80040BD0, 0x0C02DC2A, 0),
    (0x80040BD4, 0x26450008, 0),
    # Same swap in the two hero-name joins (strcat hero+1, "　", hero+8; the hero always has a given name).
    (0x80027CA8, 0x24A50001, 0x24A50008),
    (0x80027CCC, 0x24A50008, 0x24A50001),
    (0x8002B72C, 0x24A50001, 0x24A50008),
    (0x8002B750, 0x24A50008, 0x24A50001),
    # and the save-slot header read back from the card (overwrite view): save record + 6 surname, + 0xD given
    (0x8002BBE4, 0x24A50006, 0x24A5000D),
    (0x8002BC08, 0x24A5000D, 0x24A50006),
] + CHOICE_HALF + TAG_END
# NAME_STUB(a0 rec, a1 buf): strcpy(buf, rec+8 given); if given: strcat(buf, "　" = gp+0x488 = 0x80106D58);
# strcat(buf, rec+1 surname). The separator only after a given name: ~130 units have a surname only.
# armips source: docs/re/text.md §Name order. Position-independent (jal to strcpy 0x800B71C8 / strcat 0x800B70A8).
NAME_STUB = [0x27BDFFE0, 0xAFBF001C, 0xAFB00018, 0xAFB10014, 0x00808021, 0x00A08821, 0x02202021, 0x0C02DC72,
             0x26050008, 0x92020008, 0x02202021, 0x10400003, 0x27850488, 0x0C02DC2A, 0x00000000, 0x02202021,
             0x0C02DC2A, 0x26050001, 0x8FBF001C, 0x8FB10014, 0x8FB00018, 0x03E00008, 0x27BD0020]
# SYSTEM.TIM (4bpp, 256 px = 128 B per row, pixel block last) 6-px ink glyphs at y 56 (index 1), the
# game adds the shadow: status header "1月 1日 A型" -> "1/ 1  A". Cell x -> 6 rows (1 = ink).
SYSTIM = 'DATA2/SYSTEM.TIM'
SYSTIM_GLYPHS = {
    216: ['...1....', '...1....', '..1.....', '..1.....', '.1......', '.1......'],  # 月 -> /
    224: ['........'] * 6,                                                          # 日 -> blank
    232: ['........'] * 6,      # 型 -> blank ("A"; a 6-px blood drop read as a spade with the shadow)
}


# bytes for tools/namepairs.asm (armips checks both): table 584 + glyph 24 + glyph code; insert code
NAMEPAIRS = (780, 600)


def name_pairs(exe: bytearray, region: int, code: int) -> bytes:
    """Typed names pack two letters per cell (tools/namepairs.asm, docs/re/text.md §Name pairs): the letter-half
    table at `region`, then armips patches the code into a copy of the EXE."""
    import font, glyphs
    letters = ' ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz'
    o = region - font.EXE_BASE
    exe[o:o + 11 * len(letters)] = bytes(sum(1 << 7 - x for x, c in enumerate(r) if c == '#')
                                         for ch in letters for r in glyphs.LATIN[ch])
    f = WORK / 'namepairs.exe'
    f.write_bytes(exe)
    subprocess.run([ROOT / 'tools/armips/armips.exe', ROOT / 'tools/namepairs.asm', '-strequ', 'EXE', f.as_posix(),
                    '-equ', 'REGION', hex(region), '-equ', 'SIZE', str(NAMEPAIRS[0]),
                    '-equ', 'CODE', hex(code), '-equ', 'CSIZE', str(NAMEPAIRS[1])], check=True)
    return f.read_bytes()


def systim(path):
    import tim
    data = bytearray(path.read_bytes())
    t = tim.scan(bytes(data))[0]
    base = t['end'] - len(t['pix'])
    for x0, rows in SYSTIM_GLYPHS.items():
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                o, sh = base + (56 + j) * 128 + (x0 + i) // 2, 4 * ((x0 + i) & 1)
                data[o] = data[o] & ~(15 << sh) | (int(c == '1') << sh)
    return bytes(data)


MARKER = False      # --marker: untranslated messages show their id (phase 5 marker build)
FOX = 'The quick brown fox jumps over the lazy dog. Pack my box with five dozen liquor jugs.'.split()


def _fill(prefix, fits):
    """prefix + pangram words while fits(text): a marker as long as its box holds."""
    text = prefix
    for k in range(80):
        cand = f'{text} {FOX[k % len(FOX)]}'
        if not fits(cand):
            break
        text = cand
    return text


def _fits(f):
    def ok(t):
        try:
            return f(t) is not False
        except ValueError:
            return False
    return ok


QA = {}            # --qa ID=text: one-line overrides for width stress builds (ids are unique across files)


def _load_en(name):
    f = ROOT / 'script/en' / f'{name}.json'
    return {**(json.loads(f.read_text('utf-8')) if f.exists() else {}), **QA}


def changes(tree) -> dict:
    """{disc path: new bytes}: English from script/en (or markers with --marker) encoded as letter pairs, the pair
    glyphs written into the EXE font, EXE_PATCH applied. Lines that don't fit stay Japanese and are listed."""
    import arc
    import event
    import exe as exe_str
    import font
    import glyphs
    assert glyphs.HALF_LEAD == 0x9B, 'CHOICE_HALF and TAG_END (xori t3, 0x9B) test this lead byte'
    assert exe_str.GP + 0x1204 == 0x80107AD4, 'TAG_END: addiu a0, gp, 0x1204 = "】"'
    import item
    import scenario as sc
    import system
    glyphs.PAIRS.clear()
    out, errors = {}, []

    # EXE strings first: a speaker name the EXE table can't hold must stay Japanese in the scenario tags too
    sp, exe = sc.speakers(), exe_str.load(tree)
    en, new = _load_en('EXE'), {}
    for m in exe_str.parse(exe):
        a = int(m['id'][4:], 16)
        if exe_str.keep_jp(m):
            continue
        if m.get('kana'):           # half-width readings over item / technique names: blanked (D10)
            new[m['id']] = b''
            continue
        if exe_str.SPEAKERS[0] <= a < exe_str.SPEAKERS[1]:
            text = sp.get(m['text'])
        else:
            text = en[m['id']] if m['id'] in en else (exe_str.marker(m) if MARKER else None)
        if text is None:
            continue
        try:
            new[m['id']] = exe_str.encode_en(m, text)
        except ValueError as e:
            errors.append(str(e))
            if exe_str.SPEAKERS[0] <= a < exe_str.SPEAKERS[1]:
                sp.pop(m['text'])

    choice_en = _load_en('CHOICE')

    def enc_choice(cid, _):
        text = choice_en.get(cid) or (cid if MARKER else None)
        return None if text is None else glyphs.encode(text)
    for sid, path, ents, ti in sc.scripts((tree,)):
        en = _load_en(sid)

        def enc(m):
            text = en.get(m.id)
            if text is None and MARKER:
                rows = 1 if m.kind in sc.LIMIT else sc.MAX_ROWS        # one box
                text = _fill(m.id, _fits(lambda t: len(sc.encode_en(m, t, sp)) <= rows))
            if text is None:
                return None
            try:
                return sc.encode_en(m, text, sp)
            except ValueError as e:
                errors.append(str(e))
                return None
        old = sc.text_of(ents[ti])
        body = sc.rebuild(old, sid, enc)
        try:
            flow = sc.patch_choices(ents[ti - 1], sid, enc_choice)
        except ValueError as e:
            errors.append(str(e))
            flow = ents[ti - 1]
        if body != old or flow != ents[ti - 1]:
            ents = list(ents)
            ents[ti], ents[ti - 1] = body, flow
            out[path] = arc.build(ents, arc.SECTOR)

    def row_marker(m):          # TRIAL / CREDITS: one marker per Japanese row, blank rows kept
        return '\n'.join(f'{m["id"][-2:]}.{k}' if r.strip() else '' for k, r in enumerate(m['text'].split('\n')))
    tables = [  # (module, script/en names, marker(m) -> text or None, encode(m, text))
        (item, ('ITEM',), lambda m: _fill(m['id'], _fits(lambda t: item.encode_en(m, t))), item.encode_en),
        (event, ('EVENT',), lambda m: None if m['field'].endswith('kana') else m['id'][-4:], event.encode_en),
        (system, ('COMBO', 'SHOUT', 'TECHDESC', 'TRIAL', 'CREDITS'),
         lambda m: row_marker(m) if m['id'][:5] in ('TRIAL', 'CREDI') else
         _fill(m['id'], _fits(lambda t: system.encode_en(m, t))), system.encode_en)]
    for mod, names, marker, encode in tables:
        en = {k: v for n in names for k, v in _load_en(n).items()}
        (ents, _), new_t = mod.load(tree), {}
        msgs = mod.parse(ents)
        for m in (msgs if isinstance(msgs, list) else [m for v in msgs.values() for m in v]):
            text = en.get(m['id']) or (marker(m) if MARKER else None)
            if m.get('field', '').endswith('kana'):
                text = ''           # readings drawn over names and technique names: blanked (D10)
            if text is None:
                continue
            try:
                new_t[m['id']] = encode(m, text)
            except ValueError as e:
                errors.append(str(e))
        if new_t:
            out[mod.PATH] = mod.rebuild(ents, new_t)

    # picture text last: the table passes above rebuild SYSTEM.ARC from the original. Pictures are swapped by pixels,
    # so every copy changes, in every ARC (a copy in EX/S27_2.ARC of the S27_1 dojo sign stayed Japanese when only
    # files holding a spec key were scanned; all ARCs scan in 0.2 s)
    import bgtext
    pics = bgtext.patches()
    for path in sorted(p.relative_to(tree).as_posix() for p in (tree / 'DATA2').rglob('*.ARC')):
        data = out.get(path) or (tree / path).read_bytes()
        out[path] = bgtext.apply(data, pics)
        assert not {t['pix'] for t in bgtext.tim.scan(out[path])} & set(pics), f'{path}: a picture kept its Japanese'

    out[SYSTIM] = systim(tree / SYSTIM)
    import strsub                          # English captions re-encoded into the epilogue video (jPSXdec, cached)
    out['MAJINKOU.STR'] = strsub.english('MAJINKOU')

    if errors:
        print(f'{len(errors)} messages left Japanese (overflow, full list work/overflow.txt):', *errors[:20], sep='\n  ')
    (ROOT / 'work/overflow.txt').write_text(''.join(e + '\n' for e in errors), 'utf-8')
    # pair-pool glyphs no pair took this build hold relocated strings (sister: the EXE string pools are full)
    runs = []
    for c in glyphs.spare_codes():
        o = font.offset(int.from_bytes(c.encode('cp932'), 'big'))
        if runs and runs[-1][0] + runs[-1][1] == o:
            runs[-1][1] += font.SIZE
        else:
            runs.append([o, font.SIZE])
    pairs = len(glyphs.PAIRS)
    # NAME_STUB goes in the tail of the last spare run that holds it, word-aligned; nothing else may use those bytes
    run = next(r for r in reversed(runs) if ((r[0] + r[1] - 4 * len(NAME_STUB)) & ~3) >= r[0])
    stub_at = (run[0] + run[1] - 4 * len(NAME_STUB)) & ~3
    run[1] = stub_at - run[0]
    # tools/namepairs.asm (typed names, two letters per cell): table + code in the tail of a spare run
    np_at = []
    for size in NAMEPAIRS:
        run = max(runs, key=lambda r: r[1])
        at = (run[0] + run[1] - size) & ~3
        assert at >= run[0], (f'no spare glyph run holds {size} B of tools/namepairs.asm (runs '
                              f'{sorted(r[1] for r in runs)[-6:]}, {len(glyphs.PAIRS)} pairs)')
        run[1] = at - run[0]
        np_at.append(at + font.EXE_BASE)
    exe = bytearray(exe_str.rebuild(exe, new, spare=runs))
    exe[stub_at:stub_at + 4 * len(NAME_STUB)] = b''.join(w.to_bytes(4, 'little') for w in NAME_STUB)
    stub_jal = (0x0C000000 | ((stub_at + font.EXE_BASE) & 0x0FFFFFFF) >> 2).to_bytes(4, 'little')
    assert len(glyphs.PAIRS) == pairs, 'a pair code was taken after its glyph slot went to EXE strings'
    for addr, old, word in EXE_PATCH:
        o = addr - font.EXE_BASE
        assert exe[o:o + 4] == old.to_bytes(4, 'little'), hex(addr)
        exe[o:o + 4] = word.to_bytes(4, 'little')
    o = 0x80040BB4 - font.EXE_BASE
    exe[o:o + 4] = stub_jal
    for pair, ch in glyphs.PAIRS.items():
        o = font.offset(int.from_bytes(ch.encode('cp932'), 'big'))
        exe[o:o + font.SIZE] = font.pack(glyphs.pair_rows(pair))
    out[exe_str.PATH] = name_pairs(exe, *np_at)
    print(len(glyphs.PAIRS), 'letter pairs of', len(glyphs.POOL))
    return out


def rebuild(work, files, name):
    """mkpsxiso the layout with `files` redirected -> (build/<name>.bin, its sha1)."""
    OUT.mkdir(exist_ok=True)
    xml = OUT / f'{name}.xml'
    xml.write_text(layout(work, files), encoding='utf-8')
    bin_, cue = OUT / f'{name}.bin', OUT / f'{name}.cue'
    subprocess.run([MKPSX / 'mkpsxiso.exe', '-y', '-q', '-o', bin_, '-c', cue, xml], check=True, cwd=work)
    with open(bin_, 'rb') as f:
        return bin_, hashlib.file_digest(f, 'sha1').hexdigest()


def build(identity=False):
    work = unpack()
    files = {}
    for path, data in ({} if identity else changes(work / 'tree')).items():
        f = OUT / 'files' / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
        files[path] = f
    bin_, got = rebuild(work, files, 'identity' if identity else 'tmgok_en')
    if identity:
        assert got == orig_sha1(), f'identity build differs: {got}'
        print('identity: identical')
    print(bin_, len(files), 'files changed, sha1', got)
    return bin_


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--identity', action='store_true', help='no changes; assert the original SHA-1')
    ap.add_argument('--marker', action='store_true', help='untranslated messages show their id (debug only)')
    ap.add_argument('--qa', action='append', default=[], metavar='ID=TEXT',
                    help='override one message (\\n = row break); width stress builds')
    ap.add_argument('--allow-overflow', action='store_true', help='exit 0 even when lines overflow (iteration)')
    a = ap.parse_args()
    MARKER = a.marker
    QA.update(s.split('=', 1) for s in a.qa)
    QA.update({k: v.replace('\\n', '\n') for k, v in QA.items()})
    check_rom.check()
    build(a.identity)
    if not a.identity and not a.allow_overflow and (ROOT / 'work/overflow.txt').read_text('utf-8').strip():
        sys.exit('build: FAILED, lines left Japanese by overflow (work/overflow.txt); --allow-overflow to iterate')
