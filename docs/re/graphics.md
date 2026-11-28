# Graphics text survey

Scope: translate all (D5); keep a Japanese logo only where no official English version exists.

Method (2026-11-22): `tools/tim.py sweep work/gfx/sweep <Kenpuuchou disc1 DATA> <disc2 DATA>` renders every TIM in
DATA2 whose pixels are **not** on the Kenpuuchou discs (1,472 TIMs, 62 sheets; numbers below are its `index.tsv`
numbers). TIMs shared with Kenpuuchou are already surveyed and redrawn in the sister repo (its `docs/re/graphics.md`,
`script/bgtext.json`, build): reuse those by pixel hash. Sheets 000-011 and 060-061 viewed at 208x160 tiles; the
gallery range 270-1439 viewed at 104x80 (`tools/timsheet.py`, `work/gfx/compact/`). STR videos, SYSTEM.TIM, battle
maps (MAP.ARC CELL) and EFFECT/UNIT sprite sets: sections at the end (2026-11-22).

## Redraw status (phase 8)

`tools/bgtext.py` (sister port) + `script/bgtext.json`, applied last in `build.py` by pixel match (every copy).
- 144 sister screens re-keyed by `tools/debug/gen_bgtext.py` (sister pixels found on this disc; output byte-equal
  to the sister build, so its in-game QA carries over).
- Own (no `"sister"` key, `tests/test_insert.py::test_bgtext_own_screens`): date/time cards, the 6 chapter cards
  and 6 save portraits, 7 boot 御注意 notices (`box_sets.notice`), memory-card / controller / mouse warnings,
  victory/defeat verses, 7 battle-start cards, Press Start, title reading strip 1450, chapter labels 1375-1380,
  Kenpuuchou ad strip. Layout helper: `tools/debug/inkbands.py KEY --kind K` (letter bands per row).
- Room backgrounds (`"rooms"`, `bgtext.rooms()`): each room menu label's unselected look is the Japanese baked
  into the room art in dark glyphs (the white label sprite is drawn over it only when selected). Diffused away,
  the sprite's English drawn there in the glyphs' dark; positions `at` from `tools/debug/roomshadow.py`.
