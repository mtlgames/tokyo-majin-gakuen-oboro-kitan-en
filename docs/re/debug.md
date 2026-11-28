# Debug tool: game flow and warp (phase 2)

All addresses verified on this EXE (`SLPS_020.15`, original disc) on 2026-11-22.

## Game flow

- **gp = 0x801068D0** (set at 0x800B662C). Game state struct pointer at **0x80108234** (`lui 0x8011; lw -0x7DCC`):
  `+0x72` scenario part (u8), `+0x34` chapter (u8, scenario file number - 1).
- **Scenario loader 0x8006B4AC** (called from mode-0 init 0x8006AA40): part < 0x5F -> `\DATA2\EX\S%s.ARC`, else
  `\DATA2\EX2\S%s.ARC`; name = table 0x800FD778[part - 0x48] (`27_1` .. `36_3`, 37 slots, 14/17/20 empty).
  Mode-0 update 0x8006AA80 increments `+0x72` when a part ends (27_4 -> 28_1 etc.).
- **Main loop 0x80020B0C**. Mode `gp+0x16BC` (0x80107F8C): init table 0x80010D04, update table 0x80010D6C
  (18 modes). Mode 0 = scenario. The hub (school map) runs inside the loop, not as a mode.
- **Hub**: `gp+0x34` (0x80106904) = room under the cursor / entered: 0 3-C, 1 生物室, 2 講堂, 3 奏楽堂, 4 弓道場,
  5 旧校舎 (down from 3-C), 6 オカルト研 (right), 7 職員室 (right, down). Room menu option -> `gp+0x1690`.
- **Hub dispatcher 0x800211AC** (`lw v1, 0x34(gp)`, table 0x80010D4C, rooms 0-6):
  - 0 -> part 0x5D (34_1), chapter 0x21 (桜之杜; needs a Kenpuuchou save in game)
  - 1 -> `gp+0x1690` != 0: mode 3 (ロード); else `gp+0x40` story: 0 -> call 0x80049658 (new-game init), part 0x48
    (27_1), chapter 0x1A; k = 1..5 -> part 0x4B + 3k (29_1, 30_1, 31_1, 32_1, 33_1), chapter 0x1B + k
  - 2 -> mode 8 (観る), 3 -> mode 7 (聴く)
  - 4 -> part 0x6A + `gp+0x3C` (36_1..36_3), chapter 0x23
  - 5 -> `gp+0x1690` 0: mode 0x11 (旧校舎), 1: mode 0xB + `gp+0x16D4` = 1 (螺旋洞), else nothing (セーブ is in room)
  - 6 -> mode 0xC (占う)
  - `gp+0x34 == 8` is handled before the dispatcher (0x8002106C, calls 0x80024730).
- **Modes seen** (by entering each through the patched dispatcher, `MODE=`): 0 scenario, 1 剣風帖ロード
  (Kenpuuchou save), 2 battle, 3 load / between-part save board, 4 party screen + message, 5 shop (如月骨董品店),
  6 旧校舎 list screen, 7 聴く, 8 観る, 9 per-character CG grid, 10 真神新聞, 11 螺旋洞, 12 占う, 13 black (needs
  context), 14/15 save board steps, 16 魔人學園 list screen, 17 旧校舎.
- **Movies**: table 0x800F9284 (stride 0x1C: MAJINKOU, TOMA2, TOMA1), played by 0x80022570. The title (0x80025E08)
  times out after ~3600 frames; then the main loop plays movie `gp+0x16C8` (0x80107F98) if system data
  +0xEB+idx is set, trying the next one otherwise. A fresh game has none unlocked, so the title just waits.
- **Ending**: 34_2 ends on the 東京魔人學園剣風帖 完 card, then a system-data save prompt. No credits roll was seen
  in S34; the TOMA movies carry the staff credits.
- The S35 parts (0x5F-0x69) are set by the dungeon code (`sb 0x72` at 0x80021BE0 / 0x80021C68 ...), not by the hub.

## Warp (`tools/debug/warp.lua`, driven by `warp.py` + `scenes.tsv`)

The route boots cold to the hub (`tools/routes/hub.txt`), opens 講堂 and confirms 観る. warp.lua rewrites the
dispatcher's loads in RAM once the EXE is loaded (checks the original words first, fails if they differ):
`0x800211AC lw v1,0x34(gp)` -> `addiu v1,zero,ACT`, and likewise the `gp+0x40`, `gp+0x3C`, `gp+0x1690` loads at
0x80021238 / 0x8002128C / 0x800212D8 / 0x80021218 / 0x80021300. The game then sets part, chapter and mode itself, so a
chapter enters the way it does in game (27_1 plays its red vertical prologue). Optional PART/CHAPTER replace
`+0x72`/`+0x34` the frame the dispatcher writes them (~280 frames before the loader reads them) for later parts.

