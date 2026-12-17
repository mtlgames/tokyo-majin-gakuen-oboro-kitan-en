# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 9. Release published (v1.0 GitHub release on the private repo, 2026-12-17; zip rebuilt with play-guide.md + unlock_all.mcd, sha1 5e851066).
- **2026-12-14 v1.0 release gate re-passed on 6d02b61** (`work/qa/release_r10.log`): after the D21/D22/D23 sweeps,
  NDS/PS1 carries (S28_1-1125/S33_1-0370 "live strong lives", S34_2-1323 "Heroes of justice") and story round 14.
  Cover 11909/11909 (w17/w18 on s27_1 s29_2 s30_2), tour fails=0, VQA 143/143, patch 48.6 MB carries 53.3 MB.
  Zip sha1 3373a97d. Not published, not pushed. patchaudit needs the local skill fix (CHUNK + <= 2-value fill blocks).
- **2026-12-14 v1.0 release gate passed** (`work/qa/release_r9.log`): text cover 11909/11909 (cover runs w10-w12:
  `--walk --per 300` plus `--mash "r1+circle,down"` on the 7 parts whose offsets moved), tour 69/69, VQA 143/143,
  story gate (D20 delta) ok, boxes 0. Patch 48.6 MB, carries 53.3 MB (limit 54); patchaudit ok only with the
  skill's `CHUNK = 2352 * 2048 * 4` fix (a `1 << 24` chunk misaligns 2352-byte blocks: false "6.4 MB verbatim").
  Zip `release/Tokyo_Majin_Gakuen_Oboro_Kitan_EN_v1.0.zip` sha1 37702d60. Not published. NDS polish-4 lines: none
  apply here (one そうね match, other scene).
- **2026-12-13 D19 newspaper names sideways** (build 36919292): bgtext `angle` 90/270 = laid out along the column,
  turned, ink centred across it (own canvas, so a column split over two TIMs works). 15 mastheads "MAGAMI/NEWS" and
  the headlines HOURAIJI RUNS RIOT, HOURAIJI'S BIG BLUNDER, SAKURAI TAKES THE WIN, MAGAMI ACADEMY COLLAPSES run
  unbroken down their columns (2 lines, size 32-38); the 30-px sub-column "MON-/STER/IN/AOYA-/MA/CEME-/TERY!?"
  is now sideways "AOYAMA / MONSTER!?" (size 15; "cemetery" dropped to fit, the article names it). Other headlines
  keep stacked hyphenation (common words). Full tour re-run on this build; carry 53.3 MB.
- **2026-12-13 VQA round on cd7929b7: the 19 flagged sheets fixed** (build e9cc20e9): (1) S30_1-0009 reworded to 2
  rows ("...were hit too..."). (2) Speaker tags: an odd-length name ends in a `glyphs.tag_end()` cell (last letter +
  2-px 】, HALF_LEAD code taken from the pool's short runs so namepairs.asm still fits) and `build.TAG_END` (tag
  writer 0x80070E68) skips the engine's 】 cell after one; row 2 hangs one cell left, wrap width unchanged (same
  pairs). Name variables / typed names keep the half cell (polish.md). (3) Room greetings (`exe.GREET`): 【 】 font
  glyphs + `glyphs.tag`, text wrapped beside the tag, row 2 indented under it; 80010724 / 80010A28 reworded to fit
  2 rows. (4) Save card header: drawn by a 2/3-width converter (0x8001E488: 3 px -> 2, (p0|p1), p2), so Latin letters
  get 3 px; the 名前 label now uses its own 3-px letters (`glyphs.micro`, `exe.MICRO`); "Tatsuma" T is right now (the
  strip's T was the Γ), m and the condensed "tsu" cell stay crushed (3 px a letter is the converter's limit).
  (5) Name entry: 取消 "Cancel" condensed into its 2 blitted cells (`exe.CENTRE`); the hero's default given name
  splits at letters, Ta|tsu|ma (`event.HERO`), no letter cut by the boxed cells. (6) MAJINKOU.TSV: 007 starts at
  293 (typing began before the scan's start), new 011a 【京一】ん・・・？/よォ、転校生 (424-453, "Hm...? / Hey, new guy.",
  sister S01_1-0238) with 011 from 454, new 089a (Maizono, 2896-2903, sister S16_1-0842); a scan for subtitle-band
  ink outside every row found only these. Patch carry 53.4 MB (was 53.3; limit 54; xdelta 48.6 MB;
  sector-aligned patchaudit copy: no original data). (7) Newspaper: body box 13 top 79 -> 78 (row 78
  between the headline and body boxes kept JP pixels). Not changed: Old School menu labels centred (the 2026-11-28
  room-menu centring is deliberate), choice pair spacing "Yu an ge" (pair encoding). Tour re-run on e9cc20e9 (69 scenes
  ok, previous tour in work/qa/archive/tour-cd7929b7), all 143 sheets changed: VQA todo
  `work/qa/chunks/chunk_8cc1dee28a80_000..004.txt`. Story re-review needed for S30_1-0009 and the two greetings.
- **2026-12-04 gaiden unlock / save research:** the content rooms' Kenpuuchou-save gates are documented
  (Japanese guide + EXE: 3-C needs chapter >= 23, 旧校舎 >= 2, 生物室/オカルト研 any save; 第零話 needs final-chapter
  data, 疵 needs Christmas-with-Maria data) and `tools/debug/unlock_card.py` builds `work/saves/unlock_all.mcd`
  (final-chapter `BISLPS-01432_00` + `_S` + Oboro system data with the 3 movies). Verified in the emulator: 3-C plays
  S34_1, 生物室 dispatches 0x48 and plays S27_1, 疵 (0x5A) plays, 旧校舎 and オカルト研 open. Details
  `docs/re/saves.md`. Use `tokyo-majin-gakuen-kenpuuchou-psx/work/qa/gfx2/26_1` for the save: `portraits/save26`
  loads as chapter 25 and the episodes never dispatch. Player guide: `docs/play-guide.md` (rooms, menus, step by
  step, troubleshooting).
- **2026-11-29 v1.0 zip rebuilt** at HEAD df396bd (D15 + room menus): build 7777e0c9, zip 2977da79. S28 story
  re-review r4 ok (D15 lines); VQA waived (graphics hotfix, owner). Cover 11906/11906 after s28_1 v1+w8 re-runs:
  after a re-run, run `tools/debug/scriptcover.py work/qa/cover --tree build/files` before textcover (POS -> TEXT).
- **2026-11-29 old shoulder correction (df396bd):** the initial shift fill below cut into Daigo's jacket
  where the baked `る` crosses its edge. Old alone now supplies an explicit foreground outline / ink mask /
  jacket donor offset (+16, -6). `inpaint._restore_foreground` restores intact mask-padding pixels exactly,
  then blends clean jacket gradients over the actual glyph, using only portrait boundary colors.
  The 155 changed final pixels are confined to x=79..95, y=101..114; everything outside that outline matches
  the previous shift result. Original portrait pixels outside the ink repair match exactly with consistent
  PS1 RGB decoding. Bio (owner-approved), hall/kyudo/music/staff/map_day hashes all unchanged.
  Refreshed `work/qa/room-fill-shift2/old-{comparison,background-comparison,final-frame,final-zoom}.png`;
  `old-shoulder-comparison.png` = original | bad shift | corrected, 4x. Prior stages in `pre-shoulder/`.
  Build **7777e0c9f2e9457e19521139a46ed68be09c0199** (2026-11-29 00:49:26 local); room_old cold warp + smoke
  passed. Check: **34 passed**, 11 slow tests deselected, techcheck 0 mismatches; new portrait-overlap regression
  test demonstrated failure before the fix. Independent shoulder review: **1 ok, 0 issues**,
  `work/qa/room-fill-shift2/shoulder-verdict.tsv`. No commit; docs/decisions.md untouched.
