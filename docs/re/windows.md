# Window budgets (width gate, phase 5)

Each text variant's limit, as the encoders use it. **measured** = seen in a marker / `--qa` stress build (shot named);
**guess** = widest Japanese, not yet measured: measure before translators fill it. Letter pairs: 1 cell = 12 px = 2
letters. Stress builds: `build.py --marker --qa 'ID=text'` (\n = row break), shots by `warp.py SCENE --cue
build/tmgok_en.cue --every 20`, extents by `tools/debug/inkrows.py DIR`. To overflow a table variant past its
budget: `tools/debug/stress_build.py [--cells 30] -- --marker --qa ...` (raises system.FIT / item.ROW_CELLS; every
COMBO / TECHDESC / ITEM marker then fills the raised width too).

| Variant | Budget | Encoder | Status |
|---|---|---|---|
| Dialogue box, rows with or after a tag | 20 - (2 + name cells) cells per row, 2 rows per box, up to 3 boxes (style cap) | `scenario.encode_en` | measured: S29_1-0007 / -0012 (【Mikado】 15 cells shown on both rows, the 16th clipped; row 2's indent lines up under the tag) |
| Narration (no tag) | 20 cells per row (x 36-276), 2 rows | same | measured: S33_1-0001..3 (20 cells shown, 21st clipped; W and m distinct) |
| Page arrow | x 283-289 on the last row: never covers a 20-cell row | - | measured |
| Speaker tag | drawn 【name】 (the EXE's 【 】 strings, kept Japanese); an odd-length name ends in a `glyphs.tag_end()` cell (last letter + 】, a HALF_LEAD code) and the engine then skips its 】 cell (`build.TAG_END`), row 2 hangs one cell further left | glossary Speakers | fixed 2026-12-13 (was 【Fuyou 】, a half-cell gap); name variables ({prNN} "Hiyuu .") and typed names keep the half cell |
| Scene caption (`fi..foc`) | 19 cells, one row across the top (EXE_PATCH) | `scenario.LIMIT` | measured: S29_1-0001, 38 letters at x 20-248 |
| Torture line | all printable ASCII renders; runs of spaces collapse (wrap splits words) | glyphs | measured: S29_1-0002 |
| JP calibration | every Japanese dialogue/narration row fits 20 cells (tag = name + 2); 31 rows over only by counting prNN as 7 cells | - | checked over all 16,488 rows |
| Choices (flow slots) | 34 bytes = 17 cells (the slot); centred, the bar is ~21 cells | `scenario.CHOICE_MAX` | measured: S36_1-C01..C03 (34 letters incl. 34 W's, all shown, centred; warp s36_1, 2026-11-22). Centring (menu 0x8007D0D8): cell (18 - c) / 2 + 6 px if c odd, + 4 px when the row ends in a half-blank pair (`build.CHOICE_HALF`, `glyphs.HALF_LEAD`); inkbox <= 1 px off on s34_1 / s35_1 / s36_1-3 (2026-11-27) |
| Item descriptions (ITEM) | 17 cells x 3 rows (x 90-304 in the shop's top box) | `item.ROW_CELLS` | measured: ITEM-008-02 stress (46 digits/row), shop buy list, 2026-11-22: the 18th cell is half under the frame. The 19 JP 18-char rows end on a hanging 。. Bag stocked with `tools/debug/poke.lua` (bags at GS+0xEAC, 40 B each, 20 two-byte slots; reader 0x80095250) |
| Technique descriptions (TECHDESC) | 16 cells x 2 rows (x 119-311, status 技一覧 bottom box under 【属性】【種別】) | `system.FIT` | measured: TECHDESC-000 stress (50 digits / 44 W per row), warp `techlist`, 2026-11-22: 16 cells shown, the 17th under the frame (the one JP 17-char row hangs a 。) |
| Technique names (EVENT tech) | 22 B = 11 cells, kana reading above | `event.LIMIT` | measured: EVENT-0000 / -0002 stress (22 digits / W), warp `techlist`; same name box in the battle technique window |
| Combo lines (COMBO) | 21 cells x 3 rows | `system.FIT` | JP-bound: = the widest Japanese row and row count, which the game draws, so English cannot overflow; room past it unmeasured (cut-in needs a party combo in battle: phase 8) |
| Battle shouts (SHOUT) | 21 cells, 1 row (42-byte record) | `system.FIT` | JP-bound: the record holds 42 B = 21 cells, and 43 Japanese shouts are 21 cells; not seen (warped battle: enemies out of the technique's range, `work/play/f2`) |
| 修行 screens (TRIAL) | rows 0-8: right panel, 16 cells; rows 9+: bottom box, 20 cells, only rows 9-12 shown (the original shows 4 of its 6-7 description rows too, no scroll key found: r1 r2 l1 square); the Japanese row count | `system.FIT`, `system.TRIAL_PANEL` | measured: TRIAL-00 stress (46 letters/row), warp `spiral` (the 修行 list, 第N問), 2026-11-22. Rows 13+: check the battle intro in phase 8 |
| Credits (CREDITS) | 20 cells per row, the Japanese row count | `system.FIT` | JP-bound: 7 chunks x 188 rows, widest 40 B = 20 cells; screen not found (no roll in S34; CREDITS-02..06 are a cast profile table: name / role / birthday / blood type): phase 8 debug-tool gap |
| EVENT names / places | surname, given 6 B; nickname 12 B; place 23 B | `event.LIMIT` | buffers re-traced on this EXE (`docs/re/text.md` §EVENT field sizes; place 24-B buffer, not the sister's 40); surname / given measured in the status header (6 W / 6 M fit, warp `status`) |
| EXE strings | widest Japanese row, Japanese row count; relocated when longer than the slot | `exe.encode_en` | JP-bound per string (cannot overflow what the game draws); marker ids seen on every warped menu (`work/qa/warp_marker1/`); room past the Japanese measured per screen in phase 7 when a line needs it |
| Kana readings (EVENT *-kana, EXE `kana`) | ruby over names / technique names (status header, 技一覧, battle technique window) | - | seen 2026-11-22; build.py blanks them per D10 (2026-11-25) |
| Battle goals (EVENT goal) | 16 B = 8 cells (widest Japanese); wider English = condensed strip on 8 cells | `event.LIMIT` | JP-bound: kept as a pointer (no buffer); box width past 8 cells unmeasured: phase 8 checks it on a battle start |
| Packed label sets (`exe.PACKED`) | cells per label, English `a|b|..` | `exe.encode_en` | sister-measured cells by identical Japanese (16 sets); the other 7 split per Japanese word: phase 8 checks each on screen. A label whose Japanese fills its cells is centred in them (`glyphs.centre`): save prompt はい/いいえ inkbox 5/6, 14/15 |
