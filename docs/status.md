# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, not started (phase 4 extract done 2026-11-22). Last build:
  build/tmgok_en.bin 2026-11-22, no changes, SHA-1 7573423e91e91bcc39e2d5a9b1f79433a9f0651c (= original), smoke ok.
- **Done:**
  - Step 0: PCSX-Redux nightly + SCPH-5500, mkpsxiso 2.30, armips 0.11.0 in tools/; guard hook proven; pre-commit
    rejects failing tests; original disc smoke-boots (`work/qa/boot1`); scripted input + Lua log verified.
  - Phase 1 (2026-11-22): **same engine as the sister repo `H:\translation\tokyo-majin-gakuen-kenpuuchou-psx`** (PS1
    Kenpuuchou, phase 6, full English): its tools copied (arc, scenario, jpinv, mscd, tim) and verified here.
    ARC roundtrip 121/122, scenario roundtrip 34/34 (`tests/test_disc.py`, `tools/check.py --slow`); 11,320
    messages / 185k JP chars / 581 choice hits (376 in S36 = quiz answers, real). Entry-hash compare: most of
    BATTLE/ITEM/SYSTEM/MAP and all of ADV_SYS/S_SYS shared with Kenpuuchou (reuse its English + redrawn pictures).
    EXE is a rebuild: font found at sister + 0x3358, other addresses must be re-found. Graphics survey complete
    (`docs/re/graphics.md`). Notes: `docs/re/{prior-work,disc,text,graphics}.md`.
  - Phase 2 (2026-11-22): `tools/debug/warp.py` + `warp.lua` + `scenes.tsv` (66 scenes): cold boot with a fresh blank
    card -> hub -> 講堂 観る, with the hub dispatcher patched in RAM to run any action (no `--debugger`). Covers
    title, hub, all 8 rooms + config, every scenario part S27_1-S36_3 (chapter starts enter as in game), part end
    -> save board with chapter card, ending (完 card), gallery, CG grid, newspaper, sound, fortune, shop, old
    building, spiral cave, battle, load screens, the three title-idle movies (MAJINKOU/TOMA2/TOMA1 via system-data
    unlock flags). Each run asserts a RAM line (part/mode/room/movie) in its log; `warp.py all` regenerates
    `work/states/<scene>.sstate`. `tools/debug/save.py` edits system data (`BISLPS-02015_S`, XOR + sum check bytes);
    `tests/test_debug.py` (slow) saves in game, edits, and proves the edit loads and a bad check byte is refused.
    Notes: `docs/re/debug.md`, `tools/debug/save_layout.md`.
  - Phase 3 (2026-11-22): `build.py` (root; sister `tools/build.py` cut to one disc): unpack once, `changes()` ->
    build/files/<path>, layout redirect, mkpsxiso. `--identity` asserts the original SHA-1 (~10 s).
    `tests/test_identity.py` (slow): identity build, layout redirect (+ unknown path refused), redirected copies of
    EXE/SYSTEM.CNF/S27_1.ARC still identical. Files are loaded by path, so they may grow (`docs/re/disc.md`).
    Smoke needs `--frames 10000` (boot.txt ends inside the unskippable logos; AGENTS.md updated).
  - Phase 4 (2026-11-22): `script/ja/` 18 files besides the 34 scenarios: scenario 11,320 + CHOICE 581, ITEM 654,
    EVENT 1,285, COMBO 196, SHOUT 1,399, TECHDESC 290, TRIAL 50, CREDITS 7, EXE 1,412 (256 half-kana readings flagged
    `kana`). Tools `item.py event.py system.py exe.py` (ported from the sister, re-found: MSCD v3 header + stale padding,
    EVENT field ids 33-37/75/76, EXE GP 0x801068D0, CRLF dialogs, delay-slot lui). `tools/textcov.py`: every kana run
    on the disc is extracted or waived (images, DUMMY, 2 memory-card titles). `tests/test_extract.py` gates commits.
    Table + notes: `docs/re/text.md` §Extraction. TALK/tm.py/talk.py don't apply (no TALK.ARC).
- **Next:**
  1. Phase 5 marker build + width gate. Port the sister's insertion (glyphs.py letter pairs on borrowed level-2 kanji,
     font.py, build.py EXE_PATCH, scenario/item/event/combo encode_en) one kind at a time; re-find the EXE draw routine
     and SJIS->glyph lookup (sister 0x8002281C / 0x80022478) and the sister's EXE tables (PACKED, PADDED, KEEP_JP,
     SPEAKERS, FIELDS: sister exe.py top) at this EXE's addresses. New here: SHOUT/TECHDESC/TRIAL/CREDITS widths, the
     `kana` readings (drawn? marker build shows), EVENT field sizes (re-trace the strcpy sizes).
  2. Reuse Kenpuuchou English for shared entries (ITEM 341/362 entries, SYSTEM/BATTLE shared, entry-hash compare).
- **Open bugs:** none.
- **Debug-tool gaps (phase 8):** game over not reached: the spiral-cave battle (scene `battle`) ignores mashed
  circle/start/triangle/square, so drive a battle with `play.py` or find the party HP in RAM. Unmapped: the
  `BISLPS-02015_D` save (fixture with one: `work/saves/with_D.mcd`) and the gallery / story unlock flags in system data
  0x0C-0x11F (all 0xFF loads fine). 3-C 桜之杜 and 剣風帖ロード need a Kenpuuchou save (`BISLPS-01432_NN`); the warp
  reaches S34 without one. Mode 13 untested (black when entered from the hub).
- **Waiting on the user:**
  - (non-blocking) TOMA1/TOMA2.STR trailers have Japanese baked into the video (narration, captions, credits);
    MAJINKOU.STR (title idle, also on Kenpuuchou) has character-name captions. Default: try English re-encodes
    (jPSXdec frame replace) in the graphics phase, keep logos per D5; fall back to leaving them if impractical.
  - (non-blocking) Battle-map signs: default translate the two legible banners (boxing gym, construction site),
    leave ambient shop signs and graffiti as the sister/NDS repos did.