- **2026-11-29 bio / old structural fill (uncommitted):** both rooms now opt into the existing `fill: shift`.
  Biology uses three window/cabinet bands, shallow perspective slopes and a 49px window-period preference;
  old uses six roof/facade bands with steeper slopes and left-side donors. Original-stage comparison confirms
  old's thin horizontal streaks were patch-fill artifacts. Those streaks and bio's light Load rectangle are gone.
  Only `script/bgtext.json` settings changed; shared fill code, portraits and label positions are untouched.
  `work/qa/room-fill-shift2/{before,stages}/hashes.json` confirms hall/kyudo/music/staff/map_day byte-identical.
  Original JP | patch | shift 4x triptychs: `work/qa/room-fill-shift2/{bio,old}-comparison.png`; background-only
  versions: `{bio,old}-background-comparison.png`; cold-boot captures/zooms: `{bio,old}-final-{frame,zoom}.png`.
  Build **1ed1f29a968ac426769a06b79e1cec7967ec9a95** (2026-11-29 00:40:32 local); both room warps and smoke passed.
  Check: 33 passed, 11 slow tests deselected, techcheck 0 mismatches. Initial visual QA reported
  **2 ok, 0 issues**, `work/qa/room-fill-shift2/verdicts.tsv`, but missed the shoulder regression corrected above.
  Full-game tour not repeated.
  No commit; docs/decisions.md untouched. Published release zip remains stale.
- **2026-11-29 hall / kyudo structural fill (uncommitted):** owner rejected hall's previous smooth smear;
  both rooms now opt into `fill: shift` in bgtext.json. `inpaint.shift_fill` transfers original texture by
  connected mask fragment / scene band, using ring SSD, bounded horizontal shifts, perspective slope and a
  17px seat-period preference. Narrow fragments split when no clean donor fits. Whole donor gradient stencils
  exclude every hole and portrait; a Poisson solve matches colors while retaining the transferred texture.
  Hall: seats / pale band / wooden wall; kyudo: sloping eave / small sky strips / teal net. `mask_pad: 1` plus
  inpaint's 2px dilation covers the outlined glyphs' blur/shadow while preserving more intervening photo.
  Existing black CLUT entries remain eligible; matching original/donor black is pinned against Poisson tint.
  `tools/debug/roomfill.py OUT [ROOM..]` now also writes effective-mask overlays and donor JSON traces;
  `--shift-config FILE` accepts draft room options without changing the main spec. All bio/music/old/staff/map_day
  background hashes match `work/qa/room-fill-after/stages/hashes.json` exactly.
  4x triptychs (original JP | previous smooth | shift): `work/qa/room-fill-shift/{hall,kyudo}-comparison.png`;
  `{hall,kyudo}-background-comparison.png` shows fills without English. Stages, masks and donor traces are in
  `work/qa/room-fill-shift/stages/`. Previous smooth artifacts remain in `work/qa/room-fill-after/`.
  Normal build **bd5d5fb8f25e190051e2f813e7210be8345d58c1** (`build/tmgok_en.bin/.cue`); check: 33 passed,
  11 slow tests deselected, techcheck 0 mismatches. Hall/kyudo cold-boot warps and smoke passed; full frames
  in `work/qa/warp/room_{hall,kyudo}/f013200.png`, copied with 4x zooms to `work/qa/room-fill-shift/`.
  Controller + independent visual QA: seat shapes/gaps restored, pale band/wall level, eave slope continuous,
  sky/net texture retained, no obvious JP shadows or block seams. Verdicts **2 ok, 0 issues** in
  `work/qa/room-fill-shift/verdicts.tsv`.
  No separate build files, no commit, docs/decisions.md untouched; published release zip remains stale.
- **2026-11-28 room menu font:** label sprites (`"spaced": true` in bgtext.json) drawn in Narrow Regular, letters
  placed by ink 1 px apart + 1 px embolden (`spaced()`, as portrait cards): bold TTF glued r/t and gave uneven stems.
  Blossom Grove px 11 to fit 82 px. Build 03e7b916, warp occult/old checked, check ok.
- **2026-11-28 room menu centring:** label sprites' English shifted via `text_box` (bgtext.json) so each room's
  options share one centre (sprite `at` + ink centre, ±0.5 px). The 戻る sprite in kyudo/old/staff is one shared
  pixel set (pixel-keyed patches), so it is the anchor there. 3-C has no `at` (not tuned, ~1 px off). Build 9167713a,
  warp 7 rooms checked, check ok.
- **2026-11-28 room labels:** baked JP under the hub map + 6 room menus (bio/hall/music/kyudo/old/staff) now erased
  by patch inpainting (`tools/inpaint.py`, written by Codex; `bgtext.fill`), not diffusion (blurry blobs). Portraits
  + map logo kept out of donors by per-room `forbid` polygons (bgtext.json rooms). Results cached in `work/inpaint/`
  (first build ~2 min, map ~54 s). Warp hub + 6 rooms checked, build 1636f481 (deterministic), check ok. v1.0 zip stale.
- **2026-11-28 post-release (D14):** cleaner fonts on boot notice (7 arts), Press Start (clear of yin-yang), title
  reading strip. Title checked in emulator (`work/qa/title/final.png`); notice via bgtext sheet only. Rebuilt: build sha1
  92d426d9, smoke ok; hung PCSX PID 26340 killed. **v1.0 zip is now stale**: `tools/release.py` if the owner wants it.
- **Phase 9 (worker 21, 2026-11-28): release zip built.** `release/Tokyo_Majin_Gakuen_Oboro_Kitan_EN_v1.0.zip`
  (sha1 e45952466461164d2ce225811bf766c8754c2238; xdelta 50,376,501 B, re-applied to the original = build
  **01670b700f589580b1dcd9b2d9796a940b35fb39**, patched CRC32 E2D68A5F). Gates: check, smoke, jp, gate (tour r10 143/143
  + story 10/10), cover **11906/11906** 0 waived, boxes 0, polish 0 open, readme. Cover: the story pass moved script
  offsets, so worker 20's w8 re-ran 9 parts and w9 (`coverrun.py --walk`, --per 300; S35/S36 --per 520) the other 12
  edited parts on this build. **Build step not re-run by release.py**: a hung PCSX-Redux from w8 (s28_1, 0 CPU) held
  build/tmgok_en.bin open and auto mode refused to kill it; instead build.py's own output (build/files + xml from HEAD)
  was mkpsxiso'd to build/verify.bin = same SHA-1 01670b70 (deleted). If PID 26340 still runs, kill it before the next
  build. Not done: `gh release create` (owner only).
