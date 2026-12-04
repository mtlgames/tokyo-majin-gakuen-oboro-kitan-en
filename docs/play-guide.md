# Playing the side stories (player guide)

The fan disc's stories are selected from the school map ("hub"). Three rooms and the club room need a
**Tokyo Majin Gakuen: Kenpuuchou (SLPS-01432) save on the same memory card** - the game reads that save, not
Oboro's own. Without one those rooms only print a warning. `work/saves/unlock_all.mcd` (built by
`tools/debug/unlock_card.py`) is such a card: a Kenpuuchou save from the final chapter plus Oboro system data with
the three movies unlocked. The technical side (checks, offsets, EXE addresses) is in `docs/re/saves.md`.

Names follow the Kenpuuchou translation and glossary (`tokyo-majin-gakuen-kenpuuchou-psx/glossary.md`): Side Story
for a bonus episode, Old School Building, Occult Research Club (the map label keeps the short form, Occult Club),
staff room. Episode titles are the disc's own, as shown in the cast roll: *Chapter 0: Hour of the Dragon*,
*Chapter 1*, *Side Story 3: True Heart*, *4: Moonlight and Rain*, *5: Flower Under the Moon*, *6: Unlucky Day*,
*7: Scars*.

## Using the card

* Emulator: put the 128 KB image in **memory card slot 1** (DuckStation: Settings > Memory Cards; PCSX-Redux:
  `--sav` / File > Memory Card). It is a raw `.mcd`; some tools want it renamed to `.mcr`.
* Real hardware: write the same 128 KB raw image to a card with any memory-card manager (PS3, uLaunchELF,
  MemCardRex). Do not reformat it afterwards.
* Boot the game with the card in. It has Oboro system data, so there is no "start without system data" question:
  press Start at the title and you are on the school map.
* You do not need to play Kenpuuchou. The card's Kenpuuchou save is a finished-game save, only read by Oboro.

The card is not tracked by git (128 KB binary, `*.mcd` is ignored); keep a copy outside the repository.
Rebuild it any time with a Kenpuuchou card that holds a final-chapter save (`BISLPS-01432_00`):

```sh
python -X utf8 tools/debug/unlock_card.py work/saves/unlock_all.mcd --knp path/to/kenpuuchou-card.mcd
```

It copies that save plus Oboro system data with the three movies unlocked. `tests/test_debug.py` covers the
card layout.

## Rooms and menus

Move with the D-pad and confirm with Circle (Back / cancel is Cross). The rooms on the map:

| Room | Menu | What it is |
|---|---|---|
| 3-C | **Blossom Grove** / Back | The Kenpuuchou endings and the graduation episode (the last chapter of Oboro Kitan) |
| Biology Room | **Tales** / Load / Back | The Oboro Kitan episodes: Chapter 0 and Chapter 1, then Side Stories 3-7 |
| Old School Building | **Old School** / Spiral Cave / Save / Back | The Old School Building dungeon, True Old School (100 floors) and Spiral Cave (50 set battles) |
| Occult Club | **Fortune** / Back | Fortune telling; Feelings and epilogue flags once Spiral Cave is cleared |
| Auditorium | **Watch** / Back | Character gallery and the school newspaper |
| Music Hall | **Listen** / Back | BGM player and voice lines |
| Archery Range | **Quiz** / Save / Back | 30-question quiz (three sets of ten) |
| Staff Room | **Settings** / Back | Config (message speed, stereo, effects, vibration) |

`Load` in a room loads **Oboro's** between-chapter save (`BISLPS-02015_D`); `Save` writes system data. The
Kenpuuchou save is loaded by the room's own prompt.

## Step by step

1. **Blossom Grove (3-C).** Enter 3-C, choose Blossom Grove. "Load Kenpuuchou" appears; the card's save shows as
   **Final Chapter / Sakura Grove**. Pick it and confirm: the graduation episode starts. This needs a save from
   Side Story 1 on (post-final-chapter).
2. **Biology Room.** Choose **Tales**. "Load Kenpuuchou" appears again; pick the same save. The next episode of the
   story starts from where you are: *Chapter 0: Hour of the Dragon* first, then *Chapter 1*, then Side Stories 3-7
   (*True Heart*, *Moonlight and Rain*, *Flower Under the Moon*, *Unlucky Day*, *Scars*). Each finished episode
   returns to the map and advances the story.
3. **Old School Building.** Enter it; the menu is the dungeon selector. It needs a save from Chapter 3 on.
4. **Occult Club.** Fortune works with any Kenpuuchou save. The Feelings / epilogue-flag editor is the reward for
   clearing all 50 Spiral Cave battles.
5. **Auditorium / Music Hall / Archery Range.** No save needed. Clearing 3-C, the Biology Room, the quiz and the
   Old School Building adds gallery pictures to the Auditorium (and the waiting screen turns to night).
6. **Movies.** The card's system data unlocks MAJINKOU, TOMA2 and TOMA1; leave the title screen idle and they play
   in turn. Leaving the school map idle for about three minutes (or pressing a button on controller 2) rolls the
   staff profiles.

## What needs what

| Content | Requirement |
|---|---|
| 3-C Blossom Grove (graduation, endings) | Kenpuuchou save from Side Story 1 on |
| Biology Room, Chapter 0 | Kenpuuchou save at the final chapter |
| Biology Room, Chapter 1 and Side Stories 3-6 | any Kenpuuchou save |
| Biology Room, Scars (Side Story 7) | Kenpuuchou data that spent Christmas with Maria-sensei |
| Old School Building, True Old School, Spiral Cave | Kenpuuchou save from Chapter 3 on |
| Occult Club, Feelings / epilogue flags | Spiral Cave cleared (50/50) |
| Auditorium / Music Hall / Archery Range / Staff Room | nothing |

The included final-chapter save satisfies all of the save-side rows, Scars included (verified in the emulator).

## If something goes wrong

* **"No Tokyo Majin Gakuen: Oboro Kitan Gaiden data!"** - you picked `Load` (Oboro's own save) and the card has
  none. Use **Tales** instead.
* **A warning that there is no Kenpuuchou scenario data**, that **Blossom Grove needs Kenpuuchou data from
  "Gaiden 1" on** (Side Story 1 in the glossary), or that **the Old School Building needs Kenpuuchou data from
  Chapter 3 on** - the card has no Kenpuuchou save, or one that is too early. Use the included card or a
  final-chapter save.
* **An episode shows its title card and never starts** - the Kenpuuchou save is from an early or mid chapter; the
  loader reads its part byte and stalls. Use the included card's final-chapter save.
* **The card is not seen** - it must be a 128 KB raw image in slot 1; reformatting it on a real console wipes the
  files.
* Saving **Kenpuuchou data** from inside the game (the prompt after the old-school event) rewrites
  `BISLPS-01432_00` on the card. Keep a copy of `unlock_all.mcd` before you do that.
