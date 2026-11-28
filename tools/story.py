"""Story-pass chapter files: one per episode (S27..S36), every line in script order.

python -X utf8 tools/story.py [OUT_DIR]   (default work/qa/story/chapters)
Format: `## <part>` headers, then `>> id | speaker | JP` / `EN` (newlines shown as " / ").
Regenerate after every script edit, then `qa_gate.py init work/qa/story/manifest.tsv work/qa/story/chapters --glob "*.txt"`.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def part_key(p):
    s, n = re.match(r"S(\d+)_(\d+)$", p.stem).groups()
    return int(s), int(n)


def chapters():
    out = {}
    for ja in sorted((ROOT / "script/ja").glob("S*_*.json"), key=part_key):
        en = json.loads((ROOT / "script/en" / ja.name).read_text(encoding="utf8"))
        lines = [f"## {ja.stem}"]
        for r in json.loads(ja.read_text(encoding="utf8")):
            spk = r.get("speaker") or ("(" + r["kind"] + ")")
            lines.append(f">> {r['id']} | {spk} | {r['text'].replace(chr(10), ' / ')}")
            lines.append(str(en.get(r["id"], "")).replace("\n", " / "))
        out.setdefault(ja.stem.split("_")[0], []).append("\n".join(lines))
    return {k: "\n\n".join(v) + "\n" for k, v in out.items()}


def main():
    d = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "work/qa/story/chapters"
    d.mkdir(parents=True, exist_ok=True)
    for name, text in chapters().items():
        p = d / f"{name}.txt"
        if not p.exists() or p.read_text(encoding="utf8") != text:
            p.write_text(text, encoding="utf8", newline="\n")
        print(name, text.count("\n>> ") + text.startswith(">> "), len(text))


if __name__ == "__main__":
    main()
