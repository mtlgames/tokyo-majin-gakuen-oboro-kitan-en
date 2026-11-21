# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 4. Extract, not started (phase 3 identity build done 2026-11-22). Last build: build/tmgok_en.bin
  2026-11-22, no changes, SHA-1 7573423e91e91bcc39e2d5a9b1f79433a9f0651c (= original), smoke ok (title).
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
- **Next:**
  1. Phase 4 extract to `script/` JSON: scenario scripts (34, `tools/scenario.py`), MSCD message sets
     (`tools/mscd.py`), EXE strings (sister `tools/exe.py` / `jpinv.py`; addresses re-found, font at sister+0x3358),
     plus the sister's other text kinds (event.py, item.py, talk.py, tm.py: check which apply). Roundtrip test over
     every block + coverage of text ranges. Reuse Kenpuuchou English for shared entries (entry-hash compare, phase 1).
  2. Then phase 5 marker build + width gate.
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
