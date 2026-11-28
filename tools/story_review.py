"""Run the story pass for chapters with the review agent (no subagents: Orca workers).

python -X utf8 tools/story_review.py S27 [S28 ..] [--spec codex] [--jobs 4] [--round N]
Prompt = docs/story-reviewer-brief.md + synopsis + style reference + glossary + the chapter file
(work/qa/story/chapters/<ch>.txt, from tools/story.py). Report -> work/qa/story/reports/<ch>.r<N>.md.
Then write verdicts from each report's Assessment (`tools/story_review.py --verdicts`), then
`qa_gate.py check work/qa/story/manifest.tsv work/qa/story/verdicts`.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parent.parent
STORY = ROOT / "work/qa/story"


def prompt(ch):
    parts = [("docs/story-reviewer-brief.md", "Brief"), ("docs/synopsis.md", "Synopsis"),
             ("docs/style-reference.md", "Style reference"), ("glossary.md", "Glossary")]
    out = ["Follow the brief below. Everything you need is inline; do not run commands.\n"]
    for p, t in parts:
        out.append(f"\n===== {t} ({p}) =====\n" + (ROOT / p).read_text(encoding="utf8"))
    out.append(f"\n===== Chapter file ({ch}) =====\n" + (STORY / "chapters" / f"{ch}.txt").read_text(encoding="utf8"))
    return "".join(out)


def run(ch, spec, rnd):
    out = STORY / "reports" / f"{ch}.r{rnd}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run([sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), spec, "--out", str(out)],
                       input=prompt(ch).encode("utf8"), capture_output=True)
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
    a = ap.parse_args()
    if a.verdicts:
        return verdicts()
    with ThreadPoolExecutor(a.jobs) as ex:
        for ch, rc, err in ex.map(lambda c: run(c, a.spec, a.round), a.chapters):
            print(ch, "ok" if rc == 0 else f"FAILED {rc}: {err}")


if __name__ == "__main__":
    main()
