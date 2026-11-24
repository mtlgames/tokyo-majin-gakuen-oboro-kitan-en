# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 7. Insert, fit, check: not started; first finish the phase 6 review fixes below.
- **Phase 6 review (`H:\translation\.harness\reviews\...-phase6.md`) fixes, 2026-11-25:** done: findings 1, 2, 4-9
  (combo names = EVENT English, D12 + `tools/techcheck.py` in check.py; SHOUT-0655 "Crimson Leaves"; reviewer brief:
  voice = Important, read in parts, reports saved; all 26 phase 6 reviewer reports recovered from transcripts
  (`tools/recover_reviews.py`) into `docs/reviews/`, every Minor logged in `docs/polish.md`; !?/dropped-g lint;
  S30_2 recall echoes aligned; D11). Finding 3: the 3,236 never-reviewed reused ids are in `work/tl/r001-r031.pairs.txt`
  (`tools/reusepairs.py`), all reviewed: reports `docs/reviews/r*.review.md`. Applied so far: r019-r029 Importants
  (S28_1/S28_2/S31_1 lines). **Still to apply (Important, from those reports; check fit, re-run techcheck/lint):**
  - r001-r003,r031: COMBO-087-02 + SHOUT-1228 "Kensei!!" -> "Sword Saint!!".
  - r004-r006: EVENT-0042 add "Sword Saint:", 0116 keep 轟雷 ("Thunderclap Whirlwind Ring"), 0320/0324/0327/0289
    romanized -> translated (Flowing Slash, Spiral Slash, Whirl: Triple, Comet Straight Cut; their SHOUTs 0565,
    0564, 0567, 0489 follow), 0430 vs 0501 both "12 Heavenly Generals" -> distinct.
  - r007-r009: EVENT-0787 "Dagon's Underground Temple", 0709 Muma -> "Nightmare", 0680/0686/0697 "X Ward -- Y"
    captions; EXE-80011A28 "Weapons can only be swapped."
  - r010-r013: EXE Jurojin -> Juroujin (80013580, 800135F8), 80012D38 "Ame no Tajikarao", Magami News numbering
    vs ITEM "#16" (pick one), 80013770 "Komaki's Gum", 800151A4 "Can hold N more" number position (verify),
    801077F4 Life vs ITEM "Vitality" (pick one), 80106BD0 "Choir Club", 80107D9C 白衣 "Uniform", 80107A6C 師匠
    "Shishou".
  - r014-r018: ITEM-021-16 "One of the Three Sacred Treasures...", ITEM-021-104 Training Brace/cast + gag,
    ITEM-106/120 Stamina vs menu "End", 7-gods name spellings EXE vs ITEM, 状態不能 Disable vs "all ailments".
  - r022-r024: S28_1-0536/0537 + 0941/0942 "a lot like ... Possession~" (似ている), Maria フフフ "Fufufu" (0617,
    0620, 0671), 0919 "Senpai~ over to you~", 0912 "Senpai~ is calling me~", 0923 add "from the demon realm",
    0951/0956/0957 no "Thou" + 0957 "Tell me what you wish divined...".
  Then log each report's Minors in polish.md (`python -X utf8 tools/polish_minors.py docs/reviews` prints polish lines; take the r* ones),
  tick, commit. Phase 6 itself was done 2026-11-22 (build 125af095b62e4d24c84da4b9293d7d2d9fbe4fea smoke ok). `tools/batches.py stats`: all files complete (scenario 11,320/11,320, CHOICE 581,
  EVENT 779, EXE 1037, TECHDESC 290, ...). Reuse from the sister repo filled 5,225 lines; the rest went through
  work/tl/b001-b104 (`translate-retro-game:translator` + `reviewer` agents; codex exec out of quota until
  2026-11-26). Every batch had a reviewer pass; all Critical/Important findings applied (a few caption items
  shortened to fit 19 cells, recorded in glossary.md "Phase 6 reviews" + rows). `batches.py lint` = 0 errors.
  EXE strings and EVENT names/places are JP-bound fields: full glossary form kept, fit failure = WIDEN note (D4).
  Last build: `build.py` 2026-11-22, all text in: 709 messages left Japanese = EXE 551 + EVENT 158 name/place
  fields only (full list `work/overflow.txt`, written by every build) -> phase 7. work/states/battle_prep.sstate +
  battle.sstate were re-made on a marker/stress build; the rest predate it (older font in RAM:
  docs/skill-gotchas.md); `warp.py all` regenerates them.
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
  - Phase 5 done (2026-11-22): width gate closed. Measured: choices 17 cells, 修行 16/20, ITEM 17x3, TECHDESC 16x2
    (was 17: the 17th cell is under the frame), EVENT tech 22 B / surname, given 6 B (warp scenes `status`,
    `techlist` added). EVENT strcpy sizes re-traced (`tools/debug/codematch.py`): place buffer 24 B here, not the
    sister's 40 (`event.LIMIT` place 39 -> 23). JP-bound (budget = widest Japanese, which the game draws; room past
    it unmeasured): COMBO, SHOUT (42-B record), CREDITS, EXE strings. Kana readings seen (status header, 技一覧, battle
    tech window): blank per D10 in phase 7.
