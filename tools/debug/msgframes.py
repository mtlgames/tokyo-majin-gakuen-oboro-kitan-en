"""First and last frame each scenario message was on screen in a scriptpos.lua run (to shoot a given line):

    python -X utf8 tools/debug/msgframes.py work/qa/stress/s27_1/log.txt [--grep '{pm}'] [--tree build/files]
Prints "first last id english" per message; --grep keeps messages whose Japanese or English text matches.
"""
import argparse
import bisect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools/debug'))
from scriptcover import POS, part_names, tables  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('log')
ap.add_argument('--grep')
ap.add_argument('--tree', default=str(ROOT / 'build/files'))
a = ap.parse_args()
names = part_names()
tab = tables((Path(a.tree), ROOT / 'work/disc/tree'))
seen = {}
for m in re.finditer(r'^POS (\d+) ([0-9A-F]{2}) ([0-9A-F]+)', Path(a.log).read_text('utf-8', 'replace'), re.M):
    sid = names.get(int(m[2], 16))
    if sid not in tab:
        continue
    starts, msgs = tab[sid]
    line = bisect.bisect_right(starts, int(m[3], 16)) - 1
    i = bisect.bisect_right(msgs, (line, 1 << 30)) - 1
    if i >= 0 and msgs[i][0] <= line <= msgs[i][1]:
        f = int(m[1])
        mid = msgs[i][2]
        seen[mid] = (seen.get(mid, (f, f))[0], f)
texts = {}
for sid in {k.split('-')[0] for k in seen}:
    ja = {x['id']: x['text'] for x in json.loads((ROOT / f'script/ja/{sid}.json').read_text('utf-8'))}
    en_p = ROOT / f'script/en/{sid}.json'
    en = json.loads(en_p.read_text('utf-8')) if en_p.exists() else {}
    texts.update({k: (ja[k], en.get(k, '')) for k in ja})
for mid, (f0, f1) in sorted(seen.items(), key=lambda kv: kv[1]):
    ja, en = texts.get(mid, ('', ''))
    if a.grep and not (re.search(a.grep, ja) or re.search(a.grep, en)):
        continue
    print(f0, f1, mid, en.replace('\n', ' / '))