- **Phase 9 (worker 20, 2026-11-28): story pass done.** `tools/story.py` writes `work/qa/story/chapters/S27..S36.txt`
  (one per episode, `## part` headers); `tools/story_review.py CH.. --round N` runs `review_agent.py codex` per
  chapter with docs/story-reviewer-brief.md (settled calls listed there), reports `work/qa/story/reports/CH.rN.md`,
  `--verdicts` writes `verdicts/CH.rN.tsv` (ok after an issue = fixed). 4 rounds: ~50 Critical/Important lines fixed
  (Maria's "not as your teacher", Higa's slang, Alan's "ze", lynching -> gang beating, puns...), Minors in polish.md
  (all ticked). `qa_gate.py check work/qa/story/...` = 10/10. Build **01670b70** (text final). New: `tools/release.py`
  (check, build, smoke, jp, gate, cover, boxes, polish, readme, patch, zip; `--steps`), `tools/jp_build.py`
  (leftover JP inside extracted text, 0 on the build), `tools/vqa_review.py` (visual-QA chunks via codex with
  images), README filled, `docs/release-readme.txt` (zip README template, hashes filled by release.py).
- **Any text edit after v1.0** re-runs `tools/release.py` (all steps; text edits shift script offsets, so re-run
  `coverrun.py --walk` for the edited parts first). Building needs Java 8+ and jPSXdec (`tools/jpsxdec/`, AGENTS.md); the first build after a clone re-encodes
  MAJINKOU.STR (~4 min, cached in work/str_en).
- **Phase 9 (worker 19, 2026-11-28): polish.md settled, 0 open lines** (481 ticked: fixed or `waived: reason`).
  ~140 English fixes merged via `batches.py check/merge` (work/tl/pol1-7; S27-S34 dialogue, SHOUT/COMBO, EVENT/EXE
  names, ITEM descs, CREDITS-04 row). Build **7dedc9cf6afaed9909a6c1ae9c5eb3f9aa1c63ca** (check.py ok, techcheck 0;
  not smoke-tested or toured yet). **Pair-code budget:** the font has 2847 full pair codes; HEAD used 2823, the
  fixes needed 2885, so 10 EXE/EVENT renames were reverted (now 2835/2847). Check any new English with
  `tools/paircount.py` (`--top N` = ids holding the most single-use pairs; condensed-strip labels cost most).
  New helpers: `polish_dump.py` (open lines + JP/EN), `polish_bare.py` (bare numbers -> ids), `polish_tick.py`
  (decisions TSV -> ticks; re-tick supported), `paircount.py`, `en_at.py` (English at a git rev, to revert).
- **Phase 8 last (worker 18, 2026-11-28):** **MAJINKOU.STR in English** (D13): `tools/strsub.py` decodes the epilogue
  montage (jPSXdec), times the 27 name captions / 81 typed subtitles / credit cards (`script/str/MAJINKOU.tsv`, hand-
  fixed rects, JP transcribed + English; most lines are Kenpuuchou first-meeting lines found verbatim in the sister
  repo's script, English reused with this glossary's names), renders English (typed at the JP pace, fades with the
  portrait, names slide in) and re-encodes 3405 frames with whole-frame `<replace>` (qscale 1-3; partial-replace
  halved contrast). build.py includes it (stamp-cached). Build **f2c4ff156de850e4f5bfd4e30297b360b626f2da** (check.py
  ok). Played in game start to end via `warp.py movie_majinkou --frames 29000` (`work/qa/strmovie`): English captions
  and credits, no stall. **TOMA1/TOMA2 left Japanese** (D13, promo trailers). New test
  `tests/test_tools.py::test_str_*` (captions fit the screen). Known cosmetic: on a name's slide-in frames (~6 per
  name) the stroke removal smudges the portrait edge; names that overlap the portrait edge leave a faint dark notch.
