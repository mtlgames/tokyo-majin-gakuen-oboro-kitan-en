"""Phase 8 inkbox gate: every centred box in tools/debug/inkboxes.tsv, measured on the EN tour shots (inkbox.py).

    python -X utf8 tools/debug/inkcheck.py [--tour work/qa/tour] [--jp work/qa/tour_jp]

Tolerance 3 px: letters are 5 px ink in 6-px monospace cells, so an odd-length row centred by half cells still
leaves up to 3 px between the side margins (s34_1 "Someone not quite human" 50/47). Prints the Japanese margins
beside each for reference. Exit 1 if any EN box is off-centre or empty. Re-run after a tour (warp.py --out)."""
import argparse
import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from skill import SKILL  # noqa: E402


def run(png, ink, rects):
    p = subprocess.run([sys.executable, '-X', 'utf8', str(Path(SKILL) / 'scripts/inkbox.py'), str(png), *rects,
                        '--ink', ink, '--diff', '40', '--tol', '3'], capture_output=True, text=True)
    return p.returncode, p.stdout.strip().splitlines()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--tour', default='work/qa/tour')
    ap.add_argument('--jp', default='work/qa/tour_jp')
    a = ap.parse_args()
    bad = 0
    with open(ROOT / 'tools/debug/inkboxes.tsv', encoding='utf-8') as f:
        for row in csv.DictReader(f, delimiter='\t'):
            rects = row['rects'].split()
            code, en = run(ROOT / a.tour / row['scene'] / f"{row['frame']}.png", row['ink'], rects)
            _, jp = run(ROOT / a.jp / row['scene'] / f"{row['frame']}.png", row['ink'], rects)
            bad += code != 0
            print(f"{'ok ' if code == 0 else 'BAD'} {row['scene']} {row['frame']}  {row['what']}")
            for e, j in zip(en, jp + [''] * len(en)):
                print(f'      EN {e}   | JP {j.split(": ", 1)[-1]}')
    print(f'{bad} box set(s) off-centre')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
