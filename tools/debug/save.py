"""Memory-card save editor for Oboro Kitan system data (BISLPS-02015_S). Layout: tools/debug/save_layout.md.

    python -X utf8 tools/debug/save.py info CARD.mcd
    python -X utf8 tools/debug/save.py blank OUT.mcd       # formatted empty card
    python -X utf8 tools/debug/save.py set CARD.mcd OUT.mcd 0x08=0x1234:2 0x0C-0x11F=0xFF ...
    python -X utf8 tools/debug/save.py selftest

`set` edits the 0x128-byte system data (offsets as in RAM [0x80108244] / the save buffer): OFF=VAL[:WIDTH] (LE) or
LO-HI=BYTE (a range), then rewrites the game's check bytes (+0x128 XOR, +0x129 sum of bytes 0..0x127; 0x8001AAE0).
Start from a game-written card (work/saves/sys_fresh.mcd: written in 旧校舎 -> セーブ from a blank card).
"""
import struct
import sys

FRAME, BLOCK = 0x80, 0x2000
SYS_NAME = b'BISLPS-02015_S'
DATA = 0x200   # data starts after the save header (title, CLUT, one icon frame)
SIZE = 0x128   # bytes covered by the check bytes


def entries(card):
    """(block, name) of every file's first block on a PS1 memory card."""
    assert card[:2] == b'MC' and len(card) == 128 * 1024, 'not a 128 KB PS1 memory card image'
    out = []
    for i in range(1, 16):
        f = card[i * FRAME:(i + 1) * FRAME]
        if f[0] == 0x51:   # first block of a file
            out.append((i, f[10:30].split(b'\0')[0]))
    return out


def sys_block(card):
    for blk, name in entries(card):
        if name == SYS_NAME:
            return blk * BLOCK
    raise SystemExit(f'no {SYS_NAME.decode()} on this card')


def check(data):
    x, s = 0, 0
    for b in data[:SIZE]:
        x ^= b; s = (s + b) & 0xFF
    return x, s


def edit(card, edits):
    card = bytearray(card)
    base = sys_block(card) + DATA
    d = card[base:base + SIZE + 2]
    for e in edits:
        k, v = e.split('=')
        if '-' in k:
            lo, hi = (int(t, 0) for t in k.split('-'))
            assert 0 <= lo <= hi < SIZE, e
            d[lo:hi + 1] = bytes([int(v, 0)]) * (hi - lo + 1)
        else:
            val, _, w = v.partition(':')
            off, w = int(k, 0), int(w or 1)
            assert 0 <= off and off + w <= SIZE, e
            d[off:off + w] = int(val, 0).to_bytes(w, 'little')
    d[SIZE:SIZE + 2] = bytes(check(d))
    card[base:base + SIZE + 2] = d
    return bytes(card)


def info(card):
    for blk, name in entries(card):
        print(f'block {blk}: {name.decode()}')
    base = sys_block(card) + DATA
    d = card[base:base + SIZE + 2]
    ok = tuple(d[SIZE:SIZE + 2]) == check(d)
    print(f'system data: play counter {struct.unpack_from("<I", d, 0)[0]}, saves {struct.unpack_from("<H", d, 8)[0]}, '
          f'check bytes {"ok" if ok else "BAD"}')
    runs, i = [], 0x0C   # non-zero runs of equal bytes, e.g. 0x00c-0x11f=ff
    while i < SIZE:
        j = i
        while j + 1 < SIZE and d[j + 1] == d[i]:
            j += 1
        if d[i]:
            runs.append(f'{i:#05x}={d[i]:02x}' if i == j else f'{i:#05x}-{j:#05x}={d[i]:02x}')
        i = j + 1
    print('non-zero bytes from 0x0C:', ' '.join(runs) or 'none')
    return ok


def blank():
    """A formatted empty card, byte-identical to PCSX-Redux's fresh memcard1.mcd."""
    card = bytearray(128 * 1024)

    def frame(i, head):
        card[i * FRAME:i * FRAME + len(head)] = head
        x = 0
        for b in card[i * FRAME:i * FRAME + 127]:
            x ^= b
        card[i * FRAME + 127] = x
    frame(0, b'MC')
    for i in range(1, 16):
        frame(i, b'\xa0' + bytes(7) + b'\xff\xff')
    for i in range(16, 36):
        frame(i, b'\xff\xff\xff\xff' + bytes(4) + b'\xff\xff')
    frame(63, b'MC')
    return bytes(card)


def selftest():
    assert blank()[:2] == b'MC' and blank()[127] == 0x0E and blank()[FRAME + 127] == 0xA0
    card = bytearray(b'MC' + bytes(128 * 1024 - 2))
    card[FRAME:FRAME + 30] = bytes([0x51, 0, 0, 0, 0, 0x20, 0, 0, 0xFF, 0xFF]) + SYS_NAME.ljust(20, b'\0')
    out = edit(bytes(card), ['0x08=0x1234:2', '0x20-0x23=0xFF'])
    d = out[BLOCK + DATA:BLOCK + DATA + SIZE + 2]
    assert d[8:10] == b'\x34\x12' and d[0x20:0x24] == b'\xff' * 4 and d[0x24] == 0
    assert d[SIZE] == 0x34 ^ 0x12 and d[SIZE + 1] == (0x34 + 0x12 + 4 * 0xFF) & 0xFF
    print('selftest ok')


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0] not in ('info', 'set', 'blank', 'selftest'):
        print(__doc__); sys.exit(2)
    if a[0] == 'selftest':
        selftest()
    elif a[0] == 'blank':
        open(a[1], 'wb').write(blank())
    elif a[0] == 'info':
        sys.exit(0 if info(open(a[1], 'rb').read()) else 1)
    else:
        open(a[2], 'wb').write(edit(open(a[1], 'rb').read(), a[3:]))
        info(open(a[2], 'rb').read())
