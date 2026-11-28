"""Open docs/polish.md lines with the Japanese and current English of every id they name (for the polish pass).

    python -X utf8 tools/polish_dump.py [FROM_LINE] > work/polish_dump.txt
"""
import glob, json, re, sys

ID = re.compile(r'\b((?:S\d\d_\d+|EXE|ITEM|EVENT|COMBO|SHOUT|TECHDESC|TRIAL|CHOICE|CREDITS)-[0-9A-Fa-f]+(?:-C?\d+)?)')
en, ja = {}, {}
for f in glob.glob('script/en/*.json'):
    en.update(json.load(open(f, encoding='utf8')))
for f in glob.glob('script/ja/*.json'):
    d = json.load(open(f, encoding='utf8'))
    for r in (d if isinstance(d, list) else d.values() if isinstance(d, dict) else []):
        if isinstance(r, dict) and 'id' in r:
            ja[r['id']] = r.get('text', r.get('jp', ''))
lines = open('docs/polish.md', encoding='utf8').read().split('\n')
start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
k = 0
while k < len(lines):
    l = lines[k]
    if k + 1 >= start and l.startswith('- [ ]'):
        body = [l]
        while k + 1 < len(lines) and lines[k + 1].startswith('  '):
            k += 1
            body.append(lines[k])
        text = ' '.join(s.strip() for s in body)
        print(f'@{k + 2 - len(body)} {text[6:]}')
        for i in dict.fromkeys(ID.findall(text)):
            j = re.sub(r'\s*\n\s*', ' / ', ja.get(i, '?'))
            e = en.get(i, '?').replace('\n', ' / ')
            print(f'   {i} | {j[:160]} | {e[:200]}')
    k += 1
