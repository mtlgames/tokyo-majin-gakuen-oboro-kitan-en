# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 5. Engine spike and marker build, in progress (marker build boots; dialogue/narration/caption, choice,
  修行 and item widths measured; battle / credits / EXE-menu / EVENT widths still guesses). Last build: `build.py
  --marker` 2026-11-22, SHA-1 bc27c89cf8ff27be4515f2cfc97ac76d5bddc570, 432 pairs, smoke ok. States in work/states/
  predate it (older font in RAM: see docs/skill-gotchas.md).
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
  - Phase 5 so far (2026-11-22): sister insertion ported (`tools/glyphs.py font.py`, `font/latin.txt`,
    `font/reserved.txt`, encoders in scenario/item/event/system/exe, `build.py --marker --qa ID=text`, EXE string
    relocation into spare pool glyphs, caption EXE_PATCH re-found). Font lookup 0x8001E948 verified. Marker build boots
    and shows ids in dialogue, captions, menus. Fixed: code at 0x80018000 parsed as a string (hung boot; POOLS[0] now
    ends 0x6000, EXE.json now 1,411 strings); 【 】 / digit / blank EXE strings kept (tag read 'D0Fuyou ]').
    Width gate: `docs/re/windows.md` (dialogue 20 - (2 + name cells), narration 20, caption 19: measured; JP fits).
    Speakers: 85 shared tags copied from the sister glossary (glossary.md §Speakers). Tests: `tests/test_insert.py`.
    Notes: `docs/re/text.md` §Font, §Insertion.
- **Next:**
  1. Finish the width gate (every **guess** row in `docs/re/windows.md`). DONE 2026-11-22: choices (17 cells fit),
     修行/TRIAL (rows 0-8 16 cells, 9-12 20 cells; `system.TRIAL_PANEL`). Overflow builds:
     `tools/debug/stress_build.py`. Findings for the rest:
     - ITEM: DONE 2026-11-22, 17 cells x 3 rows (`item.ROW_CELLS` 18 -> 17). Shop stock: `tools/debug/poke.lua`
       on bag 8 (GS+0xFEC.., `play.py SESSION --state work/states/shop.sstate --script tools/debug/poke.lua --var
       POKE='"GS+0xfec:1:1;GS+0xfed:1:1;..."' --var POKE_FROM=5 --var POKE_ONCE=1`, then circle, circle, down):
       the top box shows the description (`work/play/shop3`). Game state GS = [0x80108234] (0x138D3C on these states).
     - Battle (warp `battle --state-out`, play.py `work/play/w_battle`): taps ignored, hold ~20 frames. `cross*20`
       opens the technique window (tech name box + two stat cards, no description); `circle*20 x3` targets
       (`work/play/wb2`). l1 r1 l2 r2 start select up triangle in that window show nothing more. TECHDESC / COMBO /
       SHOUT not seen yet. Ruled out: x 0x1C0-0x1EC immediates near 0x80035C60 are draw coordinates, not SYSTEM
       entry ids (SYSTEM 477/496 loaders not found by immediate). Next try: fire a technique (combo lines / shouts play
       on hit), and the party status screen (warp `battle_prep`: circle dismisses 18A8, menu 編成/状態/戻る, right =
       状態; circle there just returned to the list on the warped state, `work/play/bp`).
     - Credits: no roll in S34 (part 5F after 34_2 stays black for 59k frames, `work/qa/long_s34_2`); CREDITS-00/01
       are a cast list per chapter + companies, 02..06 a staff profile table (fav character / song / birthday /
       blood type). Probably needs the real ending (3-C 桜之杜 after all 外伝).
     Then: EXE menus per screen (config, shop, load, records, fortune, oldbldg list, battle prep: marker
     shots from the 2026-11-22 tour in `work/qa/warp_marker1/`), EVENT field sizes (re-trace the strcpy sizes at this
     EXE; sister 0x8004D130 / 0x8004D390 / 0x8004C68C, map with a masked code match like `docs/re/text.md` §Font).
     Check where the `kana` readings and EVENT kana fields draw (kept Japanese now). Then mark phase 5 done.
  2. Phase 6: reuse Kenpuuchou English for shared entries (ITEM 341/362, SYSTEM/BATTLE shared, entry-hash compare);
     add the 47 missing speaker tags to the glossary.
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
