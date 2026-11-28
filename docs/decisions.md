# Decisions

The user's rulings on scope, style and trade-offs, newest last. Read before asking the user anything; if a later
decision replaces one, mark the old one "replaced by D<n>" instead of deleting it. Binding term spellings live in
`glossary.md`; this file holds the why.

All of D1-D8 came from the owner's one-shot brief (2026-11-22, Orca coordinator); the whole project is pre-approved.

| # | Date | Question | Options offered | Decision and reason |
|---|---|---|---|---|
| D1 | 2026-11-22 | Honorifics and name order | keep (-san), drop; JP or Western order | Keep honorifics; Western order (given name first). |
| D2 | 2026-11-22 | Romanization source for names | official art, earlier patch, Hepburn | Official English names where they exist, else an earlier fan patch, else Hepburn without macrons. |
| D3 | 2026-11-22 | Credits | stay Japanese, translate | English. |
| D4 | 2026-11-22 | Abbreviations | engine work first (default), abbreviate | Default: engine work first; abbreviate only as a flagged last resort. |
| D5 | 2026-11-22 | Graphics text left in Japanese | none (default), list | Translate all (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version. |
| D6 | 2026-11-22 | Specs and plans | need approval, pre-approved | Pre-approved: keep going through checkpoints, report at the end. |
| D7 | 2026-11-22 | Existing saves / memory cards | user supplies, none | None provided; build the debug tool as usual. |
| D8 | 2026-11-22 | Reference translation | none, NDS remake patch | Per-game override: the NDS remake Tokyo Majin Gakuen Kenpuuchou contains this game's content; its English fan translation may be used as a reference (names, terms, lines). |
| D10 | 2026-11-22 | Kana readings over names and technique names (status header, 技一覧, battle technique window) | keep Japanese, romanize, blank | Default (non-blocking, from the same owner's rulings on the sister Kenpuuchou repo, its D26/D27): blank the readings, translate technique names instead of romanizing, status header shows the full name given-first. Applied 2026-11-25 (phase 7 review fix): build.py blanks every EVENT *-kana field and EXE `kana` string; warps now wait on hub-ready RAM so the smaller data no longer shifts them. |
| D9 | 2026-11-22 | Publishing | - | Never run `gh release create` or change repo visibility; the run ends at a built and verified release zip. Commits are pushed to main. |
| D11 | 2026-11-25 | Dialogue style (address terms, honorifics as romaji) | - | Adopted from the same owner's ruling of 2026-10-20 on the sister repo `tokyo-majin-gakuen-kenpuuchou-psx` (anime-fansub style: nee-chan, -kun, Senpai...), which shares this cast and glossary; consistent with D1. Recorded here because glossary.md cited it without a row (phase 6 review). |
| D12 | 2026-11-25 | Technique names inside chants and shouts (COMBO/SHOUT) | romanize the chant (sister reuse), use the EVENT English | EVENT English everywhere, following D10, so the battle chant names the move the menu shows (phase 6 review finding 1). Split chants split the English (桃源・・・ / 極楽陣 = "Peach Garden..." / "...Paradise"). `tools/techcheck.py` gates it. The sister repo's COMBO/SHOUT rows still romanize these: note for its owner. |
| D13 | 2026-11-28 | STR videos (Japanese baked into the frames) | re-encode in English, leave Japanese | Default (non-blocking, per the standing "Waiting on the user" note): **MAJINKOU.STR re-encoded in English** (the epilogue montage the story plays in S34_2 + title idle: 27 name captions, 81 typed subtitles, 2 credit cards; `tools/strsub.py`, text `script/str/MAJINKOU.tsv`, lines and English from the sister repo's S01-S21 scripts where they match). **TOMA1/TOMA2.STR left Japanese**: unlockable promo trailers for the other two Majin games (Gehouchou, Kenpuuchou), vertical narration over moving footage plus product logos; low player impact for the redraw cost. Revisit if the owner wants them. |
| D14 | 2026-11-28 | Boot notice + title screen picture fonts | - | Owner: "use cleaner font" (notice), "cleaner subtitle font and Press the start button font, dont overlay the yin yang". Notice body now smoothed Liberation Sans Narrow Regular 12 px blended into the white paper (`base` key, bgtext.py), heading line bold 14 px; Press Start = Liberation Sans Narrow Bold, smoothed, box kept above the lower yin-yang (y <= 205); title reading strip = TeX Gyre Pagella bold, dark grey on white. |
| D15 | 2026-11-28 | Terms shared with the NDS Kenpuuchou project | Occult Research Society / Occult Club / Reiken; Arsene Lupin / Phantom Thief Lupin | Owner picked "Occult Research Society", then changed it to "Occult Research Club", for オカルト研究会 (short 霊研 stays Occult Club; EXE map label kept as Occult Club for space) and "Phantom Thief Lupin". Same in both repos. |
