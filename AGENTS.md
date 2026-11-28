# Tokyo Majin Gakuen: Oboro Kitan (PS1, SLPS-02015) English translation

Skill: translate-retro-game (Claude Code: plugin, enabled in .claude/settings.json; other agents: `<SKILL_DIR>/SKILL.md`; `$SKILL` = the directory holding its SKILL.md, printed by `python tools/skill.py`). Read it before ROM, text or QA work.

## Commands (run from repo root)
- Build:    `python -X utf8 build.py [--identity]` -> build/tmgok_en.bin + .cue (~10 s; checks `rom.sha1`, unpacks to work/disc once; `--identity` = no changes, asserts the original SHA-1)
- Extract:  `python -X utf8 tools/<scenario|item|event|system|exe>.py extract|roundtrip` -> script/ja/*.json; `tools/textcov.py` = disc coverage (table: docs/re/text.md §Extraction)
- Check:    `python -X utf8 tools/check.py`  (tests + lint; the pre-commit hook runs this; `--slow` adds disc/emulator tests)
- Smoke:    `python -X utf8 $SKILL/scripts/emu.py build/tmgok_en.cue --out work/qa/smoke --route tools/routes/boot.txt --frames 10000 --smoke` (title ~f9700; logos can't be skipped)
- Warp:     `python -X utf8 tools/debug/warp.py <scene>[,<scene>..] [--cue build/tmgok_en.cue]` (`all` = every scene + `work/states/`; scenes: `tools/debug/scenes.tsv`; notes `docs/re/debug.md`; never ask the user to play to a scene)
- Saves:    `python -X utf8 tools/debug/save.py info|set|blank` (system-data editor; layout `tools/debug/save_layout.md`)
- Release:  `python -X utf8 tools/release.py` (xdelta3 against the .bin + verify; never publish without the user)
- Clean:    `python -X utf8 tools/clean.py` (published projects: lists rebuildable/downloadable files; `--yes` deletes)
- Hooks:    `git config core.hooksPath tools/hooks` (once per clone)

## Paths
- Original disc: `rom/Tokyo Majin Gakuen - Oboro Kitan (Japan).bin/.cue` (single MODE2/2352 track; gitignored; SHA-1 in `rom.sha1`, checked by `tools/check_rom.py`).
- Emulator: `tools/pcsx/` = PCSX-Redux nightly 32344.20261121.17 (`fetch_emu.py pcsx`, distrib.app dev-win-x64 manifest; gitignored). BIOS `tools/bios/scph5500.bin` (`fetch_emu.py psx-bios`). Savestates: `work/states/`.
- Disc tools: `tools/mkpsxiso/mkpsxiso-2.30-win64/{dumpsxiso,mkpsxiso}.exe` (github.com/Lameguy64/mkpsxiso v2.30), `tools/armips/armips.exe` (v0.11.0), xdelta3 on PATH (scoop), `tools/jpsxdec/jpsxdec_v2.0/` (github.com/m35/jpsxdec v2.0 zip, Java 8+; build.py re-encodes MAJINKOU.STR with it via `tools/strsub.py`, cached in work/str_en).
- Extracted disc: `work/disc/tree/` + `work/disc/layout.xml` (dumpsxiso; regenerable).
- Text: `script/` (JSON per file/block). Tables: `tbl/`. Glossary: `glossary.md`. RE notes index: `docs/re/README.md`. Fonts and their licences: `docs/fonts.md`.
- Reference translation: the NDS remake "Tokyo Majin Gakuen Kenpuuchou" fan translation covers this game's content (rom/overrides.md); see `docs/re/prior-work.md`.

## Rulings
- Edit source files (.py .lua .asm .tbl .json) only with the file-edit tool; scripts here read and analyse, never `.replace()` and write back.
- Subagents: dispatch the agent types (translator, reviewer, visual-qa, playtester, graphics) shipped by the plugin as `translate-retro-game:<type>` (Claude Code), `.codex/agents/` (Codex) or `.opencode/agents/` (opencode), never general-purpose.
- The user's decisions, with the options and reasons: `docs/decisions.md`. Read it before asking the user anything; add each new ruling there the same session.
- Player bug reports: GitHub issues (`gh issue list --label bug`). Copy the attached save into `work/states/`, reproduce in the emulator, fix, commit with `Fixes #N`, and update `docs/status.md`.
- Cold boot with no memory card: notice screen, then 警告 "start without system data?" defaults to いいえ: press left, circle (`tools/routes/boot.txt`).
- Context-mode output trimming: keep tool output short; read long files with offset/limit.

## Status
`docs/status.md`: done, next, open bugs. Update it at the end of every session.
