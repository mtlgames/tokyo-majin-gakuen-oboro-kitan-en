"""Text groups for the width gate: writes work/boxes_text.tsv ("id<TAB>group<TAB>jp<TAB>en", rows joined by \\n)
for $SKILL/scripts/boxes.py with docs/boxes.tsv.

    python -X utf8 tools/boxtext.py [--out work/boxes_text.tsv]
    python -X utf8 $SKILL/scripts/boxes.py work/boxes_text.tsv docs/boxes.tsv

English rows are laid out as the encoders lay them out (glyphs.wrap at each encoder's width), so the gate checks the
rows the game draws. boxes.py counts a letter 1 and a full-width character 2, so a 12 px cell of two paired letters
is 2. Speaker tags go in front of dialogue row 0 (and its indent on later rows) as the game draws them. Name codes
count their field: {pm}/{pn} 3 cells, {pa} 6, {prNN} 7 (glyphs.NAME_CELLS / PR_CELLS); in the Japanese a cast name
counts 5 kanji (the longest cast name).
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import glyphs  # noqa: E402
import scenario  # noqa: E402
import system  # noqa: E402
import item  # noqa: E402

EN_TOKEN = {'pm': 'X' * 6, 'pn': 'X' * 6, 'pa': 'X' * 12}
JP_TOKEN = {'pm': '亜' * 3, 'pn': '亜' * 3, 'pa': '亜' * 6}


def _sub(text, table, pr, pct):
    text = re.sub(r'\{(pr\d+|pm|pn|pa)\}', lambda m: table.get(m[1], pr), text)
    return re.sub(r'%\d*[sd]', pct, text)


def en_rows(rows):
    return [_sub(glyphs.normalize(r), EN_TOKEN, 'X' * 2 * glyphs.PR_CELLS, 'XXXX') for r in rows]


def jp_rows(text):
    text = re.sub(r'¦([^«]*)«[^»]*»', r'\1', text)        # ruby: the base draws in the row, the reading above it
    return _sub(text, JP_TOKEN, '亜' * 5, '亜亜').split('\n')


def load(name, lang):
    return json.loads((ROOT / 'script' / lang / f'{name}.json').read_text('utf-8'))


def scenario_rows(speakers):
    for f in sorted((ROOT / 'script/ja').glob('S*_*.json')):
        en = load(f.stem, 'en')
        for d in json.loads(f.read_text('utf-8')):
            t = en.get(d['id'], '')
            kind = d['kind']
            if kind == 'caption':
                yield d['id'], 'caption', jp_rows(d['text']), en_rows([t]) if t else []
                continue
            tag, jtag, cells = '', '', 0
            if kind == 'dialog':
                name = speakers.get(d['speaker'])
                tag = '【' + (name or d['speaker']) + '】'
                jtag = '【' + d['speaker'] + '】'
                cells = 2 + (glyphs.cells(name) if name else len(d['speaker']))
            rows = en_rows(glyphs.wrap(t, scenario.ROW_CELLS - cells)) if t else []
            rows = [(tag if k % scenario.MAX_ROWS == 0 else '　' * cells) + r for k, r in enumerate(rows)]
            jr = jp_rows(d['text'])
            jr = [(jtag if k == 0 else '　' * (d['indent'][k - 1] if k - 1 < len(d['indent']) else 0)) + r
                  for k, r in enumerate(jr)]
            yield d['id'], 'dialogue' if kind == 'dialog' else 'narration', jr, rows


def system_rows(kind):
    en = load(kind, 'en')
    cells, max_rows, _ = system.FIT[kind]
    for d in load(kind, 'ja'):
        t = en.get(d['id'], '')
        if max_rows is None:
            rows = [r for row in t.split('\n') for r in (glyphs.wrap(row, cells) if row.strip() else [row])] if t else []
        else:
            rows = glyphs.wrap(t, cells) if t else []
        jr = jp_rows(d['text'])
        if kind == 'TRIAL':
            p = system.TRIAL_PANEL[0]
            yield d['id'], 'trial_panel', jr[:p], en_rows(rows[:p])
            if len(jr) > p or len(rows) > p:
                yield d['id'] + '#2', 'trial_box', jr[p:], en_rows(rows[p:])
        else:
            yield d['id'], kind.lower(), jr, en_rows(rows)


def all_rows():
    yield from scenario_rows(scenario.speakers())
    en = load('CHOICE', 'en')
    for d in load('CHOICE', 'ja'):
        yield d['id'], 'choice', jp_rows(d['text']), en_rows([en[d['id']]]) if d['id'] in en else []
    en = load('ITEM', 'en')
    for d in load('ITEM', 'ja'):
        t = en.get(d['id'], '')
        yield d['id'], 'item', jp_rows(d['text']), en_rows(glyphs.wrap(t, item.ROW_CELLS)) if t else []
    for kind in ('TECHDESC', 'COMBO', 'SHOUT', 'TRIAL', 'CREDITS'):
        yield from system_rows(kind)
    for name, group in (('EVENT', 'event'), ('EXE', 'exe')):     # strips and per-string fields: the encoders own them
        en = load(name, 'en')
        for d in load(name, 'ja'):
            yield d['id'], group, d['text'].replace('\r\n', '\n').replace('\r', '\n').split('\n'), \
                en.get(d['id'], '').split('\n')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--out', default=str(ROOT / 'work/boxes_text.tsv'))
    a = ap.parse_args()
    out = []
    for id_, group, jp, en in all_rows():
        row = [id_, group, '\\n'.join(jp), '\\n'.join(en)]
        row = [c.replace('\t', ' ') for c in row]
        assert len(row) == 4
        out.append('\t'.join(row))
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text('\n'.join(out) + '\n', 'utf-8')
    print(f'{a.out}: {len(out)} rows')


if __name__ == '__main__':
    main()
