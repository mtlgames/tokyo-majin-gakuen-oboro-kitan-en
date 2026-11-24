"""Recover reviewer-subagent final reports from Claude Code subagent transcripts.

The report is the input of the last tool_use whose result says "Report delivered".
"""
import json, sys, re, glob, os
root = sys.argv[1]
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
n = 0
for f in sorted(glob.glob(os.path.join(root, '**', 'subagents', '*.jsonl'), recursive=True)):
    L = []
    for line in open(f, encoding='utf8'):
        try:
            L.append(json.loads(line))
        except Exception:
            pass
    if not L:
        continue
    c0 = (L[0].get('message') or {}).get('content')
    first = c0 if isinstance(c0, str) else json.dumps(c0, ensure_ascii=False)
    if 'reviewer-brief' not in first:
        continue
    uses = {}
    rep = None
    for o in L:
        m = o.get('message') or {}
        c = m.get('content')
        if not isinstance(c, list):
            continue
        for x in c:
            if not isinstance(x, dict):
                continue
            if x.get('type') == 'tool_use':
                uses[x['id']] = x.get('input')
            if x.get('type') == 'tool_result' and 'Report delivered' in json.dumps(x.get('content'), ensure_ascii=False):
                inp = uses.get(x.get('tool_use_id'))
                if inp:
                    rep = inp
    if rep is None:
        continue
    if isinstance(rep, dict):
        texts = [v for v in rep.values() if isinstance(v, str)]
        rep = max(texts, key=len) if texts else json.dumps(rep, ensure_ascii=False, indent=1)
    bs = sorted(set(re.findall(r'\bb\d{3}\b', first)))
    name = '_'.join(bs) if bs else os.path.basename(f)[6:14]
    p = os.path.join(out, f'{name}.review.md')
    k = 2
    while os.path.exists(p):
        p = os.path.join(out, f'{name}.r{k}.review.md'); k += 1
    with open(p, 'w', encoding='utf8') as w:
        w.write(f'<!-- recovered from subagent transcript {os.path.basename(f)} -->\n'
                f'<!-- prompt: {first[:300]} -->\n\n{rep}\n')
    n += 1
print(n, 'reports written')
for p in sorted(os.listdir(out)):
    print(p, os.path.getsize(os.path.join(out, p)))
