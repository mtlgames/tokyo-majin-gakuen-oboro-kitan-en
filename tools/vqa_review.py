"""Visual-QA verdicts with the review agent (no subagents: Orca workers), one run per qa_gate chunk.

    python -X utf8 $SKILL/scripts/qa_gate.py todo work/qa/manifest.tsv work/qa/verdicts --size 6 --out-dir work/qa/chunks
    python -X utf8 tools/vqa_review.py work/qa/chunks/chunk_<round>_*.txt [--spec codex] [--jobs 3]

Prompt = docs/visual-qa-brief.md + the chunk's ids; images = each EN sheet, then the original's sheet of the same
scene and page (work/qa/tour_jp/) when there is one. The reviewer can't write files, so it returns the verdict lines;
they go to work/qa/verdicts/<chunk>.tsv (raw report: work/qa/verdicts/<chunk>.md). Ids it skipped are reported.
"""
import argparse
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from skill import SKILL

ROOT = Path(__file__).resolve().parent.parent
VD = ROOT / "work/qa/verdicts"


def run(chunk, spec):
    rows = [ln.split("\t") for ln in chunk.read_text(encoding="utf8").splitlines() if ln.strip()]
    images, lines = [], []
    for sid, path in rows:
        en = ROOT / path.replace("\\", "/")
        jp = ROOT / "work/qa/tour_jp" / en.relative_to(ROOT / "work/qa/tour")
        images.append(en)
        note = f"image {len(images)}"
        if jp.exists():
            images.append(jp)
            note += f", original's same sheet = image {len(images)}"
        lines.append(f"{sid}\t({note})")
    prompt = (ROOT / "docs/visual-qa-brief.md").read_text(encoding="utf8") + (
        "\n\n## This dispatch\nYou cannot run commands or write files: judge from the attached images (in order) "
        "and return the verdict lines as your final message, one `id<TAB>ok|issue<TAB>note` per id below, then a "
        "line `---` and the short summary.\n\n" + "\n".join(lines) + "\n")
    out = VD / f"{chunk.stem}.md"
    cmd = [sys.executable, "-X", "utf8", str(Path(SKILL) / "scripts/review_agent.py"), spec, "--out", str(out)]
    for im in images:
        cmd += ["--image", str(im)]
    r = subprocess.run(cmd, input=prompt.encode("utf8"), capture_output=True)
    if r.returncode:
        return chunk.stem, f"FAILED {r.returncode}: {r.stderr.decode('utf8', 'replace')[-300:]}"
    ids = {sid for sid, _ in rows}
    got = {}
    for ln in out.read_text(encoding="utf8").splitlines():
        m = re.match(r"\s*`?([^\t`]+?)`?\t(ok|issue)\t(.*)", ln)
        if m and m.group(1) in ids:
            got[m.group(1)] = f"{m.group(1)}\t{m.group(2)}\t{m.group(3).strip()}"
    (VD / f"{chunk.stem}.tsv").write_text("".join(v + "\n" for v in got.values()), encoding="utf8")
    issues = [v for v in got.values() if v.split("\t")[1] == "issue"]
    missing = sorted(ids - set(got))
    return chunk.stem, f"{len(got)}/{len(ids)} verdicts, {len(issues)} issues" + (f", MISSING {missing}" if missing else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("chunks", nargs="+", type=Path)
    ap.add_argument("--spec", default="codex")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    VD.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        for name, msg in ex.map(lambda c: run(c, a.spec), a.chunks):
            print(name, msg, flush=True)


if __name__ == "__main__":
    main()