- **Phase 8 (worker 17, 2026-11-28):** build **c08c8f910b5dd651c2b68156fbbbce768934ab5d** (check.py ok, boxes.py
  0 problems, tour re-run on it + `qa_gate.py init --build`). **Left in phase 8: only the STR videos** (status "Waiting
  on the user" default: try English re-encodes with jPSXdec frame replace (Java 8 + ffmpeg on PATH, `tools/strframes.py`
  decodes), MAJINKOU.STR first (the S34_2 epilogue: name captions + subtitles), then TOMA1/TOMA2 trailers; fall back to
  leaving them, recorded in docs/decisions.md, if impractical). Then phase 9.
  Done this session: **tour + verdicts** (11 new/changed sheets: codex via `review_agent.py codex` (the default
  `codex:gpt-5.5:high` spec fails on this account) -> `work/qa/verdicts/r9_c0.tsv`; its 3 name_entry issues = 難しい漢字
  in the kana reading grid, exe.KEEP_JP, ruled ok in `r9_recheck.tsv` + added to the brief's standing non-bugs).
  **Victory poem seen clean** (`docs/boxes/victory_poem.png`; HP = char record +0x18E, dead = +0x5A 0;
  `tools/debug/enemyhp.lua` + `tools/routes/victory.txt`, docs/re/debug.md "Victory"). **Item stress done**
  (`work/qa/stress_items/sheet.png`, judged ok by me: Seven-Branched Sword / Ototachibana Uniform / Five Dragons
  Talisman / South-Pointing Chariot (22) fit every list, detail and equipped slot; equip list = GS+0x13C8, item id =
  type*20 + index-1, docs/re/debug.md "Equip list"). Fixed from it: "□× closes the details" (× covered "cl": wrap()
  dropped leading spaces; `exe.LEAD`), shop sell header "[Mar 0/Own" (0x80107D28 = two gp words of -1 + 装備 at
  0x80107D30: the extractor merged them, "Gear" overwrote the gp words; `exe.parse` now rejects 0xFF, id renamed
  EXE-80107D30 "Equip", 2-cell strip), striped stale cells after "Can 0 hold more." / "Limited stock." / "owned."
  (`exe.PAD`), item header "<Ally>Effec[icon]" (`exe.LEAD` + 4 blank cells: "<Ally>  [icon] Effect 30" like JP).
  Polish added: condensed M/N/m read as H/H/w ("Honey", "Hone", "Suw"), "Defeat 7 5 more foes." wide digits.
- **Phase 8 (worker 16, 2026-11-28):** build e5a57c5a (unchanged; check.py ok). **`boxes.py` = 0 problems**
  (`boxtext.py` then `boxes.py work/boxes_text.tsv docs/boxes.tsv`): combo + credits shots taken.
  **COMBO RE'd** (docs/re/debug.md "Combo"): 方陣技 = members on the 4 orthogonal tiles of one *enemy*; command menu
  then shows "Combo". `tools/debug/units.lua` (dump/move units) from `work/play/sp3/0017.sstate` -> Mystic Bloom
  Formation cut-in (`docs/boxes/combo_085.png`), char-id poke -> COMBO-086-02 42 letters centred x 33-285
  (`docs/boxes/combo.png`). State `work/states/combo_menu.sstate`. Speaker tag "[Takamiz.]" = glossary's flagged short
  form (EVENT 6-byte record), not a bug.
  **CREDITS reached**: ~3 min idle on the hub rolls them (0x80022978 idle counter); new scene `credits` in scenes.tsv
  (25500 frames, text from ~f24900). Clean on a cold boot (`docs/boxes/credits_06.png`); `tools/debug/setreg.lua`
  forces the profile chunk (CREDITS-04 row 11, 40 letters, x 40-280: `docs/boxes/credits.png`). **Stale-state trap:**
  a state made on an older build draws credits garbled (RAM font = that build's pair glyphs): `hub.sstate` re-made.
  **Money = GS+4** (u32): poke 99,999,999 -> shop "Money ¥ 99,999,999" fits (`work/qa/shopmoney`). Item table
  0x800FA208 (484 x 20 B, name ptr +4; longest bag-able names ids 14, 7, 9, 60, 162...). Bag poke + money:
  `work/states/stress_items.sstate` (shop, Buy mode). **Not done:** item-list sheets: square/hold did not switch the
  shop to Sell (hint "◻ Sell Buy"; "Nothing to buy!" pops when stock is empty); try the unit's Item menu in battle or
  status, or find the toggle button. GS+0xEAC bag poke showed Hiyuu's panel unchanged: check the unit order.
  New helpers: `tools/debug/{units,setreg,hit,arcreads}.lua`, `immjal.py`, `callargs.py`; `warp.py --debugger`
  (interpreter for exec hooks). Kanji tile sets 1381-1384 (stone 京 魔 獣 行 ... title kanji): not in any reachable
  scene (tour, textcover, menus); treat as unused unless a tour sheet shows them (graphics.md).
  **Left in phase 8:** item-list stress sheets; re-run the stale tour (`warp.py all --cue build/tmgok_en.cue --out
  work/qa/tour`, now incl. `credits`), `qa_gate.py init --build build/tmgok_en.bin`, verdicts for changed sheets (own
  fresh read-only pass or `codex exec`); victory poem look (win a battle: combo_menu state + Combo may kill); STR
  videos (non-blocking default). Polish noted: shop "Money" label is a condensed strip whose M reads as H.
- **Phase 8 (worker 15, 2026-11-28):** build e5a57c5a (unchanged). **SHOUT shot done**: the sound room's Lines
  row draws SHOUT records (battles show no shout text, voice only); `tools/routes/shout.txt` from a fresh
  `sound.sstate` shows SHOUT-0064 (42 letters, the widest) inside the panel -> `docs/boxes/shout.png`. `boxes.py` now
  misses only **combo, credits**. Game over is the battle's "Limit: 1 turn" goal (Kyouichi lives at 42 HP): turn
  counter **GS+0x42E**, pinned with poke.lua the battle goes on (docs/re/debug.md). Re-made on this build:
  `work/states/{sound,battle,spiral}.sstate` (the old spiral state drew the stale "Move|||" cells).
  **COMBO not reached:** spiral Q9 (Takamizawa/Fujisaki/Fuyou = COMBO-085's cast) put adjacent, still no 方陣技 command
  (`work/play/sp3`). Next try: RE the command-menu builder for the 方陣技 condition (方陣技 strings EXE-80106C44 /
  80106D0C, pointed to from menu tables 0x800F9860/986C and 0x800F9940; combo-name pointer table 0x800F9180-0x800F9248,
  51 names, reader not found by immediate), or a Kenpuuchou guide's formation shapes. **Credits** (SYSTEM 496, a cast/staff roll with profile
  columns): reader not found; needs the true ending or the EXE reader of entry 496.
  **Tour stale:** `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts` = 135/135 ok but STALE (tour ran on
  1e6c11c9): re-run the tour (`warp.py all --cue build/tmgok_en.cue --out work/qa/tour`), `init --build`, verdicts.
- **Phase 8 (worker 14, 2026-11-28):** build **e5a57c5a1a2b26cac5332b5cc432a29e3ec44463** (check.py ok,
  smoke ok). **Textcover done: `textcover.py work/qa/cover work/qa/cover/strings_scn.tsv` = 11882/11882, 0 waived,
  exit 0** (scenario messages only; tables have no read log: per-group shots). Walk runs need ~5x frames
  (`coverrun.py --walk --per 520` for S35/S36: w5, w6). `textwalk.lua` fixed: it kept the text's last `>` even when
  `_`-ended blocks follow it (S27_2's Narutaki emotion-input responses), now it keeps the true last block end (w7).
  Recompute: `scriptcover.py work/qa/cover --tree build/files`, then textcover (scenario text unchanged since
  c4fb9a5, so the runs stay valid until a scenario edit).
  **Game over reached and fixed** (was a debug-tool gap): `tools/routes/gameover.txt` from
  `work/states/battle.sstate` (re-made on this build: EXE strings live in the state's RAM, so a state from an old
  build shows old prompts; End Turn, the enemies kill Kyouichi). The English poem (bgtext SYSTEM.ARC@0x85800) ran
  under the shrunken battle view and the Retry box: title/reading now in x 192-318, verse beside the box in x
  230-318 and below it from 192 (seen clean, `work/qa/gameover_en/final.png`). The Retry box is sized by its
  string's cells, and its frame covered the "?" of "Try again?": `exe.CENTRE` 0x80011E54 = 8 cells (JP width).
  Victory poem (@0x7c000, same layout, not seen yet: no victory reached) moved to x 192/204-318 the same way:
  check it when a battle is won.
  **Battle notes:** in the technique window left/right cycle techniques (Sword Palm: Hakkei has a wider red range);
  enemies sit up-right, out of every range seen; firing at an empty tile does nothing. System menu: after Wait,
  cross then up then circle (Unit List / End Turn / Rally / Config / Retry / Goals / Give Up). Enemy cut-ins show
  only the technique name bar ("Body Slam"), no SHOUT. Still no shot for shout, combo, credits.
  **Stress saves:** names done (`tools/debug/stressnames.lua`: typed names + hero record AAAAA/AAAAAA; sheets
  `work/qa/stress`, battle_prep blank line before "must take part." is the Japanese too); 5-letter given name gap
  "AAAAA -kun" in polish.md. Items/money not done: bags at GS+0xEAC are per unit (reader 0x80095250: unit*40 +
  slot*2, +1 = count), not the shop sell list; money's live address unknown (save board reads slot record +4,
  0x80029B2C). `tools/debug/ramat.lua` dumps RAM at set frames for a search.
  **Left in phase 8:** stress items/money (find the shared inventory + money: RAM search after selling or a battle
  reward), shots for shout/combo/credits (`boxes.py` gate, needed by phase 9), victory poem look, kanji tile sets
  1381-1384, STR videos (non-blocking default).
- **Phase 8 (worker 13, 2026-11-28):** build **c4fb9a5522fc837f3fa99555200b035450c8a540** (check.py ok).
  **Caption shot** `docs/boxes/caption.png` (S29_1-0001 "Hama-rikyuu -- Mansion Interior": scriptpos POS 25 at
  f13908, drawn ~f14060; `warp.py s29_1 --every 20` catches it): `boxes.py` now misses only combo, shout, credits.
  **Fixed: battle menus' stale cells** (first real-battle look): command menu (技/道具/状態/待機/方陣技/移動, 3-cell
  strips: "Iteml", "Waitus") and system menu (table 0x800F991C: ユニット一覧..ギブアップ, each blitted at its JP width,
  centred by it: "Retry ||]", "Give Up ||||", "Objectiv", "Gath"): `exe.CENTRE` + `exe.SNAP` (whole-letter centring,
  no new pair codes) + `exe.STRIP`; centre falls back to a condensed strip when wider (集合 = 2 cells: "Rally");
  条件確認 now "Goals". Seen clean: `docs/boxes/battle_menus.png` (JP compare `work/qa/b14j/final.png`).
  **Gotcha:** new odd-shift centred codes fragment the spare glyph pool and the build then fails "no spare glyph run
  holds 600 B of tools/namepairs.asm" (now prints the run sizes): centre with SNAP, or free pairs.
  **Battle controls (warp `battle` on the EN build: `work/states/battle_en.sstate`; JP: `battle_jp.sstate`;
  `work/states/battle.sstate` holds EN RAM too, not the original's):** cross = Kyouichi's technique window, cross
  again = command menu (Skill/Item/Status/Wait, no Move for him; dpad only turns him, 2 AP). After Wait (up, circle),
  cross = map cursor; circle on an empty tile = system menu; circle on the ally bat ("Bat Kit") = Move/Skill/...;
  Move shows a help box (circle), then the green grid cursor, but circle on the tile up-right x3 did not confirm
  (`work/play/b17` step 8). Next: find the move confirm (hold longer? a lit tile?), end turn so the dogs close in,
  then attack with a technique for SHOUT; COMBO (方陣技) needs two party members in formation.
  **Textcover:** `tools/debug/coverrun.py` runs every s* part with scriptpos.lua, frames scaled to its message
  count (warp.py's emu timeout now scales with frames). Run v1 (mash r1+circle, -j 6, ~1 h, all 34 ok):
  `scriptcover.py work/qa/cover/v1 --tree build/files` = 4987/11882; with worker 10's runs
  (`textcover.py work/qa/cover work/qa/cover/strings_scn.tsv`) 5132/11882, 0 waived. Per part (v1): full or
  nearly: S30_1, S31_2, S30_3, S28_2 74/105, S31_1 576/773, S30_2 723/1071; **stuck early: S27_1 29/1524, S34_2
  20/1891** (look at their sheets in `work/qa/cover/v1/<part>`: probably a free-roam map or save board the mash
  cannot leave), S28_1 499/1521, S36_* ~25%, S35_* ~70%. Next: those stuck parts first, then choice variants
  (`coverrun.py --mash "r1+circle,down" --out work/qa/cover/v2`, `,down,down` v3), then waive in
  `docs/text_unshown.tsv` only what is shown unreachable. Do not rebuild while coverrun runs (it reads build/).
- **Phase 8 (worker 12, 2026-11-28):** build **75822cde5021518f822af6b9a78320a943a7f900** (smoke ok,
  check.py ok). **Fixed: name-entry Done tab stale cell** (`exe.CENTRE`/`STRIP` 0x800145A4: "  Done
  " packed to 3 cells, the 4th showed the Hiragana tab's "na"; now 4 cells): seen clean on the tab bar and the confirm
  (`work/play/ne3`, state `work/states/name_entry.sstate` re-made on this build). **Width gate wired:**
  `tools/boxtext.py` -> `work/boxes_text.tsv` (17,243 rows, encoder-wrapped English, tags/indents, ruby stripped),
  `docs/boxes.tsv` (13 groups; EVENT/EXE `px` = encoders own them), shots `docs/boxes/*.png`. `boxes.py
  work/boxes_text.tsv docs/boxes.tsv` = every width ok, **4 shots missing: caption, combo, shout, credits** (all
  JP-bound or one-row; caption never caught: S27_1/S29_1 warps every 30-100 frames showed none; try the scriptpos.lua
  POS frame of a `caption` id, then shoot there). Left in phase 8: those 4 shots, stress saves, textcover.
- **Phase 8 (worker 11, 2026-11-28):** build **91e68309c5ff55d0593af224a9a175bbfc91cea9** (smoke ok,
  check.py ok). **Fixed: typed names two letters per cell** (`tools/namepairs.asm`, sister port with re-found hooks,
  docs/re/text.md §Name pairs): surname 5 letters, given 6, six-cell fields 12. Seen in RAM
  (`tools/debug/namecells.lua`) and in dialogue "ACDE-kun, huh." (`work/play/np2`). `work/states/name_entry.sstate`
  re-made on this build (warp `--frames 30000 --state-out`: at the kanji page; R2 x3 = A-Z page, square = Del).
  **Done tab stale cell still open, cause narrowed:** the tab label is EXE-800145A4 "  Done  " (not 0x80107CA0: a
  padded copy of that changed nothing, reverted); in the reading entry the stale cells read "na" = the Hiragana tab's
  strip, so the Done tab blits past its own 4-cell VRAM strip into a neighbour's. Next: find the tab-strip draw
  (string table holding 0x800145A4's pointer) and its blit width, or shorten what the neighbour strip holds.
  Rest of phase 8 unchanged below: stress saves, textcover, `docs/boxes.tsv`.
- **Phase 8 (worker 10, 2026-11-28):** build **e1be50fe976ead5cd4227b6f8e15516e094c529d** (smoke ok,
  check.py ok). Name entry found and reached: script op `on` in S27_1 (lines 234/392; `or`/`oa`/`op`/`ob` = reading,
  nickname?, birthplace, birthday), new scene `name_entry` (warp + r1+circle mash; Start opens the tab bar, Done
  then needs `circle*20`, a confirm Yes/No follows). States `work/states/name_entry{,_jp}.sstate`, play sessions
  `work/play/ne1` (EN) / `nej` (JP). **Fixed:** "Is this OK?" and "No" showed stale glyph cells (0x8001E280 draws into an
  off-screen VRAM strip blitted at the JP width): `exe.STRIP` pads them with blank cells (seen fixed, `work/play/ne2`
  on build 3981a5d). **Open:** the Done *tab* (start bar) still shows a stale cell after "Done": its blit is wider
  than the bottom button's, which shares string 0x80107CA0 (padding it cut the button to "Don"): point the tab's
  `lui/addiu` at 0x8008F384 to a padded copy in free space. Re-verify both once fixed (state name_entry, start, circle*20). Labels OK
  (Family/Given, Kanji/Hiragana/Katakana/A-Z 0-9/Done, Del/Back/OK/Done; polish.md still asks "Cancel" for 取消).
  (Typed names 3 letters per field: fixed by worker 11.)
  **Textcover infra:** `tools/debug/scriptpos.lua` (interpreter text pointer, docs/re/debug.md §Script interpreter) +
  `tools/debug/scriptcover.py LOGDIR` -> `cover/log.txt` TEXT keys + `work/qa/cover/strings_scn.tsv` (11,882 msgs) for
  `textcover.py`; `warp.py --probe X.lua --mash "a,b"`. First runs (`work/qa/cover`, 60k frames, mash r1+circle, old
  build 1e6c11c): S29_1 313/313, S27_3 197/221, S27_2 109/230, S27_4 116/259 (ran to its save board: the rest sit
  behind non-default choices), S28_2 74/105, S28_1 325/1521 (too short). **Next:** per-choice forcing (write the
  choice cursor before confirm, or mash "down,circle" variants) + longer frames, run all parts (`-j 3`, ~4 min per
  10k frames each), then choices (CHOICE ids are in the flow entry, not the text: map them from the line before) and
  waive what is unreachable in `docs/text_unshown.tsv`. Tables (ITEM/EVENT/EXE/...) have no read log: per-group
  shots instead. `docs/boxes.tsv` does not exist yet (phase 9 runs `boxes.py`): write it from docs/re/windows.md.
  Kanji tile sets 1381-1384 are stone chapter-title kanji (京 魔 獣 行 洛 封 鬼 綺 外 道 譚 法), not name entry.
- **Phase 8 (worker 9, 2026-11-27):** build **1e6c11c974961d1fbc26f664d8603a64eefd2575** (smoke ok,
  check.py ok). `qa_gate.py check work/qa/manifest.tsv work/qa/verdicts` = **135/135 ok, exit 0**. Fixed: 射界/耐性
  stacked labels now whole words "Range"/"Resist" turned 90° up the 1-cell column (`glyphs.rotated`, exe.encode_en
  stacked branch when the English has no \n); techlist/status detail "ElementNone" (worker 8's packed centring had
  shifted 【属性】 right: 【tag】 labels now stay left). Verdicts `work/qa/verdicts/r8_c0.tsv`, `r8_c1.tsv` (codex).
  Inkbox done: `tools/debug/inkcheck.py` measures every centred box in `tools/debug/inkboxes.tsv` (choices s34_1,
  s35_1, s36_1-3; save Yes/No; spiral card title/goal; shop Buy; Equip tabs) on the EN tour, tol 3 px: 11/11 ok.
  Sound/fortune/battle_prep labels are left-aligned in the Japanese too (nothing to centre). Boot 警告 Yes/No not in
  the list (no tour frame located; same widget as save_sys). Add a row when a new centred box turns up.
  Left in phase 8: stress saves, textcover, kanji tile sets 1381-1384, STR videos (non-blocking default).
  **Next worker, stress saves (plan):** (1) name entry screen never seen in English (EXE-80107C88.. "Del/Back/OK/
  Done", polish.md asks "Cancel" for 取消): find what opens it (xref 0x80107C88 with `tools/debug/codematch.py` /
  disasm.py; likely new game or 3-C 桜之杜 without a Kenpuuchou save), add a `name_entry` scene to scenes.tsv.
  (2) hero name lives in the unit record (+1 surname, +8 given, 7 B each; docs/re/text.md §Name order) and in the
  card save header (+6/+0xD): map where `_S`/`_D` keep it (diff saves before/after a name change), then make
  `work/saves/stress_names.mcd` with the widest legal names and tour status, formation, battle panel, save board,
  and {pm} dialogue (71 lines use {pm}). (3) money/quantities max for the shop (`EXE-800151A4` "Can hold more."
  number position, item 7-cell field). Then textcover (warp tour runs with `textcover.lua` + `textcover.py`).
- **Phase 8 (worker 8, 2026-11-27):** build **d1df77cddbed82dd72180118fd18241b28e417ad** (smoke ok,
  check.py ok). The 13 r6 issues fixed: choices centred by a code patch (`build.CHOICE_HALF` at 0x8007D2E4: +4 px
  when the row's last code is a half-blank pair, all of which now sit under lead byte 0x9B, `glyphs.HALF_LEAD`;
  docs/re/windows.md Choices), Yes/No (packed set 0x80013A20: labels whose Japanese fills their cells are centred),
  Equip tab + shop Buy (`exe.CENTRE`), spiral card title/goal (`system.encode_en` centres indented TRIAL panel
  rows), shop plate 6-cell strip (`exe.FIELDS`), dojo sign copy in S27_2 (build swaps pictures in every ARC), three
  stub wraps reworded (S27_2-0082/0113/0148, S34_1-0008). EN tour r10 67/67 ok (`work/qa/tour_r10.log`), manifest
  re-inited `--build`, verdicts `work/qa/verdicts/r7_c0.tsv` (codex) + `r7_recheck.tsv`: `qa_gate.py check` =
  135/135 current, **2 not ok: status + techlist stacked 1-cell labels "Ran/ge" (射界) and "Res/ist" (耐性) split
  mid-word.** Next worker: fix those (rows hold 12 px each, a condensed strip fits ~3 letters: e.g. one word per
  row, or widen the label if nothing is drawn right of 耐性: check a unit with resistances; the sister left both
  Japanese), re-tour status/techlist, re-verdict. Then the rest below: inkbox on the other centred menus (packed
  sets now centre when the Japanese fills its cells: battle_prep, unit list, sound, fortune buttons: zoom them),
  stress saves, textcover, kanji tile sets 1381-1384, STR videos (non-blocking default).
- **Phase 8 (worker 7, 2026-11-27):** build **d17e8d74978b29a1d4f4b353f912f2db19068b0b** (smoke ok,
  check.py ok). In-story art English (docs/re/graphics.md §Redraw status): school plate 17 + 1311, dojo sign 36/38,
  flyer 92 headline (`photo` now takes `angle`), grade seals 1454 FAIL/PASS/HONORS (blind: use not traced; new
  `TEXT['print']` kind). Map 29 labels and the 80x56 thumbnails kept as illegible print. EN tour r9 on this build
  67/67 ok (`work/qa/tour_r9.log`; the r8 run of 2026-11-27 had been cut off: 19 FAIL = never started).
  Manifest re-inited `--build`: 65 of 135 sheets changed -> chunks `work/qa/chunks/chunk_8c4bf78d9a8d_00{0,1,2}.txt`,
  verdicts by `codex exec` (works again) -> `work/qa/verdicts/r6_c{0,1,2}.tsv`: `qa_gate.py check` = 135/135 with a
  current verdict, **13 not ok** (grep -v ok those files). **Next worker: fix these, re-tour, re-verdict:**
  (a) choice / selection text left of centre where the JP is centred: s34_1 f015600/16200, s35_1 "Look at the
  stele", s36_1/2/3 quiz answers, save_sys Yes/No, spiral card "Training"/"Defeat all enemies" (spiral/sheet_2
  f013800), status + techlist "Equip" tab (2/18 px vs JP 2/0). Likely the game centres by the Japanese cell
  count while English pair codes take fewer cells: find the centring code (pad, or patch the width it uses);
  confirm with `inkbox.py` on the shots (this is also the phase 8 inkbox item).
  (b) part_end/sheet_3 f020400-f025800: a dojo-sign picture still Japanese (another variant than TIMs 36/38:
  find it in the sweep index near 36-38 or by `vramfind.py`, add a `photo` entry like 36).
  (c) shop label "Kisaragi Ant" cut (shop/sheet_2 f014400): field width (exe.FIELDS) or a short form in glossary.
  (d) one-word last lines ("convenient...", "Hiyuu.", "and friends....") in s27_2 f015000, part_end f015000 /
  f019200, s34_1 f015000: rewrap / reword those lines (`tools/q.py` finds the ids).
  Init with `work/qa/tour` only: adding `tour_jp` as a second dir adds its 135 sheets to the manifest.
  Left in phase 8: kanji tile sets 1381-1384 (use unknown), STR videos (non-blocking default), inkbox on choice /
  centred menus, stress saves, textcover (11k scenario lines: needs long auto-play runs with a text-read log).
- **Phase 8 (worker 6, 2026-11-25):** build **398c3ed365dbb9aace1a301b5b4c34407bc6379f** (smoke ok,
  check.py ok, lint 0), commit 1ce6f1f. Picture text added (docs/re/graphics.md §Redraw status): hub school map
  labels (`rooms.map_day` + `grid`), spiral-cave card (`banner.ink_boxes`), 21 crossover skit shots (`"skits"`,
  `bgtext.skits()`, English from COMBO). Fixed: quiz menu "All <Cherry Blossom Gro" clipped -> "All <Blossom
  Grove>" (flagged short form, glossary). Quiz reached by play.py: `work/play/quiz` (room_kyudo state, circle x2;
  advance with circle*20 + r1*20; the answers lead to the skit shots). The EN tour was re-run on 5944439 (67/67 ok)
  but the build moved on: **re-run it on the current build**, `qa_gate.py init ... --build build/tmgok_en.bin`,
  write r6 verdicts (textstrip), check the skit shots in `s36_*`/quiz and the hub map in `hub` zoomed.
  Still left from graphics: kanji tile sets 1381-1384 + grade seals 1454 (use unknown: probably the quiz score /
  ranking: play the quiz to its end), in-story art (school plate, map 29, dojo sign, flyer title, card 981,
  papers; D5 = translate, illegible print stays), STR videos (non-blocking default). Then inkbox, stress saves,
  textcover.
- **Phase 8 (worker 5, 2026-11-25):** the 54 sheets of round r5 reviewed (`work/qa/verdicts/r5_w5.tsv`):
  `qa_gate.py check` = 135/135 verdicts, but STALE: the build moved on to
  **5944439e89d4269e24ab6e56babc99ef7fd10ed4** (smoke ok, overflow 0, check.py ok) with 3 fixes found in the review:
  (1) save-slot header "NameTatsuma Hiyuu": `exe.encode_en` now keeps a Japanese label's trailing "　" cells when the
  field allows (名前　/ＬＶ　, prefectures); (2) the overwrite view read the card header surname-first: EXE_PATCH
  0x8002BBE4/0x8002BC08 (docs/re/text.md §Name order); (3) sound-test BGM titles ran off the screen: `exe.FIELDS`
  0x80013BD4.. = 8 cells (FIELDS now beats the Japanese width), retitled "Overture: Gaiden/Majin Academy/Kidoushuu",
  "Eternal World Bonfire"; all 38 seen. Blackboard verified English (re-warp s34_1 f014400; the tour misses it).
  New helper `tools/debug/textstrip.py`: tiles the text region (or whole frame, `--rect 0,0,320,240 --rows 4`) of
  every distinct tour frame, readable at 1:1, deduped across scenes: one image per ~30 dialogue boxes, so verdicts
  read text instead of half-size sheets. **Next:** re-run the EN tour on the current build (`warp.py all --cue
  build/tmgok_en.cue --out work/qa/tour --no-states -j N`), `qa_gate.py init ... --build build/tmgok_en.bin`, write
  r6 verdicts for the changed sheets (textstrip them), then the rest of phase 8 below.
- **Phase 8 (worker 4, 2026-11-25):** the 4 open verdict issues fixed in build
  4836b0e060204943932827e3ebddee06541eb186 (commit f512ead): names given-first everywhere the caption 0x80040B5C
  draws (status header, formation, battle unit panel: `build.NAME_STUB`, docs/re/text.md §Name order; seen
  "Tatsuma Hiyuu", "Kyouichi Houraiji"); status date glyphs (SYSTEM.TIM) now "1/ 1" over "A"; graduation
  blackboard (S34_1 TIM 153) English. Full EN tour re-run on that build (67/67 ok), manifest re-inited with
  `--build`: **54 sheets changed and need verdicts**: `work/qa/chunks/chunk_728274ff3427_000.txt` + `_001.txt`
  (status, techlist, battle, battle_prep, s34_2 carry the fixes; most others are animation noise: compare with
  `work/qa/tour_jp`). Write them to `work/qa/verdicts/r5_*.tsv`, then `qa_gate.py check` should exit 0.
  Then the rest of phase 8: graphics "Left" list (docs/re/graphics.md §Redraw status), inkbox, stress saves,
  textcover. Turn counter "# 1 Turn" accepted earlier (第 = 1 cell).
- **Phase 8 so far (2026-11-25):** picture text: `tools/bgtext.py` ported, 144 sister redraws + 52 own (list and
  what's left: docs/re/graphics.md §Redraw status). `warp.py --out DIR --no-states` (tour dirs); first English tour
  Tours done 2026-11-25: `work/qa/tour` 67/67 ok, `work/qa/tour_jp` 67/67. `work/qa/manifest.tsv` = 135 sheets,
  build 2f80203c9d5e519889ee154e593105e714bc768d; chunks `work/qa/chunks/chunk_b8ef400e0d35_00{0..4}.txt`.
  Verdicts: `work/qa/verdicts/r1_w1.tsv`, `r2_w2.tsv`, `r3_w3.tsv` + `r4_w3.tsv` (worker 3, 2026-11-25: the 30
  left; story sheet_2 frames read as 1:1 strips, noise/black frames are identical in tour_jp). Manifest re-inited
  for build 5b32c812b56a8fa23934a566aafb8c847ebf3457 (only fortune/status/techlist/battle_prep re-toured on it; the
  change was fortune-only code). `qa_gate.py check` = 0 without a verdict, **4 issues**: battle (unit panel
  surname first), s34_2 (blackboard art TIM 153 Japanese), status + techlist (header below). Next: fix those, then
  the other phase 8 items (graphics "Left" list in docs/re/graphics.md §Redraw status, stress saves, textcover,
  inkbox). codex exec quota returns 2026-11-26 14:14; until then verdicts are a fresh read-only pass by the worker.
  Fixed (worker 3): fortune name columns. Names are drawn into 12-px VRAM slots 20 per row, blitted 12*cells-1
  high; rows were 72 px apart, so a name over 6 cells showed the next row's name under it. Row stride now 128
  (build.py EXE_PATCH 0x800665B0.., 0x80066EB0..): full names, 9 cells max. Status header still open: small-font
  月 日 型 glyphs (SYSTEM.TIM, digits beside them; sister kept them) and surname-first name (sister D27 fixed it with
  namepairs.asm stat_draw + build.status_names + EXE_PATCH at 0x8002DBA0..; not ported: this repo has no
  namepairs.asm, names are static pair codes).
  Fixed this session: room backgrounds carried each menu label's *unselected* look as dark Japanese baked into
  the art (hub rooms bio/hall/kyudo/music/old/staff, also behind config): `bgtext.rooms()` + `"rooms"` in
  script/bgtext.json diffuse them away and draw the label sprite's English in the glyphs' dark at the same spot
  (`at` per label, found with `tools/debug/roomshadow.py`, `--preview OUT` renders them). Re-toured, zoomed clean.
  Fixed this round (exe.PACKED + EN text): battle_prep "Add 1 more if you like." (digit drawn opaque on cell 3),
  fortune "ackF" -> "Back" and ☆★ restored (a PACKED label equal to the Japanese keeps its bytes), sound legend
  "AutoPlay / Play" (△ slices cells 0-3, ○ cells 2-3 of 自動演奏中). Open: battle unit panel surname first (D1).
  "# 1 Turn" stays (第 = 1 cell).
- **Phase 7 review fixes (2026-11-25, `.harness/reviews/...-phase7.md`):** C1 relocated EXE strings now NUL-padded
  in spare glyph runs (+ assert, test with a dirty spare run). I1 D10 applied: build.py blanks EVENT *-kana and EXE
  `kana` (techlist shows no ruby); warp.lua presses the scene keys once hub RAM 0x801084B8 = 1 (+90 f), mash
  (`WMASH`) only after them: every warp re-run ok on the English build. I2 the 23 PACKED sets translated (`a|b|..`
  per label cells: 16 from the sister, 7 split per Japanese word); seen: boot 警告 "Warning / Yes / No", techlist
  "Element / Type / None", status 強弱点 = "Str"/"Wk" bar ends + "WkPt" (弱点 label = cells 1-2). Unseen (phase 8):
  emotion rows 800143CC / 80013FCC (1-cell "Lov|Sy|Joy.."), 自動遅速ログ "Auto|Slo|Fst|Log" (not on the config
  screen; message-window buttons?), 種類習得未習得, 決定取り消し, 下取購入, unit-list footers, name entry, Lucky
  Bag + god. I3 build.py exits 1 on overflow (`--allow-overflow`); slow test `test_english_build_gates` (no
  overflow + exediff ranges). I4 `event.LIMIT` goal 16 B (widest JP), wider = strip (EVENT-0881); goal box not seen
  yet (the spiral battle shows none): see on a story battle. I5 `%1d_ﾏｽ` no longer kana: "%1d sq" (check on the
  battle screen). I6 balanced wrap (518 stub last rows -> 0) + lint rule (`batches.STUB`). Minors M1-M4 not done.
  Build sha1 1dc0dcefb5f4a67e2eedbe6e539dce626133a24c (smoke ok), exediff clean, overflow 0, `check.py --slow` 31
  passed.
  Seen while checking (phase 8): status header "Hiyuu Tatsuma" surname-first with a small mark before it, and
  "1月 1日 A型" Japanese (birthday/blood printf); battle_prep "? mo| can be chosen." (something drawn over "re").
- **Phase 7 done (2026-11-25):** `work/overflow.txt` empty (EVENT 162 + EXE 17 -> 0), `batches.py lint` 0 errors,
  `tools/exediff.py` (romdiff of the built EXE) clean, smoke ok. Last build sha1
  053ccaa7079a8fa5f97b7b40318a3a64e4d333fa. How: docs/re/text.md §Insertion "Phase 7 end" + "EVENT (phase 7)";
  short forms in glossary.md "Decisions from earlier batches". Seen: battle unit panel strips, Old School
  floor-select box ("Old School ◀ Depth 1 ▶").
- **Phase 6 review fixes, 2026-11-25:** all done. Findings 1-9 of the phase 6 review; the 3,236 reused ids reviewed
  (`docs/reviews/r*.review.md`), every Important applied (glossary rows: 剣聖, 状態不能 Ailments, 耐久力 Endurance /
  生命力 Vitality, 七福神 full names, Magami News #N, 十二神将 two menu names), r* Minors appended to polish.md.
  `tools/q.py` looks up ids / JP / EN text. Phase 8 check: EXE-800151A4 "Can hold more." number position (shop).
  Phase 6 itself was done 2026-11-22 (build 125af095b62e4d24c84da4b9293d7d2d9fbe4fea smoke ok). `tools/batches.py stats`: all files complete (scenario 11,320/11,320, CHOICE 581,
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
- **Phase 7 path:** EXE overflow 565 -> 17 via list field widths + condensed strips, then -> 0 (above); 2,717 of
  3,026 pair codes used. Warps on a build need `--cue build/tmgok_en.cue` (default = the original disc).
- **Next (phase 8):**
  1. Phase 8 (start here): warp tour + visual-QA verdicts (`qa_gate.py`), graphics text, stress saves, `textcover.py`.
     Phase 7 leftovers to see on screen: the unseen PACKED sets and goal box above; the 7-cell item field (exe.ITEMS) and
     run/table field guesses per screen; place strips (11 codes) on the battle-start panel; "Old School EX" label in
     the true Old School (not reached yet); 射界/耐性 stacked strips ("Ran/ge", "Res/ist") on the status screen;
     unit panel name order is surname first (sister too; D1 wants given first: needs the panel reader traced).
  2. Also from the phase 6 EXE batch (b001/b002): strings that look like several labels joined but are not
     in exe.PACKED (80010CD0, 80013D68, 80013E00, 80013E84, 80013E9C, 80013DE4: translated padded per label like the
     sister's "TeamStatDown"; verify on screen or add to PACKED); 80013EEC digit table + 問 (probably KEEP_JP);
     quiz numbering 801078F4/FC, 80107900/04, 80106D5C (★ dropped); hub-room 【name】 greetings 800106E4-80010C84
     written "[Kyouichi] ..." (done 2026-12-13: exe.GREET); 149 WIDEN notes (EXE fields JP-bound).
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
  0x0C-0x11F (all 0xFF loads but later room changes draw broken CGs; only 0xEB-0xED = 1 is safe). Mode 13 untested
  (black when entered from the hub).
- **Waiting on the user:**
  - (blocking release) 2026-12-13 v1.0 rebuild stopped at the QA gate; `release/` still holds the stale 2026-11-29
    zip. D18 (owner): `MAX_CARRY_MB` = 54 (patch carries 53.3 MB, 48.3 MB of it MAJINKOU.STR); re-run all QA.
    Build e9cc20e9 (VQA fixes above): full tour re-run, vqa todo work/qa/chunks/chunk_8cc1dee28a80_*, 5 chunks; story new round (10 chapters, todo work/qa/story/chunks). Textcover 11909/11909
    after walk re-runs `work/qa/cover/r1` (s27_1 s28_1 s32_1 s34_2 s36_2). Needs: vqa + story verdicts. The "7 MB verbatim" patchaudit failure was false:
    the skill's patchaudit.py reads 16 MiB chunks (not a multiple of 2352) and its per-sector counts drift after
    the first chunk, onto unchanged neighbours of re-encoded sectors. With CHUNK aligned, 3 sectors remained
    (xdelta rebuilt them from earlier added bytes); release.py encodes with `-N` now and the aligned audit passes.
    The skill's patchaudit.py still needs the CHUNK fix before release.py passes. Warp `KEYS` var renamed
    `HUB_KEYS` (emu.py's prelude now has a local KEYS table; every hub warp died at its line 97).
    boxes, polish, readme pass. Publishing (`gh release create`) is yours.
  - (non-blocking, settled by default D13) MAJINKOU.STR re-encoded in English; TOMA1/TOMA2.STR promo trailers left
    Japanese. Say if the trailers should be done too (`tools/strsub.py` would need vertical-narration support).
  - (non-blocking) Battle-map signs: default translate the two legible banners (boxing gym, construction site),
    leave ambient shop signs and graffiti as the sister/NDS repos did.
