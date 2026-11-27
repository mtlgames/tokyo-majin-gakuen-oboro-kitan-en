# Text engine

Same engine as PS1 Kenpuuchou: read `H:\translation\tokyo-majin-gakuen-kenpuuchou-psx\docs\re\text.md` for the
full description (message box, backlog, name entry, captions, recaps, copy sites). This file records what has been
checked **on this disc**; every sister EXE address must be re-found here (the EXE is a rebuild, see prior-work.md).

## Encoding - verified (decode + roundtrip)

Shift-JIS (cp932) throughout, no text compression found. `tools/scenario.py roundtrip` decodes and re-encodes all 34
scenario scripts byte-identically. `jp_left.py --sjis` applies.

## Scenario scripts - verified (roundtrip); flow keying a guess

- Dialect identical to Kenpuuchou (and NDS): `[ speaker ]` tags, `r` row break, `wc`/`wc_`/`wNc` waits, `l<base>(<reading>)`
  ruby, `pm/pn/pa/prNN` name variables, `fi..foc` captions, ASCII command lines (`ef01..`, `si0se..`, `mi0mu..`,
  `xa..`). ASCII letters are commands, so English must be encoded as 2-byte codes (sister: letter pairs on borrowed
  level-2 kanji codes, `glyphs.py`).
- Flow (second-last entry): u16 BE count, 6-byte records (u16 BE id, u32 BE offset). **Guess** (as sister):
  keyed by label, so text may change length. The sister shipped grown text (S01_1 1.9x plays), so likely safe here.
- Choices sit in the flow: `00 02 00 nn` + NUL-padded SJIS in a 36-byte slot (`scenario.CHOICE`, max 34 bytes).
  581 hits here; S36_1-3 alone give 376, and they are real: S36 is the quiz mode (問題 menu), its hits are the
  multiple-choice answers (character names, chapter titles, counts like ７回, colour pairs 夏が青で、冬が赤). Some
  repeat across questions (same text, separate slots).
- Message counts per script: `disc.md`.

## Font - verified (disasm + marker build, phase 5)

12 x 11 px, 1 bpp, 22 bytes/glyph, in the EXE at the sister's addresses + 0x3358:
non-kanji (SJIS 0x8140-0x84BE) 0x800D3F7C, JIS level 1 0x800D6C84, level 2 0x800E6B54. SJIS -> glyph lookup
`0x8001E948` (sister 0x8002281C; loads exactly these three table bases), one-char draw `0x8001E5B8` (sister
0x80022478), second indexer `0x8001E9E8` (sister 0x800228D4). Found by masked code match against the sister EXE
(constants and jal targets masked); `font.py show` renders 東京魔人學園朧綺譚 from the level-1/2 tables.

## Insertion (phase 5) - marker build boots

Ported from the sister: English = **letter pairs** on level-2 kanji codes no original text uses (`tools/glyphs.py`,
`tools/font.py`, `font/latin.txt` 6-px letters, `font/reserved.txt` from `jpinv.py --reserved`). Pool: 3,026 codes
(sister needed 2,608). The reservation skips image entries (`textcov._image`): SYSTEM.ARC gallery pictures pass the kana
filter and reserved 2.4k false kanji (pool was 817). `build.py [--marker]` encodes script/en (or markers), writes each
pair's glyph over its code in the EXE font, and relocates EXE strings that outgrow their slot into unused pool glyph
runs (sister `exe.rebuild(spare=)`, pointer words repointed; code-referenced strings must fit in place).

- EXE tables mapped from the sister by identical Japanese text (`exe.py`): `SPEAKERS` 0x80107B50-0x80107C70 (37 names
  strcmp'd against the scenario tag; build fills them from the glossary Speakers table, and a name the table can't
  hold keeps the tag Japanese too), `KEEP_JP` (name-entry kana/A-Z grids, two digit tables, birthday grid), `PACKED`
  (label sets drawn in 12-px slices; untraced, kept Japanese; includes the cold-boot warning 警　告はいいいえ).
- **Pool bound fix:** the first EXE pool was scanned to file 0xA000, but code starts after 0x59C4; the jal at
  0x80018000 decoded as 畸 + NUL. Its marker hung the boot (bisected by id range). `POOLS[0]` now ends at 0x6000.
