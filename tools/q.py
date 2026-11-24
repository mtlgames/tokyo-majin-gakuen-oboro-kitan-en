"""Look up lines: ids print JP | EN; '/text' finds every JP line containing text; '~text' every EN line.

    python -X utf8 tools/q.py EVENT-0430 /十二神将 ~Kensei
"""
import glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ja, en = {}, {}
for f in glob.glob(os.path.join(ROOT, 'script', 'ja', '*.json')):
    for e in json.load(open(f, encoding='utf8')):
        ja[e['id']] = e['text']
for f in glob.glob(os.path.join(ROOT, 'script', 'en', '*.json')):
    en.update(json.load(open(f, encoding='utf8')))


def show(i):
    print(i, '|', ja.get(i, '').replace('\n', '/'), '|', en.get(i, '').replace('\n', '/'))


for k in sys.argv[1:]:
    if k[0] in '/@':  # '@' from Git Bash, which rewrites '/x' into a path
        [show(i) for i, t in ja.items() if k[1:] in t]
    elif k[0] == '~':
        [show(i) for i, t in en.items() if k[1:] in t]
    else:
        show(k)
