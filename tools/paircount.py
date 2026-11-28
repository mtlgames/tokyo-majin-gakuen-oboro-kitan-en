"""Pair-code budget: how many pair codes the whole English script needs (lint with the pool limit lifted).

    python -X utf8 tools/paircount.py [--top N]    # N: ids whose text holds the most pairs no other line uses
"""
import collections, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glyphs

budget = {h: len(p) for h, p in glyphs.POOLS.items()}
for h in glyphs.POOLS:
    glyphs.POOLS[h] = glyphs.POOLS[h] + [chr(0xE000 + k + 3000 * h) for k in range(3000)]   # fake overflow codes
import batches

owner = collections.defaultdict(set)
orig = glyphs.pair_code
cur = [None]


def track(pair):
    owner[pair].add(cur[0])
    return orig(pair)


glyphs.pair_code = track
sp, terms = batches.glossary()
names = batches.name_terms(sp, terms)
cache = {}
for m in batches.all_msgs():
    en = cache.setdefault(m['file'], batches.english(m['file'])).get(m['id'])
    if en is not None:
        cur[0] = m['id']
        batches.lint(m, en, sp, names)
print({('half' if h else 'full'): f'{glyphs.USED[h]}/{budget[h]}' for h in budget})
if '--top' in sys.argv:
    solo = collections.Counter(next(iter(ids)) for ids in owner.values() if len(ids) == 1)
    for i, n in solo.most_common(int(sys.argv[sys.argv.index('--top') + 1])):
        print(n, i)
