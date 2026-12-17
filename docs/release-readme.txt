Tokyo Majin Gakuen Gaiden: Oboro Kitan - English translation v{version}
======================================================================

Unofficial English fan translation of the PlayStation game Tokyo Majin Gakuen Gaiden: Oboro Kitan
(東京魔人學園朧綺譚, ASCII, 1999, SLPS-02015). Dialogue, menus, items, techniques, graphics text and the epilogue
movie are in English. The two promo trailers for the other Majin games stay in Japanese.

What you need
-------------
Your own dump of the Japanese disc as a single-track BIN/CUE (MODE2/2352):

  Tokyo Majin Gakuen - Oboro Kitan (Japan).bin
  Size  {osize} bytes
  CRC32 {ocrc}
  MD5   {omd5}
  SHA-1 {osha1}

Redump: http://redump.org/discs/quicksearch/SLPS-02015/
Other dumps (a different revision, an ISO, a multi-file rip, an already patched copy) will not work.

How to patch
------------
1. Apply {patch} to the .bin with xdelta3 or a front end such as Delta Patcher
   (https://github.com/marco-calautti/DeltaPatcher):
     xdelta3 -d -s "Tokyo Majin Gakuen - Oboro Kitan (Japan).bin" {patch} "Tokyo Majin Gakuen - Oboro Kitan (English).bin"
2. Copy your .cue next to the new .bin and change the FILE line inside it to the new .bin name.
3. Check the patched file:
  Size  {psize} bytes
  CRC32 {pcrc}
  MD5   {pmd5}
  SHA-1 {psha1}

Play it in a PlayStation emulator (tested in PCSX-Redux; DuckStation and Mednafen/Beetle PSX read the same BIN/CUE).

Playing
-------
- First boot without a memory card: after the notice screen the game asks whether to start without system data,
  with No selected. Press left, then circle.
- The side stories in three rooms and the club room on the school map need a Tokyo Majin Gakuen: Kenpuuchou
  (SLPS-01432) save on the same memory card; without one they only print a warning (the original game works the
  same way). The release zip includes unlock_all.mcd, a ready-made memory card with such a save (final chapter,
  all movies unlocked): put it in memory card slot 1 and see play-guide.md for the rooms, menus and
  troubleshooting.

Known issues
------------
None known. Check the issues page below before reporting.

Bugs and corrections
--------------------
https://github.com/mtlgames/tokyo-majin-gakuen-oboro-kitan-en/issues
Untranslated text, typos, text running out of its box, crashes: a screenshot and a savestate help most.

Credits
-------
Translation, tools and patch: minhnhattonthat. Made with extensive AI assistance (Claude by Anthropic).
Names and terms follow the English fan translation of the Nintendo DS remake Tokyo Majin Gakuen Kenpuuchou where it
covers this game's content.
Tools: mkpsxiso, armips, jPSXdec, xdelta3, PCSX-Redux.

Tokyo Majin Gakuen is (c) ASCII. This is a free, unofficial fan work, not affiliated with the rights holders.
Do not distribute patched disc images.
