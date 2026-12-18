# Tokyo Majin Gakuen: Oboro Kitan English translation

Unofficial English fan translation of **Tokyo Majin Gakuen Gaiden: Oboro Kitan** (東京魔人學園朧綺譚; PlayStation,
ASCII, 1999, SLPS-02015): the source text and tools that build the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game data you can play; you need your own dump of the Japanese game.

**Found a bug?** [Report it](../../issues/new/choose): untranslated text, typos, overflow, crashes. Attaching a savestate
helps most.

## Screenshots

<p>
  <img src="docs/screenshots/01-dialogue.png" alt="Dialogue" width="49%">
  <img src="docs/screenshots/02-status.png" alt="Status" width="49%">
  <img src="docs/screenshots/03-battle.png" alt="Battle" width="49%">
  <img src="docs/screenshots/04-school-map.png" alt="School map" width="49%">
</p>

## Translation status

| Part | Status |
|---|---|
| Dialogue / story (all episodes, Voice in the Head, quiz mode) | Translated |
| Menus, items, techniques, system messages, shops | Translated |
| Title screen, chapter cards, menus and banners drawn as graphics | Translated (ambient shop signs and graffiti on battle maps left as drawn) |
| Name entry | Translated; names can be typed in English letters |
| Epilogue movie (MAJINKOU.STR) | Re-encoded with English captions and subtitles |
| Promo trailers for the other Majin games (TOMA1/TOMA2.STR) | Left in Japanese |
| Voiced lines | Japanese audio, English text |

Known issues: none known; see [Issues](../../issues).

## Playing

- **Base disc:** `Tokyo Majin Gakuen - Oboro Kitan (Japan).bin` + `.cue`, a single MODE2/2352 track
  ([Redump: SLPS-02015](http://redump.org/discs/quicksearch/SLPS-02015/)): 746,381,328 bytes, CRC32 `80AE1317`,
  MD5 `1f6380555361d5c98954baa258677184`, SHA-1 `7573423e91e91bcc39e2d5a9b1f79433a9f0651c`. Other dumps will not
  patch. The patched disc's checksums are in the release README.
- **Tested in** PCSX-Redux; DuckStation and Mednafen/Beetle PSX read the same BIN/CUE.
- **Cold boot without a memory card:** after the notice screen the game asks whether to start without system data,
  with No selected. Press left, then circle.
- **Side stories:** three rooms and the club room on the school map read a **Tokyo Majin Gakuen: Kenpuuchou
  (SLPS-01432)** save on the same memory card; without one they only print a warning (the original game works the
  same way). See [the play guide](docs/play-guide.md).

## Credits

Translation, tools and patch: minhnhattonthat. Names and terms follow the English fan translation of the Nintendo DS
remake Tokyo Majin Gakuen Kenpuuchou where it covers this game's content. Tools: mkpsxiso, armips, jPSXdec, xdelta3,
PCSX-Redux.

## What's here

| Path | What it is |
|---|---|
| `script/` | Every text block: original Japanese and English. Translation fixes go here. |
| `glossary.md` | Binding names, terms and style rules. |
| `tools/` | Python build chain: extract, insert, lint, release. |
| `tests/` | pytest suite (ROM-dependent tests skip when the ROM is absent). |
| `docs/re/` | Reverse-engineering notes. |
| `docs/decisions.md`, `docs/status.md` | Rulings with their reasons; current progress and open bugs. |
| `docs/play-guide.md` | Player guide: rooms, menus, the Kenpuuchou save the gaiden chapters need, troubleshooting. |
| `docs/fonts.md` | Fonts used and their licences. |
| `AGENTS.md` | Instructions for coding agents (`CLAUDE.md` points to it). |
| `.codex/agents/`, `.opencode/agents/` | Subagent types (translator, reviewer, visual QA, playtester, graphics) for Codex and opencode; Claude Code gets them from the plugin. |

## Build your own patched disc

Needs Python 3.12+, Java 8+ (jPSXdec re-encodes the epilogue movie), the disc tools listed in `AGENTS.md`
(mkpsxiso 2.30, armips 0.11, jPSXdec 2.0, xdelta3) and your own dump of the Japanese game.

```sh
git clone https://github.com/mtlgames/tokyo-majin-gakuen-oboro-kitan-en
cd tokyo-majin-gakuen-oboro-kitan-en
# copy your dump to: rom/Tokyo Majin Gakuen - Oboro Kitan (Japan).bin (+ .cue)
#   (746381328 bytes, SHA-1 7573423e91e91bcc39e2d5a9b1f79433a9f0651c; the build refuses any other dump, see rom.sha1)
python -X utf8 build.py                                # -> build/tmgok_en.bin + .cue
python -X utf8 tools/check.py                          # tests + text lint
```

## Support

If you enjoy this translation, you can support my work on Ko-fi:

[![Support me on Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/minhnhattonthat)

## Licence

Tools and English translation: MIT. The original Japanese text in `script/` is ASCII's and is included only so the
translation can be checked against it. Tokyo Majin Gakuen Gaiden: Oboro Kitan is (c) ASCII; this
project is not affiliated with them. Do not share patched disc images.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
