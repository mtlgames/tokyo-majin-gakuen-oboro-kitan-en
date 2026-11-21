# Graphics text survey

Scope: translate all (D5); keep a Japanese logo only where no official English version exists.

Method (2026-11-22): `tools/tim.py sweep work/gfx/sweep <Kenpuuchou disc1 DATA> <disc2 DATA>` renders every TIM in
DATA2 whose pixels are **not** on the Kenpuuchou discs (1,472 TIMs, 62 sheets; numbers below are its `index.tsv`
numbers). TIMs shared with Kenpuuchou are already surveyed and redrawn in the sister repo (its `docs/re/graphics.md`,
`script/bgtext.json`, build): reuse those by pixel hash. Sheets 000-011 and 060-061 viewed at 208x160 tiles; the
gallery range 270-1439 viewed at 104x80 (`tools/timsheet.py`, `work/gfx/compact/`). Not yet surveyed: STR videos
(TOMA1/TOMA2), VRAM-only UI (SYSTEM.TIM sheet, EXE 8-px font), MAP.ARC CELL entries.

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
