r"""Terms pass before translation: katakana runs, kanji compounds and 『』-quoted names that recur across scenario
files and that no glossary row (Speakers or Terms) covers. Prints count, file count, the run, and one sample line.

    python -X utf8 tools/termscan.py [--min 4] [--files 2]
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import batches

RUNS = [re.compile(r'[ァ-ヺー・]{3,}'), re.compile(r'[一-鿿々]{2,}'), re.compile(r'『([^』]{2,12})』')]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--min', type=int, default=4)
    ap.add_argument('--files', type=int, default=2)
    a = ap.parse_args()
    sp, terms = batches.glossary()
    known = set(sp) | {j for j, _ in terms}
    cnt, files, sample = collections.Counter(), collections.defaultdict(set), {}
    for f in sorted((ROOT / 'script/ja').glob('S[0-9]*.json')):
        for m in json.loads(f.read_text('utf-8')):
            text = re.sub(r'¦([^«]*)«[^»]*»', r'\1', m['text'])
            for rx in RUNS:
                for w in rx.findall(text):
                    if any(w in k or k in w for k in known if len(k) >= 2):
                        continue
                    cnt[w] += 1
                    files[w].add(f.stem)
                    sample.setdefault(w, text.replace('\n', ''))
    for w, n in cnt.most_common():
        if n >= a.min and len(files[w]) >= a.files:
            print(n, len(files[w]), w, '|', sample[w][:40])


if __name__ == '__main__':
    main()
