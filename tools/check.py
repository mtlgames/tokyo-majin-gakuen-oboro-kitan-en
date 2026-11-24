"""One-command check: every test under tests/ plus the text lint (once script/ exists). Exit code gates commits.

Slow tests (disc rebuild, emulator) are marked `slow` and skipped here; run them with `tools/check.py --slow`.
"""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    args = [sys.executable, "-X", "utf8", "-m", "pytest", "-q", str(ROOT / "tests")]
    if "--slow" not in sys.argv:
        args += ["-m", "not slow"]
    rc = subprocess.call(args, cwd=ROOT)
    if rc:
        print("check: tests FAILED")
        return rc
    if (ROOT / "script" / "en").is_dir():
        for name, cmd in (("lint", ["tools/batches.py", "lint"]), ("techcheck", ["tools/techcheck.py"])):
            rc = subprocess.call([sys.executable, "-X", "utf8", *cmd], cwd=ROOT,
                                 stdout=subprocess.DEVNULL if name == "lint" else None)
            if rc:
                print(f"check: {name} FAILED (run python -X utf8 {' '.join(cmd)})")
                return rc
    print("check: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