- Graduation blackboard (TIM 153, `EX/S34_1.ARC@0x1000`): the sister's S26_1 board boxes, same layout (2026-11-25).
- SYSTEM.TIM 6-px glyphs at y 56 (`build.SYSTIM_GLYPHS`): 月 x216 -> "/", 日 x224 and 型 x232 blank, so the status
  header reads "1/ 1" over "A" (a drop icon for 型 read as a spade once the game's shadow was added).
- Hub school map (day, TIMs 1328-1330): the 7 room labels baked dark under the label sprites, as the rooms:
  `"rooms"` entry `map_day` with `"grid"` (2x2 tiles). The night map (1338-1341) has none.
- Spiral-cave card 0x57d000: `banner` with `ink_boxes` (ink = CLUT entries found only inside the boxes; wiped by
  inpaint, its own per-row gradient kept): "Achieve the Victory Goal" / "Spiral Cave".
- Crossover skit shots (21 TIMs in EX2/S36_1-3, reached from the kyudo-room Quiz): `"skits"` block, expanded by
  `bgtext.skits()`: 【tag】 and Japanese rows wiped, English from COMBO-087..112 drawn at the game's rows. Marie /
  Alan shots keep their baked English dialogue (tag only).
- In-story art (2026-11-27): school plate 17 + grey copy 1311 (`boxes`, inpaint kind `print` = max channel <= 60,
  "ASUKA ACADEMY / HIGH SCHOOL"), dojo sign 36/38 (`photo`, "KENBUKAN"), flyer 92 headline (`photo` with the new
  `angle`, diffusion over the tilted headline band: "8th Ouran Academy High / Culture Festival Notice"; body print
  stays, illegible). Kept as illegible print (D5): map 29 (2-kanji blobs ~8 px, unreadable even at 7x zoom),
  80x56 gallery thumbnails 981/1199/1200/1274/1283.
- Copies: the build swaps a picture's pixels in every ARC under DATA2 (0.2 s). Only scanning files that hold a spec
  key left the dojo sign's copy in EX/S27_2.ARC@0x37000 Japanese (part_end, 2026-11-27); copies of 36/38 also sit
  in S27_3@0x1000, S27_4@0x25000/0x37000.
- Left: kanji tile sets 1381-1384 and grade seals 1454 (use not found: not in the quiz's question/skit path, the
  kyudo menu (Quiz / Save / Back), the tour or the textcover runs; 2026-11-28: treated as unused), STR videos.

## New picture text (sweep number, file)

| What | TIMs | Japanese | Notes |
|---|---|---|---|
| Date cards | 16, 30, 33, 39, 69 (S27_1/S27_4) | 1997年12月15日..19日 | red on black |
| Time / place cards | 70 (S27_4), 71 (S28_1) | 三ヶ月後; 1997年 東京――秋 | |
| Chapter cards (full screen) | 57 S27_1, 82 S29_1, 97 S30_2, 118 S31_1, 123 S32_1, 141 S33_1 | 第零話 龍之刻; 外伝参 真心; 外伝四 雨月; 外伝伍 月下之花; 外伝六 厄日; 外伝七 痕 | red brush |
| Chapter portrait cards | 247-252 (SYSTEM) | same six titles under portraits | white text on art |
| Chapter title labels | 1375-1380 (SYSTEM) | 龍之刻 真心 雨月 月下之花 厄日 痕 | menu labels |
| Crossover skit screenshots | 206-208, 210-213, 215-217, 219-225, 227-230, 232 (S36_1-3) | 【name】 tag + 1-2 dialogue rows baked into the shot (some already English: "I never pardon...", "ASH STORM") | redraw text band per shot |
| Battle-start cards | 259-266 (SYSTEM) | place + 勝利条件 / 全ての敵を倒せ / 必須を倒せ / 螺旋洞 / 勝利条件を達成せよ | sister did 40 such cards (plaque refill) |
| Victory / defeat verses | 234-236 (SYSTEM) | 勝鬨之祝詞 / 黄泉国行之詠 verses; 獲得金 報奨金 合計; 勝利条件達成!! | sister did 1437-1438 |
| Memory-card warning | 233 (SYSTEM) | 警告 メモリーカードがささっていないのでセーブ・ロードは行えません | + 朧綺譚 logo |
| System-data notices | 1464-1470 (SYSTEM) | 御注意 朧綺譚のシステムデータがありません... (7 art variants) | seen at boot (`work/qa/boot1`) |
| Controller warnings | 1460-1463 (SYSTEM) | 警告 コントローラがささっていません / マウスではプレイ出来ません | 1459 is already English (WARNING) |
| Press Start | 1447 (SYSTEM) | スタートボタンを押して下さい (vertical) | title screen |
| Copyright strip | 1448-1450 (SYSTEM) | ©1998 Asmik Ace (EN), SHOUT DESIGNWORKS (EN), 1450 Japanese line | check 1450 |
| Kenpuuchou ad | 1458 (SYSTEM) | 続きは、東京魔人学園剣風帖でお楽しみ下さい | + 剣風帖 logo |
| Room / menu labels | 1313-1320, 1342-1372, 1388-1389 (SYSTEM) | 3-C 生物室 講堂 奏楽堂 弓道場 旧校舎 オカルト研 職員室 (with ruby); 桜之杜 戻る 綺譚 ロード 観る 聴く 問題 セーブ 螺旋洞 占う 設定; 真神學園視聴覚室 | hub (school map) menus |
| Kanji tile sets | 1381-1384 (SYSTEM, 256x256 4bpp) | grids of kanji (京 魔 獣 行...): likely a quiz/puzzle mode (問題) | trace use first |
| Grade seals | 1454 (SYSTEM) | 可 優 ... in red seals | quiz/result stamps? |
| Map with labels | 1328-1331, 1338-1341 (SYSTEM) | school map tiles with room names + 朧綺譚 blocks | day / night |
| In-story art | 17/1274/1311 school plate 明日香学園高等学校; 29 hand-drawn map; 36/38 剣武館 dojo sign; 92/1283 王蘭学院 culture-festival flyer; 153 graduation blackboard (卒業おめでとう...); 981 business card; 1199/1200 newspapers/photos | decide per item (sister translated blackboard, card, letters; left illegible print) | |

## Logos (keep Japanese unless an official English logo exists, D5)

246, 305, 1321 朧綺譚 plaque/logo; 1446 東京魔人學園 title logo; 1054/1082 東京魔人學園剣風帖; 1387 東京魔人學園外法帖
logo; 1453 魔人プロジェクト; 73 hanging scroll (calligraphy).

## No text / already English

Character art and CGs (gallery 270-1439 except the rows above), brush-stroke pieces 1390-1439, sketches 1455-1457,
company logos 1451-1452 (English). **Character profile plates** (256x256 4bpp: 306 348 428 462 537 550 568 597 622
634 648 662 688 718 746 758 767 779 791 809 823 832 843 848 861 900 936 972 994 1010 1025 1231): vertical kanji
name with the romaji already on the plate (e.g. "Kyouichi Houraiji") and a kanji numeral strip (壱..拾 = gallery page
digits). Decide in the graphics phase whether the romaji suffices (NDS repo kept plates with romaji).

## STR videos (`tools/strframes.py`, 1 fps frames in `work/str/`)

Both new videos are promo trailers with text baked into the MDEC frames (not TIM overlays). Where the game plays
them is not traced yet (likely the hub's 観る "watch" menu or attract mode). `MAJINKOU.STR` is shared with Kenpuuchou
(the sister repo left it as is).

| Video | Length | Text |
|---|---|---|
| TOMA1.STR | 227 s | Gehouchou (外法帖) preview: vertical red 風水―― narration over a book (f25-f40, 8 columns); credits アスミック・エース エンタテインメント, シャウト・デザインワークス, 魔人プロジェクト; tagline 陽と陰のジュヴナイル; captions 幕末の世に吹き荒れる / 剣戟の嵐 / 宿星に導かれ / 江戸に集う / 《魔人》たち / 今語られる真神に眠る《力》の謎 / 壮大なる 東京魔人學園 伝奇絵巻 その源たる物語―― / 遙き幕末の世へ――; 監督 今井秋芳; character names with ruby (蓬莱寺京梧, 桜井小鈴, 美里藍, 醍醐雄慶); 東京魔人學園外法帖 logo; すべては、此処から始まる―― |
| TOMA2.STR | 267 s | Kenpuuchou promo: live-action Tokyo night; credits line (f5-f13); long vertical red narration, ~10 columns (f17-f60); character names with ruby (蓬莱寺京一, 桜井小蒔, 醍醐雄矢, 美里葵); kanji terms 外法 宿星 陰陽 菩薩眼 黄龍 龍脈 鬼道 真神; 東京魔人學園剣風帖 logo |

| MAJINKOU.STR | 262 s | Kenpuuchou epilogue montage, played in S34_2 (part 5E) before "The End" and as title idle: green-tinted portraits, each with a name caption (織部 雪乃 ...) and 1-2 subtitle rows of the character's line (`〔雪乃〕...`); frames `work/str/MAJINKOU-sheet*.png` |

**MAJINKOU done (D13, 2026-11-28):** `tools/strsub.py` (jPSXdec v2.0 in `tools/jpsxdec/`, Java 8+):
`decode` (3935 frames, 15 fps, 320x224 -> `work/str_en/MAJINKOU_frames/`), `scan` (caption timing: names = bright
strokes y 96-126; subtitles = strokes above their 7x7 median in y 166-196, split into pages where the ink dips),
`crops` (zoomed sheets to transcribe), `render`, `build` (whole-frame `<replace>` per changed frame; `<partial-replace>`
halved the new blocks' contrast). Layout: name caption beside the portrait (white, fades), subtitles typed in at y 169
(row 2 at 184) under the portrait, x 21/14 (portrait left) or 127/128 (right); the closing Misato scene uses bigger
rows at y 188/208 with ruby (`big`); `rub` = a row with ruby above it. English subtitles type at the JP's pace (share
of the JP row's inked width), over the JP median-filtered away and darkened; names lose only their strokes (15x15 20th
percentile background) so the portrait edge stays. Rects in `script/str/MAJINKOU.tsv` are hand-fixed (picture specks
widen the scan): `scan` refuses to overwrite it. build.py calls `strsub.english()`, cached by a stamp of the TSV + tool.
The lines are Kenpuuchou first-meeting lines: most match the sister repo's script verbatim (English reused).
TOMA1/TOMA2 stay Japanese (D13).

## SYSTEM.TIM (VRAM UI sheet, 256x256 4bpp)

Byte-identical to Kenpuuchou's `DATA/SYSTEM.TIM`, which the sister build leaves unchanged. Holds: two ASCII fonts,
the 8-px hiragana/katakana font (unit card names etc.), digit sets, 月 日 date glyphs, AP / Lv. / EXP. labels,
window frames, arrows and status icons. No label text to redraw beyond what the sister handled in its EXE/font work
(its D22/D24/D29 on 8-px names).

## Battle maps (MAP.ARC CELL + @MAP, `tools/cellmap.py`, renders in `work/gfx/maps/`)

66 maps (54 not byte-identical to Kenpuuchou's). Format in `docs/re/disc.md`. Mostly scenery. Japanese seen:

| Map (CELL entry) | Text |
|---|---|
| 4 boxing gym | wall banner 打倒！○○高校!! (legible) |
| 32 construction site | banner 黒竜建設 (large), wall 安全第一, 工事 sign, small notice boards |
| 28, 192 dojo | small framed plaques / calligraphy |
| 36, 180, 196 abandoned room | graffiti scrawl (mixed kana / Roman letters) |
| 100, 132, 148 night streets | shop signs (クリーニング, カラオケ, 2000円 ...) |
| 76 rooftop / heliport | vertical building-name sign |
| 16, 228 ... alley | Roman-letter graffiti (no change) |

Default (matching the sister and NDS repos, which left environment print): translate the two legible story
banners (4, 32) if their tiles redraw cleanly, leave ambient shop signs and graffiti.

## EFFECT.ARC / UNIT.ARC

`1MTA` / `0MTA` sprite-animation sets, no TIMs and no SJIS. EFFECT: 159 of 162 entries differ from Kenpuuchou's by
under 1% of bytes (3 extra). UNIT: character battle sprites (its one TIM was in the sweep). No text expected;
confirm in the battle QA tour.
