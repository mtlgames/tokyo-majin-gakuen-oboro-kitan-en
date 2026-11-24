"""Technique-name consistency: every EVENT technique name (JP, >= 3 chars) that appears inside another line's JP
must appear in that line's English as its EVENT English (glossary: technique names in dialogue = their EVENT English).

    python -X utf8 tools/techcheck.py [--kinds COMBO,SHOUT,EXE,S] [--all]

Prints id, JP name, EVENT English, the line's English. Exit 1 if any mismatch (a heuristic: split chants like
桃源・・・ / 極楽陣 are not matched, and a name inside a longer name is skipped).
"""
import argparse, glob, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Checked by hand: drawn-out shouts (Booolt), a word used as a verb (切り裂く, 励まし, 相射ち), the trial's list text.
WAIVE = {'SHOUT-0189', 'SHOUT-0537', 'SHOUT-0877', 'S29_2-0697', 'S34_2-0130', 'TRIAL-07',
         'TECHDESC-053', 'TECHDESC-064', 'TECHDESC-150', 'TECHDESC-162', 'TECHDESC-248', 'TECHDESC-265'}


def load():
    ja, en = {}, {}
    for f in glob.glob(os.path.join(ROOT, 'script', 'ja', '*.json')):
        for e in json.load(open(f, encoding='utf8')):
            ja[e['id']] = e
    for f in glob.glob(os.path.join(ROOT, 'script', 'en', '*.json')):
        en.update(json.load(open(f, encoding='utf8')))
    return ja, en


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--kinds', default='COMBO,SHOUT,EXE,TECHDESC,TRIAL,CHOICE,S')
    ap.add_argument('--all', action='store_true', help='include names under 3 chars')
    a = ap.parse_args()
    ja, en = load()
    names = {}
    for i, e in ja.items():
        if i.startswith('EVENT-') and e.get('field') == 'tech' and en.get(i):
            t = e['text']
            if (len(t) >= 3 or a.all) and not any(c in t for c in '（）'):
                names.setdefault(t, en[i])
    kinds = tuple(k + ('-' if k != 'S' else '') for k in a.kinds.split(','))
    bad = 0
    for i, e in sorted(ja.items()):
        if not i.startswith(kinds) or i.startswith('EVENT-') or i in WAIVE:
            continue
        t = e.get('text', '')
        hits = [n for n in names if n in t]
        hits = [n for n in hits if not any(n != m and n in m for m in hits)]
        for n in hits:
            want = names[n]
            got = en.get(i) or ''
            if want.lower() not in got.lower():
                bad += 1
                print(f'{i}\t{n}\t{want}\t{got[:90]!r}')
    print(f'techcheck: {bad} mismatches', file=sys.stderr)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
