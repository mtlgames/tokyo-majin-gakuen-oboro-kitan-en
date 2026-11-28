"""Release gate + package (references/pipeline.md §Release). Never publishes anything.

    python -X utf8 tools/release.py [--force] [--steps check,build,...]

Stops at the first failure: check (tools/check.py) -> build (build.py plain: no --marker/--qa, so no debug text; the
debug tools are emulator-side Lua/savestates, nothing of them is on the disc) -> smoke (emu.py cold boot) -> jp
(tools/jp_build.py: no Japanese left inside extracted text) -> gate (tools/story.py regenerates the story-pass
chapters, then qa_gate.py check on every work/qa/**/manifest.tsv: tour sheets record the build they ran on, story
chapters their text) -> cover (scriptcover + textcover) -> boxes (boxtext + boxes.py) -> polish (no unticked
docs/polish.md line) -> readme (no template placeholder in README.md or docs/release-readme.txt) -> patch (xdelta3
-B, re-applied to the original and compared) -> zip (release/<SLUG>_v<VERSION>.zip: patch + README.txt, stored).
--steps runs only the named steps (iterating on one gate). Refuses to overwrite an existing zip without --force.
"""
import argparse
import hashlib
import re
import shutil
import subprocess
import sys
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from skill import SKILL  # noqa: E402

PY = [sys.executable, "-X", "utf8"]
S = Path(SKILL) / "scripts"
VERSION = "1.0"
SLUG = "Tokyo_Majin_Gakuen_Oboro_Kitan_EN"
ORIG = ROOT / "rom/Tokyo Majin Gakuen - Oboro Kitan (Japan).bin"
BUILT = ROOT / "build/tmgok_en.bin"
PLACEHOLDER = re.compile(r"<(Game title|platform|publisher|year|repo|file|size|sha1|game|ext)>|<[A-Z][a-z]+ / ")
STEPS = "check build smoke jp gate cover boxes polish readme patch zip".split()


def run(cmd):
    print(">", " ".join(str(c) for c in cmd[2:5]), flush=True)
    r = subprocess.run([str(c) for c in cmd], cwd=ROOT)
    if r.returncode:
        sys.exit(f"release gate failed (exit {r.returncode}): {' '.join(map(str, cmd))}")


def sums(path):
    crc, md5, sha1 = 0, hashlib.md5(), hashlib.sha1()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 24):
            crc = zlib.crc32(chunk, crc)
            md5.update(chunk)
            sha1.update(chunk)
    return {"size": Path(path).stat().st_size, "crc": f"{crc:08X}", "md5": md5.hexdigest(), "sha1": sha1.hexdigest()}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--steps", default=",".join(STEPS))
    a = ap.parse_args()
    steps, force = a.steps.split(","), a.force
    assert set(steps) <= set(STEPS), f"steps: {STEPS}"
    rel = ROOT / "release"
    zpath = rel / f"{SLUG}_v{VERSION}.zip"
    patch = rel / f"{SLUG}_v{VERSION}.xdelta"
    if "zip" in steps and zpath.exists() and not force:
        sys.exit(f"{zpath} exists: bump VERSION or pass --force")
    if "check" in steps:
        run(PY + [ROOT / "tools/check.py"])
    if "build" in steps:
        run(PY + [ROOT / "build.py"])
    if "smoke" in steps:
        run(PY + [S / "emu.py", BUILT.with_suffix(".cue"), "--out", ROOT / "work/qa/smoke",
                  "--route", ROOT / "tools/routes/boot.txt", "--frames", "10000", "--smoke"])
    if "jp" in steps:
        run(PY + [ROOT / "tools/jp_build.py"])
    if "gate" in steps:
        run(PY + [ROOT / "tools/story.py"])
        manifests = sorted((ROOT / "work/qa").rglob("manifest.tsv"))
        assert any("story" in m.parts for m in manifests), "no story-pass manifest"
        for m in manifests:
            run(PY + [S / "qa_gate.py", "check", m, m.parent / "verdicts"])
    if "cover" in steps:
        run(PY + [ROOT / "tools/debug/scriptcover.py", ROOT / "work/qa/cover", "--tree", ROOT / "build/files"])
        waive = ROOT / "docs/text_unshown.tsv"
        run(PY + [S / "textcover.py", ROOT / "work/qa/cover", ROOT / "work/qa/cover/strings_scn.tsv"]
            + (["--waive", waive] if waive.exists() else []))
    if "boxes" in steps:
        run(PY + [ROOT / "tools/boxtext.py"])
        run(PY + [S / "boxes.py", ROOT / "work/boxes_text.tsv", ROOT / "docs/boxes.tsv"])
    if "polish" in steps:
        open_lines = [ln for ln in (ROOT / "docs/polish.md").read_text(encoding="utf-8").splitlines()
                      if ln.lstrip().startswith("- [ ]")]
        if open_lines:
            sys.exit(f"docs/polish.md: {len(open_lines)} unticked lines, first: {open_lines[0]}")
    if "readme" in steps:
        for p in (ROOT / "README.md", ROOT / "docs/release-readme.txt"):
            hit = PLACEHOLDER.search(p.read_text(encoding="utf-8"))
            if hit:
                sys.exit(f"{p.name}: template placeholder {hit.group()!r}")
    if "patch" in steps:
        rel.mkdir(exist_ok=True)
        back = ROOT / "work/reapplied.bin"
        patch.unlink(missing_ok=True)
        size = max(ORIG.stat().st_size, BUILT.stat().st_size)
        xd = shutil.which("xdelta3") or sys.exit("xdelta3 not on PATH")
        run([xd, "-e", "-9", "-f", "-B", str(size), "-s", ORIG, BUILT, patch])
        run([xd, "-d", "-f", "-s", ORIG, patch, back])
        b, a = sums(BUILT), sums(back)
        back.unlink()
        if a != b:
            sys.exit("re-applied patch differs from the build")
        print(f"patch {patch.stat().st_size} bytes, re-applied = build (sha1 {b['sha1']})")
    if "zip" in steps:
        o, b = sums(ORIG), sums(BUILT)
        fields = {"version": VERSION, "patch": patch.name}
        fields |= {f"o{k}": v for k, v in o.items()} | {f"p{k}": v for k, v in b.items()}
        rd = rel / "README.txt"
        rd.write_text((ROOT / "docs/release-readme.txt").read_text(encoding="utf-8").format(**fields),
                      encoding="utf-8", newline="\r\n")
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as zf:
            for p in (patch, rd):
                zf.write(p, p.name)
        with zipfile.ZipFile(zpath) as zf:
            assert sorted(zf.namelist()) == sorted([patch.name, rd.name]), zf.namelist()
        print("release:", zpath, sums(zpath)["sha1"])


if __name__ == "__main__":
    main()
