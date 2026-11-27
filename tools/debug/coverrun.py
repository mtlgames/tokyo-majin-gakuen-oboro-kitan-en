"""Scenario text coverage runs: every s* scene warped on the English build with tools/debug/scriptpos.lua, frames
scaled to the part's message count, one mash variant per output dir (docs/re/debug.md §Text read log).

    python -X utf8 tools/debug/coverrun.py [--mash r1+circle] [--out work/qa/cover/v1] [-j 5] [--per 70] [scenes..]

Then: python -X utf8 tools/debug/scriptcover.py work/qa/cover --tree build/files, and textcover.py (see there).
Variants that pick other choice options: --mash "r1+circle,down" (2nd option), "r1+circle,down,down" (3rd).
"""
import argparse
import subprocess
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ap = argparse.ArgumentParser()
ap.add_argument('scenes', nargs='*')
ap.add_argument('--mash', default='r1+circle')
ap.add_argument('--out', default='work/qa/cover/v1')
ap.add_argument('-j', type=int, default=5)
ap.add_argument('--per', type=int, default=70, help='frames per message (one mash press per 60 frames)')
ap.add_argument('--walk', action='store_true', help='add tools/debug/textwalk.lua: run each text start to end')
a = ap.parse_args()
probes = ['--probe', 'tools/debug/scriptpos.lua'] + (['--probe', 'tools/debug/textwalk.lua'] if a.walk else [])

msgs = Counter(l.split('-')[0].lower() for l in (ROOT / 'work/qa/cover/strings_scn.tsv').read_text('utf-8').split('\n')
               if l)
presses = len(a.mash.split(','))
todo = a.scenes or sorted(msgs)


def one(sc):
    frames = 17000 + msgs[sc] * a.per * presses
    r = subprocess.run([sys.executable, '-X', 'utf8', 'tools/debug/warp.py', sc, '--cue', 'build/tmgok_en.cue',
                        '--frames', str(frames), '--every', '3000', *probes, '--mash', a.mash, '--out', a.out, '-j', '1'], cwd=ROOT, capture_output=True, text=True)
    return sc, frames, (r.stdout + r.stderr).strip().splitlines()[-1:]


with ThreadPoolExecutor(a.j) as ex:
    for sc, frames, tail in ex.map(one, sorted(todo, key=lambda s: -msgs[s])):
        print(sc, frames, *tail, flush=True)
