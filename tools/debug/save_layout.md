# Save layout (memory card), for `tools/debug/save.py`

Verified 2026-11-22 on the original disc. Card files (names built at 0x8002A22C):

| File | Written by | Content |
|---|---|---|
| `BISLPS-02015_S` | 旧校舎 -> セーブ; end-of-part / ending prompts | system data (below), 1 block |
| `BISLPS-02015_D` | the between-part save board (mode 3) | scenario progress; layout not mapped yet |
| `BISLPS-01432_NN` | (read only) | Kenpuuchou saves, read by 3-C 桜之杜 / 剣風帖ロード (mode 1); NN = slot `_00`; conditions docs/re/saves.md |

## System data (`_S`)

Block = 0x200-byte save header (title 東京魔人学園剣風帖外伝　システムデータ, CLUT, 1 icon frame), then a
0x12C-byte buffer built at 0x8002B128 (the rest of the 8 KB block is heap left-overs, not read back):

| Offset | Size | Field |
|---|---|---|
| 0x00 | u32 | running counter (RAM [0x80108240]+0, keeps counting while the game runs; play time) |
| 0x08 | u16 | save count ([0x80108240]+8, +1 per save) |
| 0x0A, 0x0B | u8 | from [0x80108240]+0xA/+0xB (fresh: 00 ff) |
| 0x0C..0x11F | | the struct at [0x80108244] (RAM copy used by the game; loaded from here at boot) |
| 0xEB, 0xEC, 0xED | u8 | movie unlocked: MAJINKOU, TOMA2, TOMA1 (title idle plays the unlocked ones in turn) |
| 0x120..0x125 | u8 | game state ([0x80108234]) +0x6C..+0x71 (fresh: 14 04 00 00 00 00) |
| 0x128 | u8 | XOR of bytes 0..0x127 (0x8001AAE0) |
| 0x129 | u8 | sum of bytes 0..0x127, low byte |

A bad 0x128/0x129 makes the game ignore the file at boot (RAM struct stays zero); `tests/test_debug.py` checks both.
Every other byte in 0x0C..0x11F is unmapped: all 0xFF loads fine and unlocks the three movies, but later room
transitions then draw broken CGs (seen 2026-12-04), so leave it alone and only set 0xEB-0xED = 1; the gallery, sound
test and story-list unlock flags are somewhere in there (map by diffing saves made before and after an unlock).

## Unlock card (`tools/debug/unlock_card.py`)

The fan disc needs a Kenpuuchou save on the card for 3-C, 生物室, 旧校舎 and オカルト研 (docs/re/saves.md).
`unlock_card.py OUT.mcd --knp CARD.mcd` copies `BISLPS-01432_00`/`_S` from CARD.mcd and adds this game's
system data with the movies unlocked. Card layout used there: block b's directory frame at 0x80 + (b-1)*0x80,
data at b*0x2000, blocks 1..15, flag 0x51 first / 0x52 middle / 0x53 last, 0x04 size, 0x0A name, 0x7F XOR.
Verified card: `work/saves/unlock_all.mcd` (2026-12-04).
