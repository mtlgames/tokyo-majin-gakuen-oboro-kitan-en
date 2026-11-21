# Prior work

- **No English patch exists** for Oboro Kitan (PS1) or for the NDS remake Kenpuuchou as of 2026-11-22 (web search;
  a Korean NDS patch exists: github.com/aabb0423/TokyoMajinGakuen_Korean).
- **Sister repos by the same owner (the real reference):**
  - `H:\translation\tokyo-majin-gakuen-kenpuuchou-psx` = PS1 Kenpuuchou (SLPS-01432/01433), **same engine**. Phase 6
    nearly done: all 47k scenario lines in English, EXE UI, items, techniques, MSCD text, graphics redrawn. Its
    `docs/re/*.md`, `tools/*.py` (arc, scenario, mscd, talk, event, item, exe, glyphs, font, bgtext, build,
    namepairs.asm), `glossary.md` and `docs/decisions.md` carry over. Oboro Kitan is the fan disc that continues its
    chapter numbering (scenarios S27-S36 here; S01-S26 there).
  - `H:\translation\tokyo-majin-gakuen-kenpuuchou` = NDS remake, which also contains Oboro Kitan's episodes
    (Japanese script in `script/ja`, English only for s002/s004 + UI). Use for cross-checking lines and names.
  - rom/overrides.md: "content included in tokyo-majin-gakuen-kenpuuchou which is the nds version. can use their
    translation as reference" (D8).
- **Shared data (verified 2026-11-22, `entcmp` by SHA-1 of each ARC entry):** ADV_SYS, S_SYS, SE all identical to
  Kenpuuchou; BATTLE 317/336, ITEM 341/362, SYSTEM 439/504, MAP 154/264 entries identical. Identical entries reuse the
  sister project's English (and redrawn pictures) directly, keyed by entry hash. New: EFFECT (162 1MTA), EVENT (190
  MSCD), UNIT (139 0MTA), 65 SYSTEM entries, the scenario ARCs.
- **EXE:** `SLPS_020.15` (0xF8000 text at 0x80010000) is a rebuild of `SLPS_014.32` (0xF5000): only ~3% of 32-byte
  blocks identical, so code addresses differ; the 12x11 font sits at +0x3358 from the sister's addresses (below).
  Every sister address needs re-finding here (pattern search on the sister's code bytes, or Ghidra).
