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
POOLS = ((0x800, 0xA000), (0xF0000, None))          # file offsets (JP runs: 0x964-0x59B8, 0xF66F4-0xF85C8)
STR = re.compile(rb'[^\0]+\0')
FULL = re.compile(r'[　-ヿ一-鿿！-～]')
HALF_KANA = re.compile(r'[｡-ﾟ]')
HALF_TEXT = re.compile(r'[ -~｡-ﾟ]+')


def _kana(s):
    """Half-width-kana text: item/technique readings (ｾｲｼｭｳﾑﾗﾏｻ), drawn by the half-width draw on Kenpuuchou's
    status screen; '%1d_ﾏｽ'. Flagged kana: True in the JSON (254 + 2 here)."""
    return bool(HALF_TEXT.fullmatch(s)) and len(HALF_KANA.findall(s)) >= 2
VAR = re.compile(r'pm|pn')                          # name variables, shown {pm} {pn} as in the scenario
# reached by forms code_refs misses: 並び替え閉じる = s7 + 0x12 + 0x1CA0 (addiu chain at 0x8003631C);
EXTRA_REFS = (0x80011CA0,)
# memory-card save titles, compared or written byte for byte, never translated (tests/test_extract.py waives them):
# Kenpuuchou's save title template (the crossover reads a Kenpuuchou card) and this game's own system-data title
DATA = ((0x800F9660, 0x800F9696), (0x800F9698, 0x800F96BE))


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
    code, out = set(code_refs(exe)), []
    r = refs(exe)

    def text(o, end):
        if o % 4 or not r.get(o + BASE):
            return None
        try:
            s = exe[o:end].decode('cp932')
        except UnicodeDecodeError:
            return None
        # CRLF rows are on-screen text here (装備袋が一杯です！ dialogs); a bare LF marks a printf line
        if not (FULL.search(s) and not HALF_KANA.search(s) or _kana(s)) \
                or re.search(r'[\0-\x09\x0b\x0c\x0e-\x1f\x7f-]', s) \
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
            if _kana(s):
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
        if op != 0x0F:
            continue
        for k in _paths(words, i):
            r, base = (w >> 16) & 31, (w & 0xFFFF) << 16
            for x in words[k:k + 12]:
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


def rebuild(exe, new, msgs=None):
    """new: {message id: bytes without NUL} -> the EXE, each string written in place, NUL-padded to its slot.
    Raises ValueError when one doesn't fit (its NUL included)."""
    out = bytearray(exe)
    for m in msgs or parse(exe):
        b = new.get(m['id'])
        if b is None:
            continue
        if len(b) + 1 > m['slot']:
            raise ValueError(f'{m["id"]}: {len(b)} bytes + NUL, the slot holds {m["slot"]}')
        o = offset(m['id'])
        out[o:o + m['slot']] = b.ljust(m['slot'], b'\0')
    return bytes(out)


def roundtrip(tree=ROOT / 'work/disc/tree'):
    exe = load(tree)
    msgs = parse(exe)
    return rebuild(exe, {m['id']: raw(m['text']) for m in msgs}, msgs) == exe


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
