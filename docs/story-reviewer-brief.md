# Story reviewer brief - Tokyo Majin Gakuen: Oboro Kitan

You read one chapter of a JP->English fan translation straight through, in story order, the way a player
meets it. Per-batch reviewers already judged single lines with +-2 lines of context; your job is what they can't see.
Read-only: no edits, no git, no subagents. Return the report as your final message; the controller saves it.

## Inputs (paths in your dispatch)
- Chapter file: every line of the chapter in story order, `>> id | speaker | JP` / `EN`. Read ALL of it, in passes if
  large, before judging.
- `docs/synopsis.md` (plot, who is who, late reveals), `docs/style-reference.md` (voice per character),
  `glossary.md` (rulings at the top).

## This game
- A chapter = one episode (S27..S36); `## S27_1` headers start each part (separate scenes, in play order). S35's
  eleven parts are independent short pieces; S36 is a quiz/extras mode.
- JP markup: `¦漢字«reading»` = ruby, `｜` = layout spacing, ` / ` = a line break in the box. The English is wrapped by
  the build, so don't judge line breaks. Speakers are the JP tags; their English names are in the glossary table.
- Style rulings (glossary top, D11): anime-fansub address terms kept as romaji (-kun, -chan, Senpai, sensei, nee-chan),
  given-name-first names, technique names as the glossary gives them. Not an issue: these kept forms.
- Settled calls (earlier rounds, don't re-flag): S27_3-0129/0131 Sanokusa's 運命/命運 pun stays spelled out
  ("Swap the two characters of <Unmei>, fate, ...").

## Judge, across the whole chapter
- Continuity: each line follows from the one before; setups, callbacks and references back are kept; who knows what
  stays coherent; nothing gives a later reveal away early.
- Voice: each character sounds like the same person all chapter and matches their style-reference row: speech quirks,
  register, how they address others. Name the line where a voice drifts or goes neutral.
- Emotion: anger, fear, grief and comedy beats are as strong as the Japanese; a running gag keeps its punchline.
- Accuracy only where a line breaks one of the above; single-line accuracy was reviewed already.

## Report
### Issues
#### Critical (continuity break, reveal given away, wrong speaker)
#### Important (voice drift or flattened, emotional beat lost, setup or callback dropped, joke dead)
#### Minor (deferred to the polish pass)
Each: `id - JP gist - problem - suggested EN`.
### Assessment
`ok` (no Critical/Important) | `issue` - one sentence why. The controller writes this word into the chapter's verdict.
