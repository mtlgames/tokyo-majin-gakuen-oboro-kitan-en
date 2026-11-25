r"""Translation batches for translator agents (docs/translator-brief.md): split, check, merge, review pairs, reuse.

    python -X utf8 tools/batches.py reuse                  # English from the sister Kenpuuchou repo for identical JP
    python -X utf8 tools/batches.py split [--source scenario] [--only S27_1,S28_1] [--max-chars 3500] [--max 150]
    python -X utf8 tools/batches.py check b001            # until it prints OK (translators run this)
    python -X utf8 tools/batches.py merge b001 b002 .. [--partial]   # checked batches -> script/en/<file>.json
    python -X utf8 tools/batches.py pairs b001             # -> work/tl/b001.pairs.txt for the reviewer
    python -X utf8 tools/batches.py stats
    python -X utf8 tools/batches.py unify                  # branch repeats (same speaker + Japanese) -> same English
work/tl/<b>.tsv: '# ctx' lead-in lines, then id<TAB>speaker<TAB>form<TAB>limit<TAB>jp (rows joined by ' / ').
work/tl/<b>.out.tsv (agent): id<TAB>English, one line each; '\n' (backslash n) forces a row break.
work/tl/<b>.terms.txt: the glossary rows whose Japanese occurs in the batch.
Ported from the sister repo tools/batches.py (no TALK here; SYSTEM.ARC kinds COMBO SHOUT TECHDESC TRIAL CREDITS).
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import glyphs
import scenario as sc

TL = ROOT / 'work/tl'
SISTER = ROOT.parent / 'tokyo-majin-gakuen-kenpuuchou-psx'
# glossary ruling: of the named cast only Urami and Takamizawa keep a drawn-out ～ as "~" (bit parts may)
NO_TILDE = {'Kyouichi', 'Komaki', 'Misato', 'Daigo', 'Kyouko', 'Fujisaki', 'Mizuki', 'Maria', 'Amano', 'Umon',
            'Kisaragi', 'Hirasaka', 'Alan', 'Yukino', 'Hinano', 'Inugami', 'Shigure', 'Anko'}
STUB = 6                                         # letters: a shorter last row of a wrapped paragraph is a stub
DROP_G = {'Ryuu', "Ryuu's Voice", 'Akai'}       # glossary: dropped g ("stayin'") for these two only
VAR = re.compile(r'\{(?:pr\d+|pm|pn|pa)\}')
KANJI = re.compile(r'[一-鿿々ヶ]+')
KATA = re.compile(r'[゠-ヿー・]+')
HIRA = re.compile(r'[぀-ゟ]+')
# honorific after a name in the Japanese -> what the English must show (glossary rulings)
HONORIFIC = [(r'さん|サン', '-san'), (r'くん|クン|君', '-kun'), (r'ちゃん|チャン', '-chan'), (r'先輩|センパイ', 'senpai'),
             (r'先生|せんせ[いー]?|センセ[イー]?', 'sensei')]
TITLES = {'Director', 'Headmaster'}
SYSTEM_KINDS = ('COMBO', 'SHOUT', 'TECHDESC', 'TRIAL', 'CREDITS')
TABLES = ('ITEM', 'EVENT', 'EXE') + SYSTEM_KINDS


def glossary():
    """(speakers {jp: en}, terms [(jp, en)]): both tables of glossary.md."""
    text = (ROOT / 'glossary.md').read_text('utf-8')
    terms = []
    sec = text.split('## Terms', 1)[1].split('\n## ', 1)[0]
    for line in sec.splitlines():
        if line.startswith('|') and not line.startswith('|---'):
            jp, en = (c.strip() for c in line.strip('|').split('|')[:2])
            if jp != 'JP':
                terms.append((jp, en))
    return sc.speakers(), terms


def _ja(name):
    return json.loads((ROOT / 'script/ja' / f'{name}.json').read_text('utf-8'))


# ---- sources: every message a batch can hold, with its fit check ----

def scenario_msgs(only=None):
    sp = sc.speakers()
    for f in sorted((ROOT / 'script/ja').glob('S[0-9]*.json')):
        if only and f.stem not in only:
            continue
        for d in json.loads(f.read_text('utf-8')):
            m = sc.Message(**d)
            tag = sp.get(m.speaker, m.speaker) if m.kind == 'dialog' else '-'
            tag_cells = 2 + (glyphs.cells(tag) if m.speaker in sp else len(m.speaker)) if m.kind == 'dialog' else 0
            if m.kind in sc.LIMIT:
                limit = f'1 line, {sc.LIMIT[m.kind] * 2} letters'
            else:
                limit = f'{(sc.ROW_CELLS - tag_cells) * 2} letters a row, 2 rows a box, <= {sc.MAX_BOXES} boxes'
            yield {'id': m.id, 'file': f.stem, 'speaker': tag, 'jpspeaker': m.speaker, 'form': m.kind, 'limit': limit,
                   'jp': m.text, 'fit': lambda en, m=m: sc.encode_en(m, en, sp),
                   'cells': None if m.kind in sc.LIMIT else sc.ROW_CELLS - tag_cells}


def choice_msgs(only=None):
    def fit(en):
        if '\n' in en or len(glyphs.encode(en)) > sc.CHOICE_MAX:
            raise ValueError(f'choice holds one line of {sc.CHOICE_MAX} letters')
        return [en]
    for d in _ja('CHOICE'):
        if not only or d['id'].rsplit('-', 1)[0] in only or 'CHOICE' in only:
            yield {'id': d['id'], 'file': 'CHOICE', 'speaker': '-', 'form': 'choice',
                   'limit': f'1 line, {sc.CHOICE_MAX} letters', 'jp': d['text'], 'fit': fit}


def table_msgs(only=None):
    """Item / technique descriptions, combo incantations, battle shouts, names, EXE strings, credits. Widths:
    docs/re/windows.md (measured where the encoders say so, else the widest Japanese row)."""
    import event
    import exe
    import item
    import system
    if not only or 'EXE' in only:
        for m in _ja('EXE'):
            if exe.keep_jp(m) or m.get('kana'):     # tables, symbols; kana readings: build.py blanks them (D10)
                continue
            if exe.SPEAKERS[0] <= int(m['id'][4:], 16) < exe.SPEAKERS[1]:
                continue                    # build.py copies the speaker tags
            n = len(re.split('\r\n|\r', m['text']))
            form = 'exe-short' if n == 1 and exe.width(m) <= 8 else 'exe'
            yield {'id': m['id'], 'file': 'EXE', 'speaker': '-', 'form': form,
                   'jp': re.sub('\r\n|\r', '\n', m['text']),
                   'limit': f'{exe.width(m) * 2} letters a row' + (f', <= {n} rows' if n > 1 else ', 1 line'),
                   'fit': lambda en, m=m: [exe.encode_en(m, en)]}
    if not only or 'ITEM' in only:
        for m in _ja('ITEM'):
            yield {'id': m['id'], 'file': 'ITEM', 'speaker': '-', 'form': 'item', 'jp': m['text'],
                   'limit': f'{item.ROW_CELLS * 2} letters a row, <= {item.MAX_ROWS} rows',
                   'fit': lambda en, m=m: [item.encode_en(m, en)]}
    if not only or 'EVENT' in only:
        for m in _ja('EVENT'):
            if m['field'].endswith('kana'):
                continue
            lim = event.LIMIT.get(m['field'])
            yield {'id': m['id'], 'file': 'EVENT', 'speaker': '-', 'form': m['field'], 'jp': m['text'],
                   'limit': f'1 line, {lim} letters' if lim else '1 line, short',
                   'fit': lambda en, m=m: [event.encode_en(m, en)]}
    for kind in SYSTEM_KINDS:
        if only and kind not in only:
            continue
        cells, rows, _ = system.FIT[kind]
        for m in _ja(kind):
            lim = f'{cells * 2} letters a row, ' + (f'<= {rows} rows' if rows else
                                                    'rows as in the Japanese (keep blank rows; one row per JP row)')
            if kind == 'TRIAL':
                lim += f'; rows 1-{system.TRIAL_PANEL[0]} at most {system.TRIAL_PANEL[1] * 2} letters'
            yield {'id': m['id'], 'file': kind, 'speaker': '-', 'form': kind.lower(), 'jp': m['text'], 'limit': lim,
                   'fit': lambda en, m=m: [system.encode_en(m, en)]}


SOURCES = {'scenario': scenario_msgs, 'choice': choice_msgs, 'table': table_msgs}


def file_of(i):
    """The script/en file a message id belongs to."""
    head = i.split('-')[0]
    return 'CHOICE' if re.search(r'-C\d+$', i) else head if head in TABLES else i.rsplit('-', 1)[0]


def all_msgs(only=None):
    return [m for src in SOURCES.values() for m in src(only)]


def english(file):
    f = ROOT / 'script/en' / f'{file}.json'
    return json.loads(f.read_text('utf-8')) if f.exists() else {}


def write_en(file, en):
    (ROOT / 'script/en').mkdir(exist_ok=True)
    (ROOT / 'script/en' / f'{file}.json').write_text(json.dumps(dict(sorted(en.items())), ensure_ascii=False, indent=1),
                                                    'utf-8', newline='\n')


# ---- reuse ----

def reuse(min_len=6):
    """English from the sister PS1 Kenpuuchou repo (same engine, same cast) for Japanese that is identical there:
    tables by text, scenario lines by (speaker, text) of at least min_len characters, only where the sister has one
    English for it and it fits here. Lines it fills are reviewed like any batch (pairs files)."""
    sis = collections.defaultdict(collections.Counter)
    for f in sorted((SISTER / 'script/ja').glob('*.json')):
        enf = SISTER / 'script/en' / f.name
        if not enf.exists():
            continue
        en = json.loads(enf.read_text('utf-8'))
        scen = f.stem[:1] == 'S' and f.stem[1:3].isdigit()
        for d in json.loads(f.read_text('utf-8')):
            if d.get('id') in en and d.get('text'):
                sis[(d.get('speaker') if scen else '*', d['text'])][en[d['id']]] += 1
    filled = collections.defaultdict(dict)
    n = collections.Counter()
    sp, terms = glossary()
    names = name_terms(sp, terms)
    cache = {}
    for m in all_msgs():
        en = cache.setdefault(m['file'], english(m['file']))
        if m['id'] in en or not m['jp'].strip():
            continue
        scen = m['file'][:1] == 'S' and m['file'][1:3].isdigit()
        if scen and len(m['jp']) < min_len:
            continue
        c = sis.get((m.get('jpspeaker') if scen else '*', m['jp']))
        if not c or len(c) > 1:
            continue
        e = next(iter(c))
        errs, warns = lint(m, e, sp, names)
        if errs:
            n['lint', m['file'] if not scen else 'S'] += 1
            continue
        if any('WIDEN' in w for w in warns):
            n['widen', m['file']] += 1
        filled[m['file']][m['id']] = e
        n['ok', m['file'] if not scen else 'S'] += 1
    for file, new in filled.items():
        write_en(file, {**english(file), **new})
    for k in sorted(n):
        print(*k, n[k])


# ---- split ----

def split(source, only, max_chars, max_n):
    TL.mkdir(parents=True, exist_ok=True)
    queued = set()
    for f in TL.glob('b[0-9][0-9][0-9].tsv'):
        queued |= {l.split('\t', 1)[0] for l in f.read_text('utf-8').splitlines() if l and not l.startswith('#')}
    nums = [int(f.name[1:4]) for f in TL.glob('b[0-9][0-9][0-9].tsv')]
    n = max(nums, default=0)
    _, terms = glossary()
    msgs = list(SOURCES[source](only))
    en_cache = {}
    todo = collections.defaultdict(list)            # file -> [(index, msg)] still without English
    for i, m in enumerate(msgs):
        en = en_cache.setdefault(m['file'], english(m['file']))
        if m['id'] not in en and m['id'] not in queued and m['jp'].strip():
            todo[m['file']].append((i, m))
    batches = []
    for file, ms in todo.items():                   # even chunks per file: no 3-message tail batches
        chars = sum(len(m['jp']) for _, m in ms)
        k = max(-(-chars // max_chars), -(-len(ms) // max_n))
        cur, acc, cuts = [], 0, 1
        for im in ms:
            cur.append(im)
            acc += len(im[1]['jp'])
            if acc >= chars * cuts / k and cuts < k:
                batches.append(cur)
                cur, cuts = [], cuts + 1
        if cur:
            batches.append(cur)
    for b in batches:
        n += 1
        name = f'b{n:03d}'
        out = TL / f'{name}.tsv'
        assert not out.exists(), f'{out} exists'
        lines, prev = [], None
        for i, m in b:
            if prev is None or i != prev + 1:        # lead-in before every gap: the messages that precede it
                for j in range(max(0, i - (3 if prev is None else 2), (prev if prev is not None else -1) + 1), i):
                    c = msgs[j]
                    if c['file'] == m['file']:
                        e = en_cache[c['file']].get(c['id'])
                        lines.append(f'# ctx\t{c["speaker"]}\t{c["jp"].replace(chr(10), " / ")}' +
                                     (f'\t{e.replace(chr(10), " / ")}' if e else ''))
            prev = i
            lines.append('\t'.join([m['id'], m['speaker'] or '-', m['form'], m['limit'], m['jp'].replace('\n', ' / ')]))
        out.write_text('\n'.join(lines) + '\n', 'utf-8', newline='\n')
        jp = ''.join(m['jp'] for _, m in b)
        rows = [f'| {a} | {e} |' for a, e in terms if term_in(a, jp)]
        (TL / f'{name}.terms.txt').write_text('\n'.join(['| JP | EN |'] + rows) + '\n', 'utf-8', newline='\n')
        print(name, b[0][1]['id'], '..', b[-1][1]['id'], len(b), 'msgs', len(jp), 'chars')


# ---- check ----

def read_in(name):
    return [l.split('\t') for l in (TL / f'{name}.tsv').read_text('utf-8').splitlines() if l and not l.startswith('#')]


def read_out(name):
    out, dup = {}, []
    f = TL / f'{name}.out.tsv'
    for k, l in enumerate(f.read_text('utf-8').splitlines(), 1):
        if not l.strip():
            continue
        if '\t' not in l:
            raise SystemExit(f'{f.name}:{k}: no tab: {l[:60]!r}')
        i, en = l.split('\t', 1)
        if i in out:
            dup.append(i)
        out[i] = en
    return out, dup


def term_in(term, jp):
    """Term occurs as a word: katakana/hiragana only as a whole run (ミン inside タイミング is not a term), kanji
    anywhere in a kanji run, mixed-script terms as a substring."""
    for rx in (KATA, HIRA):
        if rx.fullmatch(term):
            return term in rx.findall(jp)
    if KANJI.fullmatch(term):
        jp = jp.replace('東京都', '東京')     # 京都 (Kyoto) inside 東京都内 is not a term
        return any(term in run for run in KANJI.findall(jp))
    return term in jp


def widen(m):
    """Fields whose budget is the Japanese width or a strcpy size, not a measured window (docs/re/windows.md): names
    and places in EVENT, every EXE string. Per D4 the English keeps its full glossary form and phase 7 widens the
    field (relocation, smaller font); a fit failure there is a note, not an error."""
    return m['file'] == 'EXE' or m['file'] == 'EVENT' and m['form'] in ('surname', 'given', 'nickname', 'place')


def lint(m, en, sp, names):
    """(errors, warnings) for one English line against its message."""
    i, errs, warn = m['id'], [], []
    if not en.strip():
        return [f'{i}: empty'], []
    # symbols kept from the Japanese (☆ ★ labels in exe.PACKED keep their bytes) are not English to check
    bad = sorted({c for c in en if not (32 <= ord(c) < 127 or c == '\n' or c in m['jp'] and not c.isalnum())})
    if bad or '\t' in en:
        return [f'{i}: non-ASCII {bad}'], []
    if '*' in en:
        errs.append(f'{i}: no asterisks (sounds as words: "Sniff...")')
    if '~' in en and m['speaker'] in NO_TILDE:
        errs.append(f'{i}: no "~" for {m["speaker"]} (only Urami and Takamizawa keep it)')
    if m['speaker'] not in DROP_G | {'', '-', None} and re.search(r"[a-z]in'(?![a-z])", en):
        errs.append(f'{i}: dropped g ("-in\'") is for Ryuu and Akai only (glossary)')
    if '！？' in m['jp'] and '？！' not in m['jp'] and re.search(r'\?!(?!!)', en):
        errs.append(f'{i}: house style: ！？ = "!?"')
    if sorted(VAR.findall(m['jp'])) != sorted(VAR.findall(en)):
        errs.append(f'{i}: name variables {VAR.findall(m["jp"])} -> {VAR.findall(en)}')
    if re.search(r'\{(?:pr\d+|pm|pn|pa)\}[A-Za-z]|[A-Za-z]\{(?:pr\d+|pm|pn|pa)\}', en):
        errs.append(f'{i}: letters glued to a name variable')
    if re.search(r'\{pr\d+\}-?(san|kun|chan|senpai|sensei)', en, re.I):
        errs.append(f'{i}: {{prNN}} already has its honorific')
    try:
        lines = m['fit'](en)
        if len(lines) > 2 and m['form'] == 'dialog':
            warn.append(f'{i}: {(len(lines) + 1) // 2} boxes')
    except ValueError as e:
        (warn if widen(m) else errs).append(f'{e}' + (' (WIDEN: phase 7 engine work, keep the full form)'
                                                       if widen(m) else ''))
    for para in en.split('\n') if m.get('cells') else ():
        try:
            rows = glyphs.wrap(para, m['cells'])
        except ValueError:
            break
        if len(rows) > 1 and len(rows[-1]) < STUB:
            errs.append(f'{i}: last row {rows[-1]!r} is a stub (< {STUB} letters even balanced): rephrase')
    jp = re.sub(r'¦[^«]*«([^»]*)»', r'\1', m['jp'])     # ruby: the reading is what is said
    for a, e in names:
        if a not in jp:
            continue
        if any(a != b and a in b and b in jp for b, _ in names):
            continue        # 鬼道 inside 鬼道衆: the longer term is checked instead
        if a in jp and not any(x.lower() in en.replace('|', '').lower() for x in e.split(' / ')) and term_in(a, jp):
            # short one-line fields (6-byte name records too): a term that can't fit is a warning
            (warn if m['form'] in sc.LIMIT or m['form'] in ('exe-short', 'shout', 'tech', 'place', 'goal',
                                                              'surname', 'given')
             else errs).append(f'{i}: glossary {a} = {e} missing')
        for jh, eh in HONORIFIC:
            if e in TITLES or not e[:1].isupper():
                break       # titles and common nouns take none
            if re.search(re.escape(a) + f'(?:{jh})', jp) and eh not in en.lower():
                errs.append(f'{i}: {a}+honorific -> "{eh}" missing')
    return errs, warn


def name_terms(sp, terms):
    # in-text names: glossary terms (2+ chars) and speaker names that are part of a term (天野 -> Eri Amano)
    term_words = {w for _, e in terms for w in e.split()}
    term_words -= {w for e in sp.values() if ' ' in e and '&' not in e and "'" not in e for w in e.split()}
    return [(a, e) for a, e in terms if len(a) >= 2 and not e.startswith(('-', '('))] + \
        [(a, e) for a, e in sp.items() if len(a) >= 2 and e in term_words]


def check(name):
    sp, terms = glossary()
    byid = {m['id']: m for m in all_msgs({file_of(r[0]) for r in read_in(name)})}
    ids = [r[0] for r in read_in(name)]
    out, dup = read_out(name)
    errs, warn = [], []
    errs += [f'duplicate id {i}' for i in dup]
    errs += [f'missing {i}' for i in ids if i not in out]
    errs += [f'extra id {i}' for i in out if i not in ids]
    names = name_terms(sp, terms)
    for i in ids:
        if i not in out or i not in byid:
            continue
        e, w = lint(byid[i], out[i].replace('\\n', '\n'), sp, names)
        errs += e
        warn += w
    for e in errs:
        print('ERROR', e)
    for w in warn:
        print('note ', w)
    print('OK' if not errs else f'{len(errs)} errors', f'({len(ids)} ids, {len(warn)} notes)')
    return errs


# ---- merge / pairs / stats ----

def merge(names, partial=False):
    """partial: merge the lines that pass and leave the failing ids without English (Japanese in the build)."""
    bad = {}
    for name in names:
        errs = check(name)
        if errs and not partial:
            raise SystemExit(f'{name}: fix the errors first')
        bad[name] = {e.split(':')[0].split()[-1] for e in errs}
    for name in names:
        out, _ = read_out(name)
        out = {i: en for i, en in out.items() if i not in bad[name]}
        files = collections.defaultdict(dict)
        for i, en in out.items():
            files[file_of(i)][i] = en.replace('\\n', '\n')
        for file, new in files.items():
            write_en(file, {**english(file), **new})
        print(name, 'merged', len(out))


# Repeats whose English differs on purpose (context): "What in the world was that..." after regaining movement,
# Narutaki's "yourself"/"yourselves" in two branches (check the party in each in phase 8), "N-Not at all!"
# answering a different question.
UNIFY_KEEP = {'S27_1-0914', 'S27_1-1189', 'S32_1-0255'}


def unify():
    """Same speaker + same Japanese in one script (branch repeats) -> the English of the first one translated.
    Choices unify only under the same question."""
    n = 0
    for f in sorted((ROOT / 'script/ja').glob('S[0-9]*.json')):
        en, first, k, asked = english(f.stem), {}, n, None
        for d in json.loads(f.read_text('utf-8')):
            i, key = d['id'], (d['speaker'], d['text'])
            asked = d['text']
            if i in en and '！？' in d['text'] and '？！' not in d['text'] and re.search(r'\?!(?!!)', en[i]):
                en[i], n = re.sub(r'\?!(?!!)', '!?', en[i]), n + 1     # house style: ！？ = "!?"
            if i in en and len(d['text']) >= 12 and i not in UNIFY_KEEP:     # short lines change with context
                e = first.setdefault(key, en[i])
                if en[i] != e:
                    en[i], n = e, n + 1
        if n > k:
            write_en(f.stem, en)
    print('unified', n, 'repeats')


def pairs(name, rows=None, out=None, dest=None):
    rows = rows or read_in(name)
    out = out if out is not None else read_out(name)[0]
    msgs = all_msgs({file_of(r[0]) for r in rows})
    pos = {m['id']: k for k, m in enumerate(msgs)}
    lines, mine, shown = [], {r[0] for r in rows}, set()
    for r in rows:         # each message once, in order: batch lines '>>', +-2 context lines unmarked
        k = pos[r[0]]
        js = [j for j in range(k - 2, k + 3) if 0 <= j < len(msgs) and j not in shown]
        if js and js[0] - 1 not in shown and lines:
            lines.append('')
        for j in js:
            shown.add(j)
            c = msgs[j]
            en = out.get(c['id']) or english(c['file']).get(c['id'], '')
            mark = '>>' if c['id'] in mine else '  '
            lines.append(f'{mark} {c["id"]} | {c["speaker"]} | {c["jp"].replace(chr(10), " / ")} | '
                         f'{en.replace(chr(10), " / ")}')
    dest = dest or TL / f'{name}.pairs.txt'
    dest.write_text('\n'.join(lines), 'utf-8', newline='\n')
    print(dest)


def lint_all():
    """Every English line in script/en against its message: errors are lines the build would drop or the glossary
    forbids."""
    sp, terms = glossary()
    names = name_terms(sp, terms)
    n, errs = 0, []
    cache = {}
    for m in all_msgs():
        en = cache.setdefault(m['file'], english(m['file'])).get(m['id'])
        if en is None:
            continue
        n += 1
        errs += lint(m, en, sp, names)[0]
    for e in errs:
        print('ERROR', e)
    print(f'{n} lines, {len(errs)} errors')
    return errs


def stats():
    per = collections.Counter()
    cache = {}
    for m in all_msgs():
        en = cache.setdefault(m['file'], english(m['file']))
        k = 'scenario' if m['file'][:1] == 'S' and m['file'][1:3].isdigit() else m['file']
        if not m['jp'].strip():
            continue
        per[k, 'n'] += 1
        per[k, 'en'] += m['id'] in en
    for k in sorted({k for k, _ in per}):
        print(f'{k}: {per[k, "en"]}/{per[k, "n"]}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['split', 'check', 'merge', 'pairs', 'stats', 'unify', 'reuse', 'lint'])
    ap.add_argument('batches', nargs='*')
    ap.add_argument('--source', default='scenario', choices=list(SOURCES))
    ap.add_argument('--only', type=lambda s: set(s.split(',')))
    ap.add_argument('--partial', action='store_true', help='merge: skip failing ids instead of refusing')
    ap.add_argument('--max-chars', type=int, default=3500)
    ap.add_argument('--max', type=int, default=150)
    a = ap.parse_args()
    if a.cmd == 'split':
        split(a.source, a.only, a.max_chars, a.max)
    elif a.cmd == 'check':
        sys.exit(1 if any([check(b) for b in a.batches]) else 0)
    elif a.cmd == 'merge':
        merge(a.batches, a.partial)
    elif a.cmd == 'pairs':
        for b in a.batches:
            pairs(b)
    elif a.cmd == 'unify':
        unify()
    elif a.cmd == 'reuse':
        reuse()
    elif a.cmd == 'lint':
        sys.exit(1 if lint_all() else 0)
    else:
        stats()
