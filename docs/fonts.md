# Fonts

Every font or glyph sheet the build reads ends up inside the released patch, so its licence must allow that. One row
per file; a font with no known licence doesn't go into a release.

| File | Source (URL, version) | Licence | Redistributable in a patch | Used for | Changes made |
|---|---|---|---|---|---|
| `font/latin.txt` | drawn for the NDS Kenpuuchou sister project (same author), via the PS1 sister repo | MIT, same as repo | yes | dialogue letter pairs (glyphs.py) | copied as is; build drops blank row 0 for the 11-row PS1 glyph |
| `font/LiberationSansNarrow-Regular.ttf`, `-Bold.ttf` | Liberation Fonts (via the PS1 sister repo, from the NDS repo) | GPL-2.0 (`font/LICENSE-Liberation.txt`; Liberation 1.x also grants a font exception, not in that file: verify before release) | yes, as rendered glyphs | picture text (tools/bgtext.py): banners, notices, portrait titles | - |
| `font/Anton-Regular.ttf` | https://github.com/googlefonts/AntonFont (via the PS1 sister repo) | OFL 1.1 (`font/LICENSE-Anton.txt`) | yes, as rendered glyphs | card titles (tools/bgtext.py) | - |
| `font/PatrickHand-Regular.ttf` | https://github.com/google/fonts/tree/main/ofl/patrickhand (1.003, via the PS1 sister repo) | OFL 1.1 (`font/LICENSE-PatrickHand.txt`) | yes, as rendered glyphs | handwriting in pictures (tools/bgtext.py) | - |
| `font/texgyrepagella-bold.otf` | TeX Gyre Pagella, GUST (via the PS1 sister repo) | GUST Font License 1.0 (`font/LICENSE-TeXGyre.txt`) | yes, as rendered glyphs | dates, poems (tools/bgtext.py) | - |
| `font/reserved.txt` | generated (`tools/jpinv.py --reserved`) | - | n/a | kanji the pair codes must not take | - |
