# Disc layout and containers

One disc, `SLPS-02015`, one MODE2/2352 data track (746,381,328 bytes, no CDDA).
`dumpsxiso -x work/disc/tree -s work/disc/layout.xml rom/<cue>` unpacks it (3 s).

- **Identity rebuild:** verified 2026-11-22: `build.py --identity` (dumpsxiso layout -> mkpsxiso 2.30) gives SHA-1
  7573423e.. in ~10 s; redirecting files in the layout to copies is identical too (`tests/test_identity.py`, slow).
- **Files are found by path, not LBA:** the EXE sprintfs `\DATA2\EX\S%s.ARC`, `\DATA2\EX2\S%s.ARC`, `\DATA2\%s.ARC`,
  `\DATA2\SOUND\..\B%2.2d.ARC`, `\DATA2\SE.ARC`, `\DATA2\SYSTEM.TIM` and `\TOMA1.STR;1` etc. (file 0x801-0x8E0,
  0xEA5-0xEF0, 0x4745), so mkpsxiso may move and grow files freely.
- Files: `SLPS_020.15` (exe), `SYSTEM.CNF`, `license_data.dat`, `DUMMY` (34.6 MB padding), videos `MAJINKOU.STR`
  (also on the Kenpuuchou disc), `TOMA1.STR`, `TOMA2.STR` (new; check for on-screen text), XA audio `XA/{B1..B5,HV,
  SH,SL,SO,SP}/*.XA`, data `DATA2/` (note: `DATA2`, not `DATA` as on Kenpuuchou).
- EXE: PS-X EXE, pc 0x800B65B0, text at 0x80010000 (file 0x800), size 0xF8000; file offset = addr - 0x8000F800.

## ARC container (`tools/arc.py`) - verified

Same format as Kenpuuchou: u32 LE byte offsets, zero-terminated, header padded to 0x800; entry i spans
off[i]..off[i+1], last offset = file size, entries 0x800-aligned. `arc.parse` + `arc.build` roundtrip byte-identical
for 121 of 122 ARCs in DATA2 (scratch scan 2026-11-22; to become `tests/test_arc.py`). Not this format, as on
Kenpuuchou: `SE.ARC` (2 entries, rebuild differs) and `SKILL.ARC` (last offset 0x4A9000 vs size 0x4AA000).

Entry kinds by first word: `10 00 00 00` TIM; `0MTA`/`1MTA` sprite/anim sets; `MSCD` message sets; `CELL`;
offset-table sub-archives (u32 list).

MAP.ARC battle maps, a CELL then its @MAP, every 4th entry (verified by `tests/test_disc.py::test_cell_map_layout`,
renders checked by eye): **CELL** = `CELL`, u16 tile w (16), u16 tile h (16), u16 tile count, u16 layers, u32 @MAP
size; one 256-colour 15-bit CLUT per layer; tiles 8bpp. **@MAP** = `@MAP`, u32 layers, u16 cols, u16 rows,
(layers-1) u32 (0), then per layer rows x cols u16 tile indices (index 0 on upper layers = empty). Redrawing a sign
= editing its tiles' 8bpp pixels with that layer's CLUT; check whether a tile is reused elsewhere first.

Videos: dumpsxiso writes STR files as 2336-byte MODE2 sectors; `tools/strframes.py` adds sync + MSF headers so
ffmpeg's `psxstr` demuxer reads them.

## Scenario archives - verified (decode + roundtrip)

`DATA2/EX/S27_1..S34_2` (20 files) and `DATA2/EX2/S35_1..S35_11, S36_1..S36_3` (14 files): 34 scripts.
Layout as Kenpuuchou: entry 0 index, TIMs, second-last = flow bytecode, last = SJIS CRLF script text.
`tools/scenario.py roundtrip` (sister parser, paths switched to DATA2) re-encodes all 34 byte-identically with no
uncovered text lines (2026-11-22).

Chapter titles in Notes = the chapter-card TIM found in that ARC (guess for the chapter split; S28 has no new card).

| Scripts | Messages | JP chars | Choices | Notes |
|---|---|---|---|---|
| S27_1-S27_4 | 2,128 | 32.8k | 49 | 第零話 龍之刻 (prologue chapter) |
| S28_1-S28_2 | 1,562 | 26.7k | 18 | |
| S29_1-S29_3 | 1,462 | 23.8k | 8 | 外伝参 真心 |
| S30_1-S30_3 | 1,187 | 17.1k | 13 | 外伝四 雨月 |
| S31_1-S31_2 | 867 | 12.8k | 8 | 外伝伍 月下之花 |
| S32_1-S32_2 | 1,003 | 15.0k | 8 | 外伝六 厄日 |
| S33_1-S33_2 | 803 | 13.2k | 0 | 外伝七 痕 |
| S34_1-S34_2 | 1,817 | 34.6k | 48 | graduation / epilogue |
| S35_1-S35_11 | 176 | 3.7k | 53 | spiral cave (螺旋洞) floors, short |
| S36_1-S36_3 | 315 | 4.9k | 376 | crossover battle skits; flows hold many choice-like slots: check for false hits |
| **Total** | **11,320** | **184.8k** | **581** | |
