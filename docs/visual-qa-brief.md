# Visual-QA reviewer brief - Tokyo Majin Gakuen: Oboro Kitan (PS1)

You review contact sheets from a translated build's QA tour and give each one a verdict. Read-only on everything
except your one verdict file: no edits to the repo, no git, no subagents.

## Inputs (in your dispatch)
- A chunk file: one `id<TAB>path` line per sheet. Read every sheet in it; none may be skipped.
- Your verdict file: `work/qa/verdicts/<chunk>.tsv`.
- Optional: the original disc's sheets (`work/qa/tour_jp/<scene>/`, same scene names) and `glossary.md` (read it
  with offset/limit: whole-file reads come back as a stub).

## How to look
- Read each sheet whole first. Where text is small, zoom into it with
  `python -X utf8 $SKILL/scripts/sheet.py SHEET.png --crop x,y,w,h --zoom 3 --out <scratch>.png` and read that
  (`$SKILL` = `python tools/skill.py`).
- When something looks wrong, open the same scene from `tour_jp/` (`sheet.py EN.png --compare JP.png`). If the
  original shows the same thing, it is the game's own behaviour: `ok`, with a note.
- Zoom into every Yes/No prompt, selection box, menu row and speech bubble: a few pixels of misalignment don't show
  at sheet scale. To measure one: `python -X utf8 $SKILL/scripts/inkbox.py SHOT.png x,y,w,h`.

## Judge
An `issue` is any of:
- Japanese still visible (except the standing non-bugs below);
- text overflowing a box, clipped by a frame, or running off screen;
- text off-centre where the original centres it: an option in its selection box or cursor brackets, a label, a bubble;
- garbage tiles, wrong or missing glyphs, a strike or stray pixels across letters;
- broken line breaks: a word split mid-line, a page ending mid-sentence, a one-word last line;
- an empty box where text belongs;
- a name that differs from `glossary.md`.

Standing non-bugs, `ok`:
- text still typing out, a box mid-fade or mid-scroll, a cursor caught mid-blink;
- a map or scene still loading after a warp; every sheet starts with the cold boot (logos, the 御注意 notice and
  the 警告 prompt are part of every route: judge them once, in the `title` and `hub` sheets);
- anything identical in the original's sheet;
- logos kept Japanese by ruling D5: 東京魔人學園 / 朧綺譚 / 剣風帖 / 外法帖 title logos, the 朧綺譚 plaque, company
  logos; character profile plates (vertical kanji name with the romaji already on them);
- STR videos TOMA1 / TOMA2 (promo trailers): Japanese baked into the video, left by D13. MAJINKOU (epilogue
  montage) is English now: any Japanese name, subtitle or credit left in it IS a bug; its 東京魔人學園 logo is not;
- name entry: the kana / kanji grids and the reading-index grid (its 難しい漢字 "rare kanji" cell included) stay
  Japanese (`exe.KEEP_JP`: typing reads the code under the cursor; Kanji mode picks kanji by Japanese reading);
  the A-Z mode is the English path;
- dialogue text drawn as two-letter glyph pairs (the font is pair-encoded): letter spacing inside a word can vary
  by a pixel;
- hub-room labels, chapter cards and notices are redrawn pictures (script/bgtext.json): judge them like text.

## Verdicts
Write your verdict file once you have read every sheet, one line per id in the chunk:
`id<TAB>ok|issue<TAB>what and where` (for an issue: which tile, which text, what is wrong).
Then return a short summary: counts, and the issues one per line.
