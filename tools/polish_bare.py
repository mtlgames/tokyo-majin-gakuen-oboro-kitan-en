"""Resolve bare 4-digit numbers in open polish.md lines to ids via the review's batch files (work/tl/bNNN.tsv).

    python -X utf8 tools/polish_bare.py FROM TO     # polish.md line range
"""
import glob, json, re, sys

en, ja = {}, {}
for f in glob.glob('script/en/*.json'):
    en.update(json.load(open(f, encoding='utf8')))
for f in glob.glob('script/ja/*.json'):
    for r in json.load(open(f, encoding='utf8')):
        if isinstance(r, dict) and 'id' in r:
            ja[r['id']] = r
lines = open('docs/polish.md', encoding='utf8').read().split('\n')
a, b = int(sys.argv[1]), int(sys.argv[2])
for n in range(a, b + 1):
    l = lines[n - 1]
    if not l.startswith('- [ ]'):
        continue
    m = re.search(r'review ((?:[br]\d+_?)+)', l)
    if not m or re.search(r'\b(?:S\d\d_\d|SHOUT|EVENT|TECHDESC|COMBO|ITEM|EXE)-', l):
        continue
    ids = []
    for bt in m.group(1).strip('_').split('_'):
        for f in glob.glob(f'work/tl/{bt}.tsv'):
            ids += [r.split('\t')[0] for r in open(f, encoding='utf8').read().splitlines() if r and r[0] != '#']
    print(f'@{n} {l[6:120]}')
    for num in dict.fromkeys(re.findall(r'\b(\d{4})\b', l.split('_(review')[0])):
        for i in ids:
            if i.endswith('-' + num):
                j = ja.get(i, {})
                print(f'   {i} | {j.get("speaker")} | {j.get("text", "").replace(chr(10), " / ")[:120]} | '
                      f'{en.get(i, "?").replace(chr(10), " / ")[:160]}')