- Captions: sister's `EXE_PATCH` (tategaki down the right edge -> one row across the top) re-found: band quads at
  sister + 0x59B0 (0x8006C098..), rgb setters swapped at 0x8006DC60 / 0x8006DCA4 (jal 0x8001AFE8 / 0x8001B03C),
  glyph x/y at 0x8006E2FC / 0x8006E3A4 / 0x8006E3A8 / 0x8006E3D4 (the loop around them differs a little: `move s1, s3`).
  No recaps (`ls..le`) on this disc, so the sister's recap patch is not ported.
- EXE field widths (phase 7, 2026-11-25, `exe.field_width`): a one-line string is drawn in its list's field = the
  widest Japanese of (a) its address run (strings < 0x40 apart; gives items the sister's measured 7 cells) and (b) its
  pointer table (pointer words <= 0x14 apart, the weapon record stride; 炎の剣 is a combo stored among enemy names).
  English too wide for pairs there becomes a condensed strip (`glyphs.strip`), so bytes never pass the list's widest
  Japanese. Unmeasured guess: phase 8 checks each screen. EXE overflow 565 -> 17 -> 0.
- Phase 7 end (2026-11-25): `exe.ITEMS` (sister ITEMS: item names 7 cells), `exe.FIELDS` (measured / budgeted:
  prNN address forms 7, Old School floor-select label 4 / 5 cells, seen on warp `oldbldg`) win over the run guess.
  Fixed strings: a strip's codes are capped by the slot or inline copy. `inline_copies` scans 24 instructions (the
  17-byte 真旧校舎　最下層 copy at 0x80040E58 into the place buffer 0x8010B4C0) and stops past j/jr (ダーリン's false
  3-byte copy). `exe.code_pairs`: addresses built only by `lui rX` + `addiu rX, rX` pairs; strings in
  `exe.MOVE_CODE` may move and the pair is patched (making all 122 movable let pack mode move them all and broke the
  hub warps: keep the list explicit). `glyphs` keeps printf `%s`/`%d` as raw ASCII (地下%s階 drew "B%sF").
  Stacked 1-cell labels (射/界): English rows split with `\n`, a strip per row. `tools/exediff.py` = romdiff of the
  built EXE (pools, pair glyphs, EXE_PATCH, repointed words, MOVE_CODE pairs): clean.
