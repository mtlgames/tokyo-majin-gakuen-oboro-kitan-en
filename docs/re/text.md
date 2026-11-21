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

## Font - found by byte match (guess until hooked)

12 x 11 px, 1 bpp, 22 bytes/glyph, in the EXE at the sister's addresses + 0x3358:
non-kanji (SJIS 0x8140-0x84BE) 0x800D3F7C, JIS level 1 0x800D6C84, level 2 0x800E6B54 (glyph runs of the sister font
found verbatim in `SLPS_020.15`). Draw routine and SJIS -> glyph lookup: not yet located here (sister: 0x8002281C /
0x80022478). Confirm by a draw-call hook in phase 5 before the English font is built.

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
