# Skill gotchas

One line per gotcha: the reference file it belongs in, then the fact.

- SKILL.md (Ground rules): with context-mode installed, even ~4 KB Bash output (a `grep '^#'` over three references, a 60-line `--help`) came back as a stub; pipe through `head`/`cut` or Read with offset/limit from the start.
- references/pipeline.md §Recon: check the owner's sibling repos (`H:\translation\*`) for the same engine before RE; here the PS1 Kenpuuchou repo had the whole engine done, and an ARC-entry SHA-1 compare showed which data and pictures are shared.
- references/graphics.md §Survey: `tim.py sweep` minus a sister disc's TIMs (pixel hash) cut 1,472 candidates to ~300 non-gallery ones; a 104x80 compact sheet (`tools/timsheet.py`) was enough to spot text in a 1,170-TIM gallery at ~1k tokens per 96 TIMs.
- references/platform-ps1.md: dumpsxiso extracts STR videos as 2336-byte sectors (no sync/header); ffmpeg `-f psxstr` needs 2352-byte raw sectors, so prepend sync + MSF + mode 2 per sector (`tools/strframes.py`) and it decodes with no jPSXdec.
- references/graphics.md §Survey: a TIM sweep misses tile-map backgrounds (here MAP.ARC CELL/@MAP battle maps); a first render with the wrong CLUT and header offset looked like plain scenery and hid big Japanese signs. Check a decoded map's colours look natural before calling it text-free.