- **Next (phase 6 onward):**
  1. Phase 7 (start here): fit the 709 overflow messages (`work/overflow.txt`): EXE strings that need more rows
     than their slot (exe_str: relocate to the free pair-pool glyph runs / widen windows like the sister's
     exe.PACKED work) and EVENT surname/given (6 B) / place (23 B) fields (D4: engine change, not shorter English).
     Then `romdiff.py` clean, smoke the build.
  2. Phase 7 items from the phase 6 EXE batch (b001/b002): strings that look like several labels joined but are not
     in exe.PACKED (80010CD0, 80013D68, 80013E00, 80013E84, 80013E9C, 80013DE4: translated padded per label like the
     sister's "TeamStatDown"; verify on screen or add to PACKED); 80013EEC digit table + 問 (probably KEEP_JP);
     quiz numbering 801078F4/FC, 80107900/04, 80106D5C (★ dropped); hub-room 【name】 greetings 800106E4-80010C84
     written "[Kyouichi] ..." (check the renderer); 149 WIDEN notes (EXE fields JP-bound).
     Phase 7 items found in phase 5: blank kana readings (D10, EVENT *-kana + EXE `kana`), status header full name
     given-first (sister D27), speaker-tag pad glyph for odd-length names.
  3. Phase 8: TRIAL-03/04/06/10/17/22/40 rows 13+ have blank cells where the game draws button icons; the English
     keeps 2-space gaps that may not sit under the icons: check on screen (warp a 修行 screen). TRIAL cast rows that
     wrap onto a blank row 3 (TRIAL-07/08/15/45/47). Phase 8 checks for JP-bound boxes: SHOUT / COMBO in a real battle (drive one with play.py: move into range
     first; the warped battle's technique cursor reaches enemies but they are out of range, `work/play/f2`), credits.
  Phase 5 notes kept for reference:
     - ITEM: 17 cells x 3 rows (`item.ROW_CELLS`). Shop stock: `tools/debug/poke.lua`
       on bag 8 (GS+0xFEC.., `play.py SESSION --state work/states/shop.sstate --script tools/debug/poke.lua --var
       POKE='"GS+0xfec:1:1;GS+0xfed:1:1;..."' --var POKE_FROM=5 --var POKE_ONCE=1`, then circle, circle, down):
       the top box shows the description (`work/play/shop3`). Game state GS = [0x80108234] (0x138D3C on these states).
     - Battle (warp `battle --state-out`, play.py `work/play/w_battle`): taps ignored, hold ~20 frames. `cross*20`
       opens the technique window (tech name box + two stat cards, no description); `circle*20 x3` targets
       (`work/play/wb2`). l1 r1 l2 r2 start select up triangle in that window show nothing more. TECHDESC shows in
       the status screen instead (warp `techlist`). Ruled out: x 0x1C0-0x1EC immediates near 0x80035C60 are draw
       coordinates, not SYSTEM entry ids.
     - Credits: no roll in S34 (part 5F after 34_2 stays black for 59k frames, `work/qa/long_s34_2`); CREDITS-00/01
       are a cast list per chapter + companies, 02..06 a staff profile table (fav character / song / birthday /
       blood type). Probably needs the real ending (3-C 桜之杜 after all 外伝).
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
