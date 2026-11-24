"""Minor bullets from reviewer reports -> polish.md lines; tick the ones whose suggestion is already in script/en."""
import glob, json, os, re, sys
d = sys.argv[1]
en = {}
for f in glob.glob('script/en/*.json'):
    en.update(json.load(open(f, encoding='utf8')))
ID = re.compile(r'\b((?:S\d\d_\d+|EXE|ITEM|EVENT|COMBO|SHOUT|TECHDESC|TRIAL|CHOICE|CREDITS)-[0-9A-Fa-fC]+(?:-\d+)?)')
SKIP = re.compile(r'^(none\.?|n/a)$|\bok\.?\)?$|okay\.?$|nothing to change|no change|keep as is\.?$|fine as is\.?$|acceptable\.?$|^\(none\)', re.I)


def norm(s):
    return re.sub(r'[^a-z0-9]+', ' ', s.lower()).strip()


lines, applied, kept = [], 0, 0
for name in sorted(os.listdir(d)):
    src = name.replace('.review.md', '')
    sec = None
    for line in open(os.path.join(d, name), encoding='utf8'):
        s = line.rstrip('\n')
        st = s.lstrip()
        if (st.startswith('#') or (st.startswith('**') and st.rstrip(':').endswith('**'))) and len(s) < 90:
            t = st.lower()
            sec = 'minor' if 'minor' in t else ('other' if st.startswith('#') or any(
                k in t for k in ('critical', 'important', 'glossary', 'assess', 'summary')) else sec)
            continue
        m = re.match(r'^\s*[-*]\s+(.*)', s)
        if sec != 'minor' or not m:
            continue
        body = m.group(1).strip()
        if SKIP.search(body):
            continue
        ids = ID.findall(body)
        quotes = [q for q in re.findall(r'"([^"]{6,})"', body)]
        cur = ' '.join(norm(en.get(i, '')) for i in ids)
        # suggestion = last quote, old text = first quote (when there are two or more)
        sugg = quotes[-1] if quotes else None
        old = quotes[0] if len(quotes) > 1 else None
        hit = bool(ids and sugg and norm(sugg) in cur and len(quotes) > 1
                   and not (old and norm(old) in cur and norm(old) not in norm(sugg)))
        if hit:
            applied += 1
            lines.append(f'- [x] {body}  _(review {src}; applied in phase 6)_')
        else:
            kept += 1
            lines.append(f'- [ ] {body}  _(review {src})_')
print(f'{applied} applied, {kept} open', file=sys.stderr)
print('\n'.join(lines))
