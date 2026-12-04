"""Build the "everything unlocked" memory card for Oboro Kitan (docs/re/saves.md).

The fan disc gates most of its content on a Kenpuuchou (SLPS-01432) save being on the card:
  3-C (Sakuranomori, the graduation / ending viewer)   needs a save from chapter 24 on
  旧校舎 (old school building, 真旧校舎, 螺旋洞)          needs a save from chapter 3 on
  生物室 (the 綺譚 episodes) and オカルト研              need a save at all
and two episodes ask for more (第零話 = final-chapter data, 疵 = Christmas-with-Maria data).

    python -X utf8 tools/debug/unlock_card.py work/saves/unlock_all.mcd \
        --knp "H:/translation/tokyo-majin-gakuen-kenpuuchou-psx/work/qa/portraits/save26/memcard1.mcd"

--knp is any card holding BISLPS-01432_00 (a Kenpuuchou scenario save): the output card is that card with
Oboro's system data (BISLPS-02015_S) added, taken from work/saves/sys_fresh.mcd (written by the save_sys
scene) with every unmapped unlock byte set to 0xFF and the three movies unlocked. The Kenpuuchou files are
copied byte for byte, so their block chain (which this tool does not need to understand) stays intact.

Card layout (tools/debug/save_layout.md): block b's directory frame is at 0x80 + (b-1)*0x80, its data at
b*0x2000; blocks 1..15; flag 0x51 first / 0x52 middle / 0x53 last, 0x04 size, 0x0A name, 0x7F XOR check.
"""
import argparse
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FRAME, BLOCK = 0x80, 0x2000
LIVE = (0x51, 0x52, 0x53)


def frame(card, b):
    return card[0x80 + (b - 1) * FRAME:0x80 + b * FRAME]


def entries(card):
    """{block: (flag, size, name)} for the 15 directory frames."""
    out = {}
    for b in range(1, 16):
        f = frame(card, b)
        if f[0] in LIVE:
            out[b] = (f[0], struct.unpack_from('<I', f, 4)[0], bytes(f[10:30]).split(b'\0')[0])
    return out


def find(card, name):
    for b, (_, _, n) in entries(card).items():
        if n == name:
            return b
    return None


def span(card, first):
    """Every block whose entry carries this file's name (its continuation frames)."""
    name = entries(card)[first][2]
    return [b for b, (_, _, n) in entries(card).items() if n == name]


def file_of(card, name):
    first = find(card, name)
    if first is None:
        return None
    size = struct.unpack_from('<I', card, 0x80 + (first - 1) * FRAME + 4)[0]
    blocks = span(card, first)
    return b''.join(bytes(card[b * BLOCK:(b + 1) * BLOCK]) for b in blocks)[:size]


def free_run(card, n):
    used = set(entries(card))
    for b in range(1, 16 - n + 1):
        if all(x not in used for x in range(b, b + n)):
            return list(range(b, b + n))
    raise SystemExit(f'no room for a {n}-block file')


def put(card, name, data, template=1):
    """Write NAME = DATA into the first free blocks, using block TEMPLATE's frame as the entry template."""
    assert len(card) == 128 * 1024 and card[:2] == b'MC', 'not a 128 KB PS1 memory card image'
    assert find(card, name) is None, f'{name.decode()} is already on this card'
    tpl = bytes(frame(card, template))
    blocks = free_run(card, (len(data) + BLOCK - 1) // BLOCK)
    for k, b in enumerate(blocks):
        f = bytearray(tpl)
        f[0] = 0x51 if k == 0 else (0x53 if k == len(blocks) - 1 else 0x52)
        struct.pack_into('<I', f, 4, len(data) if k == 0 else 0)
        struct.pack_into('<H', f, 8, 0xFFFF)
        f[10:30] = name.ljust(20, b'\0')
        f[127] = 0
        x = 0
        for c in f[:127]:
            x ^= c
        f[127] = x
        card[0x80 + (b - 1) * FRAME:0x80 + b * FRAME] = f
        card[b * BLOCK:(b + 1) * BLOCK] = data[k * BLOCK:(k + 1) * BLOCK].ljust(BLOCK, b'\0')
    return blocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('out')
    ap.add_argument('--knp', required=True, help='memory card holding BISLPS-01432_00 (Kenpuuchou save)')
    ap.add_argument('--sys', default=str(ROOT / 'work/saves/sys_fresh.mcd'), help='card holding BISLPS-02015_S')
    ap.add_argument('--all-ff', action='store_true',
                    help='also set the unmapped unlock bytes 0x0C-0x11F to 0xFF (draws broken CGs: not recommended)')
    a = ap.parse_args()

    sys.path.insert(0, str(ROOT / 'tools/debug'))
    import save  # noqa: E402

    card = bytearray(Path(a.knp).read_bytes())
    if not file_of(card, b'BISLPS-01432_00'):
        raise SystemExit(f'{a.knp}: no BISLPS-01432_00')
    sysdata = file_of(Path(a.sys).read_bytes(), b'BISLPS-02015_S')
    if not sysdata:
        raise SystemExit(f'{a.sys}: no BISLPS-02015_S')
    put(card, b'BISLPS-02015_S', sysdata)

    card = bytearray(save.edit(bytes(card), ['0xEB=0x01', '0xEC=0x01', '0xED=0x01']))
    if a.all_ff:
        card = bytearray(save.edit(bytes(card), ['0x0C-0x11F=0xFF']))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(card)
    for b, (flag, size, name) in sorted(entries(card).items()):
        print(f'block {b} {flag:02X} {size:6d} {name.decode()}')
    save.info(bytes(card))


if __name__ == '__main__':
    main()