- EVENT (phase 7): names over 6 B are condensed strips; a surname whose unit has no given name splits into both
  records (sister `event.encode_en`); places over 23 B are 11-code strips. Battle unit panel seen ("Houraiji
  Kyouichi" strips, surname first as in the sister).
- Not yet ported (sister `namepairs.asm`): wide unit cards, packed label sets.
- **Name pairs - verified (emulator, 2026-11-28; `tools/namepairs.asm`, port of the sister's).** Entry object
  `[[0x80108410]+0x256CC]` (same layout as the sister: cursor +0x578 0-6, surname +0x4F2 + 2c, given +0x4F9 +
  2(c-3), six-cell +0x52A + 2c). Name screen insert 0x800809FC: char via 0x80082F24 / 0x800834F0 into sp+0x18 (grid
  pages), hook 0x80080BB8; table pages (type +4 = 0) a3 = char, hook 0x80080DC4 (rebuilds a0 cursor, a1 = a2 = obj,
  t0 = t1 = G+0x20000, a3). Six-cell screen 0x80081134: hooks 0x80081274 (grid) / 0x8008134C (table, char at
  [v1]+a0). Glyph lookup 0x8001E948 composes lead >= 0xEB. Codes = the sister's, so its typed names draw here.
  Table + code take the tails of the two largest spare pair-pool runs (`build.NAMEPAIRS`; the pool is 2892/3026 full,
  no run holds all). Seen: "BC DE J / ␣ fk l" in RAM (`tools/debug/namecells.lua`), "ACDE-kun, huh." in dialogue
  (`work/play/np2`). Surname cell 2 never takes a merge (sister rule: once the cursor reaches the given name, the
  next letter starts it), so a surname holds 5 letters, a given name 6, a six-cell field 12.
- **Name order (D1) - verified (disasm + emulator, 2026-11-25).** One caption routine 0x80040B5C (sister 0x80041664)
  builds every "surname　given" header: strcpy(sp+0x10, rec+1), strcat(gp+0x488 = 0x80106D58 "　"), strcat(rec+8),
  then draws it into VRAM. Callers: formation 0x8002DB80, status header 0x8002EA08, unit panel 0x8004D5A0 (battle,
  seen "Kyouichi Houraiji"). `build.NAME_STUB` (23 words in the tail of a spare pair-glyph run; 0x80040BB0.. calls it
  with a0 = rec, a1 = buf, rest nop) writes given, then "　" only if the given is non-empty (~130 units have a surname
  only, which would otherwise start with a space), then surname. Source (armips):
  `addiu sp,-0x20; sw ra/s0/s1; move s0,a0; move s1,a1; move a0,s1; jal 0x800B71C8 (strcpy); addiu a1,s0,8;
  lbu v0,8(s0); move a0,s1; beqz v0,@@sur; addiu a1,gp,0x488; jal 0x800B70A8 (strcat); nop;
  @@sur: move a0,s1; jal 0x800B70A8; addiu a1,s0,1; restore; jr ra`. Split surname-only names
  (`event.encode_en`) put the first word in the given record. Two hero-name joins (strcat hero+1, "　", hero+8 at
  0x80027CA4 / 0x8002B728, after a 名前 label) swap the offsets; a third join reads the card's save header
  (+6 surname, +0xD given, 0x8002BBE0 / 0x8002BC04: the save board's overwrite view), swapped too. Save copies
  (0x8002CA70, 0x8002CD94) untouched. The 名前 / ＬＶ labels keep their trailing blank cell (`exe.encode_en` pads
  any label whose Japanese ends in "　" when the field allows).
- Half-width-kana EXE readings (`kana: true`) and EVENT `*-kana` fields stay Japanese in the marker build.

## Text inventory (`tools/jpinv.py`, SJIS runs with kana; 2026-11-22)

| Where | JP chars | What | Shared with Kenpuuchou? |
|---|---|---|---|
| `DATA2/EX/S27-S34` | 175k | scenario dialogue | new |
| `DATA2/EX2/S35-S36` | 9.3k | spiral-cave and crossover skits | new |
| `DATA2/SYSTEM.ARC` 471 | 11.6k | battle shouts, fixed-width space-padded records | new entry |
| `DATA2/SYSTEM.ARC` 477 | 7.9k | technique descriptions (2 rows, CR) | new entry |
| `DATA2/SYSTEM.ARC` 481 | 7.8k | 修行 challenge battles: title, 【登場】【場所】【制限】【勝利条件】 (u32 offset table) | new |
| `DATA2/SYSTEM.ARC` 496 | 3.5k | cast/staff credits text (u32 offset table) | new |
| `DATA2/SYSTEM.ARC` 80-117 | ~2k | battle quote / combo line lists (as sister 80-116) | mostly |
| `DATA2/SYSTEM.ARC` 478/479 | (14k hits) | image gallery: false hits in pixel data, check | new |
| `DATA2/ITEM.ARC` | 15.9k | item / equipment descriptions | 341/362 entries shared |
| `DATA2/EVENT.ARC` (190 MSCD) | 7.6k | technique names, battle goals, unit names | new (sister has 86) |
| `SLPS_020.15` | 4.1k | menus, save/card messages, technique and item names | rebuild of sister EXE |
| `DATA2/MAP.ARC` | 5.2k | mostly false hits in images | |
| TALK.ARC | - | **absent** on this disc (no schedule chats) | |

## Extraction (phase 4, 2026-11-22) - verified (roundtrip + coverage)

`script/ja/<FILE>.json` (indent 1, UTF-8). Each tool: `extract` writes it, `roundtrip` re-encodes the Japanese and
compares the original bytes. `tests/test_extract.py` (not slow, ~4 s, gates commits): every roundtrip, script/ja equals
a fresh extract, `tools/textcov.py` coverage, and a self-check that coverage catches a dropped extractor.

| File | Tool | Messages | JP chars | Source |
|---|---|---|---|---|
| `S27_1`..`S36_3` (34) | scenario.py | 11,320 | 185k | scenario text entries |
| CHOICE | scenario.py | 581 | 2.9k | flow choice slots (36 bytes) |
| ITEM | item.py | 654 | 18.6k | ITEM.ARC descriptions (flat + sub-archives), CR/CRLF rows |
| EVENT | event.py | 1,285 | 6.8k | EVENT.ARC MSCD, keyed by (field, text). **Ids differ from the sister**: 3 goal, 4 place, 33-37 surname/given/their kana/nickname, 75/76 tech/kana |
| COMBO | system.py | 196 | 2.9k | SYSTEM 82-118 (sister 80-116) |
| SHOUT | system.py | 1,399 | 12.5k | SYSTEM 471, 42-byte space-padded records + CRLF (fixed stride) |
| TECHDESC | system.py | 290 | 8.4k | SYSTEM 477, NUL-separated (314 slots, 24 empty), CR rows |
| TRIAL | system.py | 50 | 10.1k | SYSTEM 481, 修行 screens, u32 offset table, end 0x1A |
| CREDITS | system.py | 7 | 7.1k | SYSTEM 496, staff roll, u32 offset table |
| EXE | exe.py | 1,412 | 9.1k | EXE pools 0x800-0xA000, 0xF0000-; BASE 0x8000F800, GP 0x801068D0 |

- **EVENT field sizes - re-traced (disasm, `tools/debug/codematch.py` vs the sister, 2026-11-22).** Loader pointers
  per id at `[$gp+0x1990]` (+4*id); strcpy 0x800B71C8. Unit record 0x8004CBB0 (sister 0x8004D130): ids 33-37 to +1
  surname, +8 given (7 B), +0xF / +0x18 kana, +0x21 nickname. Technique 0x8004CE48: ids 75/76 to +0 / +0x17 (23 B).
  Place (id 4) 0x8004BFE4 into 0x8010B4C0, **24 B** (a halfword-pair array starts at 0x8010B4D8, read 0x80044278 /
  written 0x8004C8A0; sister buffer 40 B); goal (id 3) kept as a pointer (`$gp+0x19B4`). `event.LIMIT` place = 23.
  Seen in the status screen (warp `status` / `techlist`): 22-letter tech names and 6-letter surname / given fit.
- MSCD headers here are version 3 with 0x5E in the last header word (sister: 2, 0); text records' padding holds stale
  bytes (EVENT entry 0), so `mscd.build(records, like)` keeps the header and reuses unchanged records byte for byte.
- EXE: CRLF rows are on-screen text (装備袋が一杯です！ dialogs; the sister parser dropped any string with LF). A `lui`
  in a branch delay slot serves both paths, so `exe._paths` also scans the branch target (日付が存在しません, ＜攻撃
  inline copies). 並び替え閉じる is reached by an addiu chain from s7 (`exe.EXTRA_REFS`). 256 half-width-kana
  strings (item/technique readings ｾｲｼｭｳﾑﾗﾏｻ, `%1d_ﾏｽ`) are extracted flagged `kana: true`: the sister draws readings
  on the status screen; the marker build shows which appear. 16 strings are inline `char buf[] = "..."` copies
  (`copy`: bytes copied, English must fit inside).
- Not text (waived in `tools/textcov.py`): every TIM / CLUT / CELL / 0MTA / 1MTA entry and containers of only those
  (SYSTEM 478/479 gallery, EX non-script entries, MAP, EFFECT, ADV_SYS 3/5), DUMMY, and the EXE memory-card titles
  `exe.DATA`: 東京魔人学園剣風帖　ファイル？　第？？話　レベル：？？ (Kenpuuchou save-title template, for the
  crossover's card read) and 東京魔人学園剣風帖外伝　システムデータ (this game's system-data title). Both stay byte-exact.
- Graphics text (newspaper, cards, banners) is phase 8 (`graphics.md`).

## Pointers

- Scenario text: none to fix (flow keyed by label, guess above).
- EXE strings: C literal pools + data tables (sister `tools/exe.py`); pools need re-locating here.
- SYSTEM 481/496: u32 LE offset tables at entry start (first offset = table size). 471: fixed-width records.
- MSCD (EVENT): op-5 jump targets, relocatable (sister `mscd.py`).

## Free space - candidates only

- ARC entries can grow (`arc.build` re-lays entries; mkpsxiso rebuilds the disc with new LBAs). The engine loads
  files by name (sister `\DATA\%s.ARC` sprintf), so growth is file-level safe; per-entry RAM buffers are the limit.
- EXE: sister used unused level-2 kanji glyph runs for code and letter pairs (`font.NAME_RUNS`); same plan here.
- Heap room for grown scenario text: unknown (sister measured in its spike).
