# Window budgets (width gate, phase 5)

Each text variant's limit, as the encoders use it. **measured** = seen in a marker / `--qa` stress build (shot named);
**guess** = widest Japanese, not yet measured: measure before translators fill it. Letter pairs: 1 cell = 12 px = 2
letters. Stress builds: `build.py --marker --qa 'ID=text'` (\n = row break), shots by `warp.py SCENE --cue
build/tmgok_en.cue --every 20`, extents by `tools/debug/inkrows.py DIR`.

| Variant | Budget | Encoder | Status |
|---|---|---|---|
| Dialogue box, rows with or after a tag | 20 - (2 + name cells) cells per row, 2 rows per box, up to 3 boxes (style cap) | `scenario.encode_en` | measured: S29_1-0007 / -0012 (【Mikado】 15 cells shown on both rows, the 16th clipped; row 2's indent lines up under the tag) |
| Narration (no tag) | 20 cells per row (x 36-276), 2 rows | same | measured: S33_1-0001..3 (20 cells shown, 21st clipped; W and m distinct) |
| Page arrow | x 283-289 on the last row: never covers a 20-cell row | - | measured |
| Speaker tag | drawn 【name】 (the EXE's 【 】 strings, kept Japanese); an odd-length name leaves a half-cell gap before 】 | glossary Speakers | measured (【Fuyou 】); fix the gap in phase 7 (pad glyph) |
| Scene caption (`fi..foc`) | 19 cells, one row across the top (EXE_PATCH) | `scenario.LIMIT` | measured: S29_1-0001, 38 letters at x 20-248 |
| Torture line | all printable ASCII renders; runs of spaces collapse (wrap splits words) | glyphs | measured: S29_1-0002 |
| JP calibration | every Japanese dialogue/narration row fits 20 cells (tag = name + 2); 31 rows over only by counting prNN as 7 cells | - | checked over all 16,488 rows |
| Choices (flow slots) | 34 bytes = 17 cells | `scenario.CHOICE_MAX` | guess (sister menu ~22 cells): measure in s36_1 quiz |
| Item descriptions (ITEM) | 18 cells x 3 rows | `item.ROW_CELLS` | guess |
| Technique descriptions (TECHDESC) | 17 cells x 2 rows | `system.FIT` | guess |
| Combo lines (COMBO) | 21 cells x 3 rows | `system.FIT` | guess |
| Battle shouts (SHOUT) | 21 cells, 1 row (42-byte record) | `system.FIT` | guess |
| 修行 screens (TRIAL), credits (CREDITS) | 20 cells per row, the Japanese row count | `system.FIT` | guess |
| EVENT names / places / techniques | surname, given 6 B; nickname 12 B; tech 22 B; place 39 B | `event.LIMIT` | guess (sister strcpy sizes; re-trace) |
| EXE strings | widest Japanese row, Japanese row count; relocated when longer than the slot | `exe.encode_en` | guess per screen (sister FIELDS / TABLES / ITEMS) |
