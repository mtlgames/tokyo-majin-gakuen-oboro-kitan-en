# Reverse-engineering notes

One file per subsystem (text engine, pointers, compression, font, graphics). Mark every finding with how far it is
proven, so a later session doesn't build on a guess:

- **verified** - and how: a decoded known string, a corrupt-and-boot test, a breakpoint hit on the drawing path, a
  passing roundtrip test. Name the test or savestate.
- **guess** - and why it seems likely (byte pattern, another game, an earlier patch's notes). Promote it to verified
  before code depends on it.

Addresses are for the dump in `rom.sha1` unless a note says otherwise. Same engine as the sister PS1 Kenpuuchou repo
(`H:\translation\tokyo-majin-gakuen-kenpuuchou-psx\docs\re\`): read its notes for depth, but re-find every EXE address.

| File | Covers | State |
|---|---|---|
| `prior-work.md` | earlier patches, sister repos, which data is shared with Kenpuuchou | verified (hash compare) |
| `disc.md` | disc layout, ARC container, scenario archives and counts | verified (roundtrip) |
| `text.md` | encoding, script dialect, flow/choices, font + lookup, insertion (letter pairs, EXE tables, caption patch), text inventory, pointers, free space | encoding/scripts/font verified; marker build boots |
| `windows.md` | width gate: every text variant's budget, measured or guess | dialogue/narration/caption measured |
| `graphics.md` | picture-text survey: TIMs not shared with Kenpuuchou, STR videos, SYSTEM.TIM, battle maps, sprite sets | survey done (2026-11-22) |
| `debug.md` | game flow (modes, hub dispatcher, scenario loader, movies) and the warp tool | verified (`warp.py all`) |
| `../../tools/debug/save_layout.md` | memory-card files, system data layout and check bytes | verified (`tests/test_debug.py`) |

Helpers: `tools/arc.py` (ARC), `tools/scenario.py` (scripts, roundtrip), `tools/jpinv.py` (SJIS inventory),
`tools/tim.py` (TIM scan/render/sweep minus Kenpuuchou), `tools/timsheet.py` (compact numbered sheets),
`tools/mscd.py` (MSCD message sets), `tools/cellmap.py` (battle-map renders), `tools/strframes.py` (STR -> PNG frames).