- Why a code patch: writing `gp+0x34` every frame breaks the room menu (the room code reads it), and an exec hook
  (`L.on_exec`) needs `--debugger` (interpreter, ~6x slower; a cold boot to the hub is ~12,900 frames). The patched
  block is first compiled when the dispatcher first runs, after the patch, so the dynarec sees the new code.
- Dialogue advances with R1 (circle does not); `warp.py` mashes R1 after the route for scenario scenes.
- Lua bit ops in PCSX-Redux are signed 32-bit: compare words after normalising to unsigned.
- `--mash "a,b,c"` (warp.py) presses each key set in turn, one per 60 frames; `--probe X.lua` adds a Lua probe.

## Script interpreter and text read log (2026-11-28)

- The mode-0 interpreter **0x8006F560** walks the scenario script *text* itself (the ARC's text entry, CRLF lines):
  G = [0x80108410], A = G + 0x10000; pointer = [G+0x21790] (entry base) + [[A+0x56B8] + 4*h[A+0x56DE] + 4] (label
  block) + [A+0x56C0]. Opcode = byte - 9, jump table 0x80013FF8 (0x70 entries): line letters are commands.
- `o` + letter (case 0x6F at 0x8006F6CC) opens an input screen: first frame 0x8008AD50(letter), then 0x8008C858 each
  frame until done. In S27_1: `on` name, `or` reading (lines 234/392, after 名前は？ / あなたは？), `oa` (241/516),
  `op` birthplace (958), `ob` birthday (961). Name entry draws via 0x8008F054 (削除/取消/決定/終了 labels).
- `tools/debug/scriptpos.lua` logs `POS frame part offset bytes` whenever that pointer moves; `tools/debug/scriptcover.py
  LOGDIR` maps offsets to message ids (by line) and writes `cover/log.txt` TEXT keys + `work/qa/cover/strings_scn.tsv`
  for the skill's `textcover.py`. Waiting dialogue parks the pointer on its line, so each shown message is logged.
- Name entry (scene `name_entry`): Start = Done; mashed circle types the grid char under the cursor.
- Opcode = line byte - 9 into 0x80013FF8; 93 of 112 entries = text (0x80070ED4). `/` (0x8006F610) = comment line
  (skips to CR; dev notes like `/14マリア...`); CR (0x8006F5FC) skips 2 bytes, so a lone `\r` is NOT a no-op; `>`
  (0x8007077C) ends the block (back to the flow, which picks the next label by flags); `i` (0x8007014C): `in` jump
  (`in999` restarts S34_2), `ig`, `ic`, `il`. Flow labels: RAM table [A+0x56B8], word 0 = count (= the flow's u16
  count), word 1+i = text offset; h[A+0x56DE] = current label (flow labels outnumber text blocks: S34_2 328 vs 59).
- Coverage helpers: `scriptpos.lua` sets `MASH_OVERRIDE` while the pointer is parked on an `o?` input line, and
  warp.lua's mash then presses `INPUT_MASH` (circle, start, circle, left, circle: one letter, Done, Yes) instead, so
  S27_1's five input screens pass unattended. `textwalk.lua` (coverrun `--walk`) rewrites in RAM every `>` but the
  last, and every `in` line, to `/`, so the interpreter runs the whole text from the first block entered whatever the
  flags (affection epilogues in S34_2 etc.). Story then makes no sense and flow-driven choices are skipped.
- S34_2 part 5E runs a few blocks then MAJINKOU.STR (the epilogue montage, name captions + subtitles baked into the video, English since D13; was
  video: status "Waiting on the user" STR item), then 5F "The End", then the title flow re-enters part 5D (S34_1).
- Game over: `tools/routes/gameover.txt` from `work/states/battle.sstate` made on the build under test (End Turn;
  Kyouichi survives at 42/100, the game over is the "Limit: 1 turn" goal). **Turn counter = GS+0x42E** (u8): pin it
  with `poke.lua --var "POKE='GS+0x42e:1:1'" --var POKE_FROM=2400` and the battle goes on (turn 2 has the dogs
  adjacent: `emu.py ... --route tools/routes/gameover.txt --frames 9400 --state-out work/states/battle_t2.sstate`).
  Battle HP display word for Kyouichi: 0x80143B16 (this battle only). Every spiral-cave battle (`spiral` scene: Q1-Q10,
  down + circle, circle at the 闘技之間 card) is a cast/goal preset: Q8 Kyouichi/Misato/Komaki/Daigo, Q9
  Takamizawa/Fujisaki/Fuyou (the cast of COMBO-085 妖華三方陣), Q6 Misato/Komaki. Unit menu: circle on the active
  unit; triangle = system menu (Unit List: square = select unit). Move: up/down/left/right walk one tile (AP), circle
  confirms, then a facing. Technique window: left/right cycle cards (Takamizawa's 4th card "10" = Nitro, a 3-person
  technique, not a 方陣技). The 方陣技 command never showed with the three adjacent (unknown trigger: formation shape?
  learned flag?). The poem TIM loads at death, but EXE strings (Retry prompt) live in the state's
  RAM. The poem sits right of the shrunken battle view (x 8-188, y 15-145); the JP-width Retry box reaches x ~226.
- **Combo (方陣技), RE'd 2026-11-28:** the command menu (table 0x800F9938: Move/Skill/Combo/Item/Status/Wait) skips
  Combo unless `gp+0x17FC` = 0x80047E88(active unit `gp+0x17F4`) is set. That walks the actor's 8 neighbour tiles for a
  **centre unit whose character record byte 0 lacks 0x80 (an enemy: allies carry 0x90, enemies 0x40)** and +0x5A >= 2,
  then per combo (table 0x800F9B68, 37 x 11 B: member count, generic count, 8 char ids, neighbour mask) 0x80047BD0
  counts members (record byte 0 without 0x40, +0x5A >= 2, unit +0x270 & 0xBE = 0, char id +0x59 in the list) on the
  centre's masked tiles; count = byte 0 -> the combo is offered. So a combo = members surrounding one enemy. Mask 0x5A
  = the 4 "orthogonal" tiles: (x+1, y-1+o), (x-1, y-1+o), (x+1, y+o), (x-1, y+o), o = x & 1 (staggered grid; 0xFF adds
  (x, y-1), (x, y+1), (x+-2, y)). Combo i speaks SYSTEM entry 82+i (COMBO-0(82+i)). Units: [0x80108318] stride 0x29C,
  count [0x80108280], +4 char record, +0x258/+0x25A tile. `tools/debug/units.lua` dumps them and moves them
  (UNITPOS); from `work/play/sp3/0017.sstate` (spiral Q9, Takamizawa's technique window) `UNITPOS='0:17:20;7:18:21'`
  then cross, down, circle = Combo -> "Mystic Bloom Formation" (`work/states/combo_menu.sstate`), circle x3 = the
  cut-in. Poking the char ids (0x801441ED=12, 0x80144389=13) gives combo 4 (Oribe sisters, COMBO-086).
- **Victory (poem), 2026-11-28:** HP = character record **+0x18E** (u16); dead = record +0x5A = 0. From
  `work/states/combo_menu.sstate`: `emu.py build/tmgok_en.cue --state-in work/states/combo_menu.sstate --route
  tools/routes/victory.txt --frames 6000 --script tools/debug/enemyhp.lua --var ENEMY_HP=0 --var KILL_EXCEPT=7` (every
  enemy but the combo's centre unit 7 marked dead, the combo kills it) -> "Song of Victory" poem ~f3900
  (`docs/boxes/victory_poem.png`), then the spiral Q list. HP 0 alone does not kill (the battle goes on).
- **Equip list (status 装備変更), 2026-11-28:** 0x80030604 lists GS+0x13C8: 24 x {weapon type, 1-based index in that
  type}, shown when type = the character's record +0x32 (Hiyuu 8 = gauntlets, type 0 = swords: index = item id + 1).
  Poke both (and the record's type, 0x8014381E for Hiyuu) to stock any weapon (`work/qa/stress_items`). GS+0xEAC
  (bags by type, 20 x {?, count}) is the shop's stock, not the equip list.
- **Credits roll, RE'd 2026-11-28:** the hub menu loop 0x80022978 (state `gp+0x168C`) counts idle frames in
  `gp+0x16C4`; at 0x2A31 (~3 min, no pad-1 input) or a pad-2 press it fades to state 5 = 0x80025C0C, which loads
  SYSTEM 496 (0x80069918) and rolls CREDITS-00 (red roles) with one profile chunk = 2 + rand() % 5 (rand 0x800B7068
  at 0x80069A00). From a fresh `work/states/hub.sstate` the load comes at ~f10400 and text at ~f12400 (~1 min of black
  first). `tools/debug/setreg.lua --var "SETREG='80069A00:v0:2'"` (emu.py `--debugger`) forces chunk 04. A hub state
  made on an older build draws the roll garbled (the RAM font holds that build's pair glyphs): re-make states.
- Walk runs (`coverrun --walk`) need ~5x the frames of a mash run (`--per 500`+ for S35/S36), else they stop
  mid-text. A text whose last blocks end in `_` past its last `>` (S27_2) keeps that last `_` as the end instead.
