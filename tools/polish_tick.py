"""Tick docs/polish.md lines from a decisions TSV (polish.md line number<TAB>'fixed: ..' or 'waived: ..'; last row
per line wins). Prints the open lines left.

    python -X utf8 tools/polish_tick.py work/polish_ticks.tsv [--write]
"""
import sys

P = 'docs/polish.md'
lines = open(P, encoding='utf8').read().split('\n')
dec = {}
for row in open(sys.argv[1], encoding='utf8').read().splitlines():
    if row.strip():
        n, note = row.split('\t', 1)
        assert note.startswith(('fixed', 'waived')), row
        dec[int(n)] = note
for n, note in sorted(dec.items()):
    l = lines[n - 1]
    assert l.startswith(('- [ ]', '- [x]')), (n, l[:60])
    k = n    # the note goes after the item's last continuation line
    while k < len(lines) and lines[k].startswith('  '):
        k += 1
    if l.startswith('- [x]'):       # re-tick: replace the note this tool appended
        assert lines[k - 1].endswith('**'), (n, lines[k - 1][-60:])
        lines[k - 1] = lines[k - 1][:lines[k - 1].rindex(' **', 0, -2)]
    lines[n - 1] = '- [x]' + lines[n - 1][5:]
    lines[k - 1] += f' **{note}**'
left = [i + 1 for i, l in enumerate(lines) if l.startswith('- [ ]')]
print(len(dec), 'ticked;', len(left), 'open:', left[:40])
if '--write' in sys.argv:
    open(P, 'w', encoding='utf8', newline='\n').write('\n'.join(lines))
