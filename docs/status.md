# Status

Updated at the end of every session. Keep it to what the next session needs; history is in git.

- **Phase:** 1. Research and recon nearly done (3 survey gaps below). Last build: none.
- **Done:**
  - Step 0: PCSX-Redux nightly + SCPH-5500, mkpsxiso 2.30, armips 0.11.0 in tools/; guard hook proven; pre-commit
    rejects failing tests; original disc smoke-boots (`work/qa/boot1`); scripted input + Lua log verified.
  - Phase 1 (2026-11-22): **same engine as the sister repo `H:\translation\tokyo-majin-gakuen-kenpuuchou-psx`** (PS1
    Kenpuuchou, phase 6, full English): its tools copied (arc, scenario, jpinv, mscd, tim) and verified here.
    ARC roundtrip 121/122, scenario roundtrip 34/34 (`tests/test_disc.py`, `tools/check.py --slow`); 11,320
    messages / 185k JP chars / 581 choice hits. Entry-hash compare: most of BATTLE/ITEM/SYSTEM/MAP and all of
    ADV_SYS/S_SYS shared with Kenpuuchou (reuse its English + redrawn pictures). EXE is a rebuild: font found at
    sister + 0x3358, other addresses must be re-found. Graphics survey of all non-shared TIMs: `docs/re/graphics.md`.
    Notes: `docs/re/{prior-work,disc,text,graphics}.md`.
- **Next:**
  1. Finish phase 1 survey gaps: (a) TOMA1.STR / TOMA2.STR (new videos) for on-screen text, e.g. jPSXdec or a few
     emulator frames; (b) SYSTEM.TIM UI sheet (sweep #1471, 256x256) zoomed: list its glyph/label text; (c) MAP.ARC
     110 new entries (54 CELL + 56 other) and EFFECT/UNIT new sets: check for text; also check whether S36 choice
     hits (376) are real menus. Then phase 1 is done.
  2. Phase 2 debug tool: port the sister's `tools/debug/warp.py` (scenario warp by chapter/part) to this EXE
     (re-find addresses by code-pattern search). Boot route reaches the logo sequence; title needs more frames.
- **Open bugs:** none.
- **Waiting on the user:** nothing.
