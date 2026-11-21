# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 2. Debug tool, not started (phase 1 recon done 2026-11-22). Last build: none.
- **Done:**
  - Step 0: PCSX-Redux nightly + SCPH-5500, mkpsxiso 2.30, armips 0.11.0 in tools/; guard hook proven; pre-commit
    rejects failing tests; original disc smoke-boots (`work/qa/boot1`); scripted input + Lua log verified.
  - Phase 1 (2026-11-22): **same engine as the sister repo `H:\translation\tokyo-majin-gakuen-kenpuuchou-psx`** (PS1
    Kenpuuchou, phase 6, full English): its tools copied (arc, scenario, jpinv, mscd, tim) and verified here.
    ARC roundtrip 121/122, scenario roundtrip 34/34 (`tests/test_disc.py`, `tools/check.py --slow`); 11,320
    messages / 185k JP chars / 581 choice hits (376 in S36 = quiz answers, real). Entry-hash compare: most of
    BATTLE/ITEM/SYSTEM/MAP and all of ADV_SYS/S_SYS shared with Kenpuuchou (reuse its English + redrawn pictures).
    EXE is a rebuild: font found at sister + 0x3358, other addresses must be re-found. Graphics survey complete
    (`docs/re/graphics.md`): TIMs, TOMA1/TOMA2 STR trailers (baked text; `tools/strframes.py`), SYSTEM.TIM
    (identical to sister, no work), 66 battle maps decoded (`tools/cellmap.py`; signs on maps 4 and 32), EFFECT/UNIT
    sprite sets (no text). Notes: `docs/re/{prior-work,disc,text,graphics}.md`.
- **Next:**
  1. Phase 2 debug tool: port the sister's `tools/debug/warp.py` / warp.lua (scenario warp by chapter/part) to this
     EXE (re-find addresses by code-pattern search); scene list `tools/debug/scenes.tsv` covering every chapter
     (S27-S34), spiral cave (S35), quiz (S36), hub menus (観る 聴く 問題 綺譚 ...), battles, game over, ending/credits,
     and the TOMA1/TOMA2 video entry points. Boot route reaches the logo sequence; title needs more frames.
     Also a save editor (`save.py`) per the skill's done-when.
- **Open bugs:** none.
- **Waiting on the user:**
  - (non-blocking) TOMA1/TOMA2.STR trailers have Japanese baked into the video (narration, captions, credits).
    Default: try English re-encodes (jPSXdec frame replace) in the graphics phase, keep logos per D5; fall back to
    leaving them if re-encoding proves impractical.
  - (non-blocking) Battle-map signs: default translate the two legible banners (boxing gym, construction site),
    leave ambient shop signs and graffiti as the sister/NDS repos did.
