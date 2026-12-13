"""Run the story pass for chapters with the review agent (no subagents: Orca workers).

python -X utf8 tools/story_review.py S27 [S28 ..] [--spec codex] [--jobs 4] [--round N]
Prompt = docs/story-reviewer-brief.md + synopsis + style reference + glossary + the chapter file
(work/qa/story/chapters/<ch>.txt, from tools/story.py). Report -> work/qa/story/reports/<ch>.r<N>.md.
Then write verdicts from each report's Assessment (`tools/story_review.py --verdicts`), then
`qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts`.
Delta recheck (D20): `--since <commit>` judges only lines whose English changed since then (none: verdict ok, no
review); `--dry-run` prints each chapter's DELTA block instead.
"""
import argparse
import json
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parent.parent
STORY = ROOT / "work/qa/story"
DELTA = """
===== DELTA RECHECK (ruling D20) =====
This chapter passed review at {since}, so judge only the lines changed since then (below, id: old EN -> new EN):
Critical/Important only for these lines, anything you notice on untouched lines under Minor, and Assessment ok
unless a changed line has a Critical or Important problem.
{rows}
"""


def changed(since):
    """id -> (old EN, new EN) for every script/en line whose English differs between <since> and the working tree."""
    names = subprocess.run(["git", "diff", "--name-only", since, "--", "script/en"], capture_output=True, text=True,
                           cwd=ROOT, check=True).stdout.split()
    out = {}
    for n in names:
        old = subprocess.run(["git", "show", f"{since}:{n}"], capture_output=True, cwd=ROOT)
        old = json.loads(old.stdout) if old.returncode == 0 else {}
        new = json.loads((ROOT / n).read_text(encoding="utf8")) if (ROOT / n).exists() else {}
        out.update({k: (old.get(k), new.get(k)) for k in old.keys() | new.keys() if old.get(k) != new.get(k)})
    return out


def delta_rows(ch, changes):
    """`id: old -> new` for the changed lines of chapter file <ch>, in file order."""
    text = (STORY / "chapters" / f"{ch}.txt").read_text(encoding="utf8")
    ids = dict.fromkeys(re.findall(r"^>> (\S+) \|", text, re.M))
    flat = lambda s: "(none)" if s is None else str(s).replace("\n", " / ")
    return "\n".join(f"{k}: {flat(changes[k][0])} -> {flat(changes[k][1])}" for k in ids if k in changes)


def prompt(ch):
    parts = [("docs/story-reviewer-brief.md", "Brief"), ("docs/synopsis.md", "Synopsis"),
             ("docs/style-reference.md", "Style reference"), ("glossary.md", "Glossary")]
    out = ["Follow the brief below. Everything you need is inline; do not run commands.\n"]
    for p, t in parts:
        out.append(f"\n===== {t} ({p}) =====\n" + (ROOT / p).read_text(encoding="utf8"))
    out.append(f"\n===== Chapter file ({ch}) =====\n" + (STORY / "chapters" / f"{ch}.txt").read_text(encoding="utf8"))
    return "".join(out)


def run(ch, spec, rnd, since=None, changes=None, dry=False):
    out = STORY / "reports" / f"{ch}.r{rnd}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    extra = ""
    if since:
        rows = delta_rows(ch, changes)
        if dry:
            print(ch, DELTA.format(since=since, rows=rows or "(no changed lines: verdict ok, no review)"), flush=True)
            return ch, 0, ""
        if not rows:  # D20: nothing changed since the last ok/fixed review
            (STORY / "verdicts").mkdir(parents=True, exist_ok=True)
            (STORY / "verdicts" / f"{ch}.r{rnd}.tsv").write_text(
                f"{ch}\tok\tdelta: no changed lines since {since}\n", encoding="utf8")
            print(ch, "delta: no changed lines, verdict ok", flush=True)
            return ch, 0, ""
        extra = DELTA.format(since=since, rows=rows)
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), spec, "--out", str(out)],
                       input=(prompt(ch) + extra).encode("utf8"), capture_output=True)
    return ch, r.returncode, r.stderr.decode("utf8", "replace")[-300:]


def verdicts():
    """reports/<ch>.rN.md Assessment -> verdicts/<ch>.rN.tsv (`ch<TAB>ok|issue|fixed<TAB>note`); a later round's ok
    on a chapter whose round 1 was an issue is written as `fixed`. Written once per report, in round order."""
    vd = STORY / "verdicts"
    vd.mkdir(parents=True, exist_ok=True)
    seen = {}
    for rep in sorted((STORY / "reports").glob("*.r*.md"), key=lambda p: (int(p.stem.rsplit(".r", 1)[1]), p.stem)):
        ch = rep.stem.rsplit(".r", 1)[0]
        text = rep.read_text(encoding="utf8")
        tail = text[text.rfind("Assessment"):] if "Assessment" in text else ""
        m = re.search(r"\b(ok|issue|fixed)\b\W*(.*)", tail, re.I)
        if not m:
            print(rep.stem, "no Assessment")
            continue
        word = m.group(1).lower()
        if word == "ok" and seen.get(ch) == "issue":
            word = "fixed"
        seen[ch] = "issue" if word == "issue" else seen.get(ch, word)
        v = vd / f"{rep.stem}.tsv"
        if not v.exists():
            v.write_text(f"{ch}\t{word}\t{m.group(2).strip()[:300]}\n", encoding="utf8")
        print(rep.stem, word)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chapters", nargs="*")
    ap.add_argument("--spec", default="codex")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--round", type=int, default=1, help="review round: report reports/<ch>.r<N>.md")
    ap.add_argument("--verdicts", action="store_true")
    ap.add_argument("--since", help="D20 delta recheck: review only lines changed since this commit")
    ap.add_argument("--dry-run", action="store_true", help="with --since: print the DELTA blocks, run nothing")
    a = ap.parse_args()
    if a.verdicts:
        return verdicts()
    if a.dry_run and not a.since:
        ap.error("--dry-run needs --since")
    since = a.since and subprocess.run(["git", "rev-parse", "--short", a.since], capture_output=True, text=True,
                                       cwd=ROOT, check=True).stdout.strip()
    changes = changed(since) if since else None
    with ThreadPoolExecutor(a.jobs) as ex:
        for ch, rc, err in ex.map(lambda c: run(c, a.spec, a.round, since, changes, a.dry_run), a.chapters):
            print(ch, "ok" if rc == 0 else f"FAILED {rc}: {err}")


if __name__ == "__main__":
    main()
