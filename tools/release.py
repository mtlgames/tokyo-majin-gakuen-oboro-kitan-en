"""Release gate + package (references/pipeline.md §Release). Never publishes anything.

    python -X utf8 tools/release.py [--version 1.0] [--force] [--steps check,build,...]

Stops at the first failure: check (tools/check.py) -> build (build.py plain: no --marker/--qa, so no debug text; the
debug tools are emulator-side Lua/savestates, nothing of them is on the disc) -> smoke (emu.py cold boot) -> jp
(tools/jp_build.py: no Japanese left inside extracted text) -> gate (tools/story.py regenerates the story-pass
chapters and qa_gate.py init re-marks changed parts, then qa_gate.py check on every work/qa/**/manifest.tsv: tour
sheets record the build they ran on, story chapters their text) -> cover (scriptcover + textcover) -> boxes (boxtext +
boxes.py) -> polish (no unticked docs/polish.md line) -> readme (no template placeholder in README.md or
docs/release-readme.txt) -> patch (original matches rom.sha1; xdelta3 -B, re-applied to the original and compared;
patchaudit.py: no original data carried) -> zip (release/<SLUG>_v<VERSION>.zip: patch + README.txt, stored).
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
# What the patch may carry of its own (patchaudit.py). D18: re-encoded movies with English captions are allowed; v1.0
# carries 53.3 MB, 48.3 MB of it MAJINKOU.STR (D13). Raise only with a new owner ruling in docs/decisions.md.
MAX_CARRY_MB = 54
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
    ap.add_argument("--version", default=VERSION, help="X.Y, used in the file names and README.txt")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--steps", default=",".join(STEPS))
    a = ap.parse_args()
    steps, force, version = a.steps.split(","), a.force, a.version
    assert set(steps) <= set(STEPS), f"steps: {STEPS}"
    rel = ROOT / "release"
    zpath = rel / f"{SLUG}_v{version}.zip"
    patch = rel / f"{SLUG}_v{version}.xdelta"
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
        story = ROOT / "work/qa/story/manifest.tsv"
        if story.exists():  # re-mark parts whose text changed since review (stale parts passed unreviewed edits: gloria)
            run(PY + [S / "qa_gate.py", "init", story, story.parent / "chapters", "--glob", "*.txt"])
        manifests = sorted((ROOT / "work/qa").rglob("manifest.tsv"))
        assert any("story" in m.parts for m in manifests), "no story-pass manifest"
        for m in manifests:
            rec = Path(f"{m}.build")  # a tour that names a frozen copy of the ROM would pass every later build (tybo)
            if rec.exists():
                named = (m.parent / rec.read_text(encoding="utf-8").rstrip("\n").split("\t", 1)[-1]).resolve()
                if named not in (BUILT.resolve(), BUILT.with_suffix(".cue").resolve()):
                    sys.exit(f"{rec} names {named.name}, not {BUILT.name}: re-run qa_gate.py init --build")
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
        sys.path.insert(0, str(S / "hooks"))
        from guard_bash import PLACEHOLDER as SKILL_PLACEHOLDER  # the skill's template list, kept current there
        for p in (ROOT / "README.md", ROOT / "docs/release-readme.txt"):
            text = p.read_text(encoding="utf-8")
            hit = PLACEHOLDER.search(text) or SKILL_PLACEHOLDER.search(text)
            if hit:
                sys.exit(f"{p.name}: template placeholder {hit.group()!r}")
    if "patch" in steps:
        pins = {ln.split()[0].lower() for ln in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines()
                if ln.strip() and not ln.startswith("#")}
        if sums(ORIG)["sha1"] not in pins:
            sys.exit(f"{ORIG.name} is not the dump rom.sha1 pins")
        rel.mkdir(exist_ok=True)
        back = ROOT / "work/reapplied.bin"
        patch.unlink(missing_ok=True)
        size = str(max(ORIG.stat().st_size, BUILT.stat().st_size))
        xd = shutil.which("xdelta3") or sys.exit("xdelta3 not on PATH")
        # -N: no copies from earlier target bytes; with them xdelta rebuilt 3 sectors of original data from added bytes
        run([xd, "-e", "-9", "-N", "-f", "-B", size, "-s", ORIG, BUILT, patch])
        run([xd, "-d", "-f", "-B", size, "-s", ORIG, patch, back])
        b, a = sums(BUILT), sums(back)
        back.unlink()
        if a != b:
            sys.exit("re-applied patch differs from the build")
        print(f"patch {patch.stat().st_size} bytes, re-applied = build (sha1 {b['sha1']})")
        run(PY + [S / "patchaudit.py", ORIG, patch, "--built", BUILT, "--max-carry", MAX_CARRY_MB, "--xdelta", xd])
    if "zip" in steps:
        o, b = sums(ORIG), sums(BUILT)
        fields = {"version": version, "patch": patch.name}
        fields |= {f"o{k}": v for k, v in o.items()} | {f"p{k}": v for k, v in b.items()}
        rd = rel / "README.txt"
        rd.write_text((ROOT / "docs/release-readme.txt").read_text(encoding="utf-8").format(**fields),
                      encoding="utf-8", newline="\r\n")
        guide = ROOT / "docs/play-guide.md"
        card = ROOT / "work/saves/unlock_all.mcd"
        with zipfile.ZipFile(zpath, "w", zipfile.ZIP_STORED) as zf:
            for p in (patch, rd, guide, card):
                zf.write(p, p.name)
        with zipfile.ZipFile(zpath) as zf:
            assert sorted(zf.namelist()) == sorted([patch.name, rd.name, guide.name, card.name]), zf.namelist()
        print("release:", zpath, sums(zpath)["sha1"])


if __name__ == "__main__":
    main()
