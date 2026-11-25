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
]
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
    # so every copy in a file changes; shortcut: only files holding a spec key (all copies are there: gen_bgtext.py)
    import bgtext
    pics = bgtext.patches()
    for path in sorted({'DATA2/' + s['tim'].split('@')[0] for s in json.loads(bgtext.SPEC.read_text('utf-8'))['screens']}):
        data = out.get(path) or (tree / path).read_bytes()
        out[path] = bgtext.apply(data, pics)
        assert not {t['pix'] for t in bgtext.tim.scan(out[path])} & set(pics), f'{path}: a picture kept its Japanese'

    if errors:
        print(f'{len(errors)} messages left Japanese (overflow, full list work/overflow.txt):', *errors[:20], sep='\n  ')
    (ROOT / 'work/overflow.txt').write_text(''.join(e + '\n' for e in errors), 'utf-8')
    # pair-pool glyphs no pair took this build hold relocated strings (sister: the EXE string pools are full)
    runs = []
    for c in glyphs.POOL[len(glyphs.PAIRS):]:
        o = font.offset(int.from_bytes(c.encode('cp932'), 'big'))
        if runs and runs[-1][0] + runs[-1][1] == o:
            runs[-1][1] += font.SIZE
        else:
            runs.append([o, font.SIZE])
    pairs = len(glyphs.PAIRS)
    exe = bytearray(exe_str.rebuild(exe, new, spare=runs))
    assert len(glyphs.PAIRS) == pairs, 'a pair code was taken after its glyph slot went to EXE strings'
    for addr, old, word in EXE_PATCH:
        o = addr - font.EXE_BASE
        assert exe[o:o + 4] == old.to_bytes(4, 'little'), hex(addr)
        exe[o:o + 4] = word.to_bytes(4, 'little')
    for pair, ch in glyphs.PAIRS.items():
        o = font.offset(int.from_bytes(ch.encode('cp932'), 'big'))
        exe[o:o + font.SIZE] = font.pack(glyphs.pair_rows(pair))
    out[exe_str.PATH] = bytes(exe)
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
