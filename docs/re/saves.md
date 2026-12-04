# Content unlock: the 剣風帖 (Kenpuuchou) save, and the unlock-everything card (2026-12-04)

Player-facing version of this (menus, step by step, troubleshooting): `docs/play-guide.md`.

Most of the fan disc is gated on a **Tokyo Majin Gakuen: Kenpuuchou (SLPS-01432) save** being on the card.
This file records the conditions (Japanese guide + EXE), the memory-card layout, `tools/debug/unlock_card.py`,
and what was verified in the emulator.

## Conditions

From the Japanese guide (ameblo "ゲーム大好きな人のブログ", 東京魔人學園剣風帖の攻略, section ⑩朧綺譚):

| Room | Content | Requirement |
|---|---|---|
| 弓道場 Archery Range | 30-question quiz | none |
| 講堂 Auditorium | character gallery, newspaper | none |
| 奏楽堂 Music Hall | BGM + voice lines | none |
| 3-C | 櫻之杜: the 剣風帖 endings / graduation | 剣風帖 data from 外伝壱 on (i.e. post-final-chapter) |
| 生物室 Biology Room | 綺譚: 第零話+第壱話 and 外伝参〜七話 (S27-S33) | any 剣風帖 data; **第零話** needs final-chapter data, **疵** needs data that saw Christmas with Maria-sensei |
| 旧校舎 Old School Building | 旧校舎, 真旧校舎, 螺旋洞 | 剣風帖 data from 第参話 on |
| オカルト研 Occult Club | 感情値 / エピローグフラグ editor | any 剣風帖 data, but the editor appears only after 螺旋洞 is cleared (guide: "螺旋洞をオールクリアすると…変更できるようになる") |

The EXE carries the two chapter thresholds as messages and checks, and the room menu prints them when the
selected card slot fails:

| Address | Content |
|---|---|
| 0x80011010 | 櫻之杜は外伝壱以降の剣風帖データでしかプレイできません！ |
| 0x8001104c | 旧校舎は第参話以降の剣風帖データでしかプレイできません！ |
| 0x800110cc | 東京魔人學園朧綺譚の外伝データがありません！ |
| 0x800281cc / 0x80028240 | the two gates: room 5 (旧校舎) rejects the loaded save when chapter < 2; room 0 (3-C) rejects it when chapter < 0x17 (23). Chapter = the loaded state's +0x34 (0-based) |
| 0x80010ec8 | 東京魔人學園剣風帖外伝　外伝データ　メイン画面で２コンのＬ１ (a debug label: pad-2 L1 at the main screen opens the 外伝データ screen) |

Save files on the card (docs/re/save_layout.md): `BISLPS-01432_NN` = Kenpuuchou scenario saves (read only, one
file per slot; `_00` in practice), `BISLPS-01432_S` = Kenpuuchou system data, `BISLPS-02015_S` = Oboro system
data, `BISLPS-02015_D` = Oboro between-part save.

A Kenpuuchou scenario save block is an 8 KB save header and then the **same 0x13F8-byte game-state struct** the
engine uses here (+0x34 chapter, +0x72 part, +0x11F4 64 x 2 bytes of 感情, +0x1274 0xAA x 2 bytes of
flags/epilogues, written back by 0x80049A80). Loading one replaces the state struct: `0x80049278`/`0x800492A4`
initialise it from the tables at 0x800FC7D8/0x800FC830, and the room's Load screen (mode 1, 0x8002A3C4) reads
`\BISLPS-01432_%2.2d` via 0x8002A22C and 0x8001A8D4.

## The unlock card

`python -X utf8 tools/debug/unlock_card.py work/saves/unlock_all.mcd --knp <card with BISLPS-01432_00>` builds a
128 KB card holding

1. `BISLPS-01432_00` - a Kenpuuchou save at the final chapter (26), copied byte for byte from the sister repo
   (`tokyo-majin-gakuen-kenpuuchou-psx/work/qa/gfx2/26_1/memcard1.mcd`; `work/qa/portraits/save26` is NOT the
   final chapter - it loads as +0x34 = 25 and 第零話/疵 then never dispatch),
2. `BISLPS-01432_S` - its system data (kept so the card looks like a real Kenpuuchou card),
3. `BISLPS-02015_S` - Oboro system data (from `work/saves/sys_fresh.mcd`) with the three movies unlocked
   (0xEB-0xED = 1).

Do **not** set 0x0C-0x11F to 0xFF: the guild says it "loads fine", but room transitions then draw broken CGs
(`--all-ff` keeps that option). The gallery/sound/story flags there are still unmapped.

Verified 2026-12-04 on `build/tmgok_en.cue` (PCSX-Redux 32344, card in slot 1, no Oboro save):

- 3-C -> 櫻之杜 -> loads the card's save and plays S34_1 (graduation blackboard, R1 prompt), state part 0x5D /
  chapter 0x21.
- 生物室 -> 綺譚 -> "Load Kenpuuchou" shows the save as *Final Chapter / Sakura Grove* -> loading dispatches
  part 0x48 / chapter 0x1A and S27_1 plays ("[Male Teacher] All right, that's it for today.").
- 生物室 with the dispatcher's story patched to 5 (`tools/debug/warp.lua ACT=1 G40=5`) dispatches part 0x5A /
  chapter 0x20 and **S33_1 (疵) plays** ("I can hear the blood running down, drip, drip."), so the
  Christmas-with-Maria condition is satisfied by final-chapter data.
- 旧校舎 -> menu *Old School / Spiral Cave / Save / Back* (the chapter gate passes).
- オカルト研 -> menu *Fortune / Back* (the 感情値/エピローグフラグ editor needs 螺旋洞 cleared first).

Open here: the 螺旋洞 all-clear editor (needs a cleared 螺旋洞 save, i.e. `BISLPS-02015_D`, still unmapped), and
the gallery/sound unlock flags in `BISLPS-02015_S` 0x0C-0x11F.

Note when booting a run with the card: the card has system data, so `tools/routes/hub.txt`'s "start without
system data?" answer (left + circle) shifts every later press; take a hub savestate first and drive the room from
it (see `work/qa/e31`).
