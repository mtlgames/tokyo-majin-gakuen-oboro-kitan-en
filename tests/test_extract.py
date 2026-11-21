"""Phase 4: every extractor roundtrips the original bytes, script/ja matches what they extract now, and every
Japanese run on the disc is extracted or waived (tools/textcov.py). ~4 s, so not marked slow: it gates every commit
(skipped when work/disc/tree is absent)."""
import json
import sys
from dataclasses import asdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
TREE = ROOT / 'work/disc/tree'

pytestmark = [pytest.mark.skipif(not TREE.is_dir(), reason='disc not unpacked')]


@pytest.mark.parametrize('mod', ['item', 'event', 'system', 'exe'])
def test_roundtrip(mod):
    assert __import__(mod).roundtrip(TREE)


def test_scenario_lines_covered():
    """Every non-ASCII line of each scenario text entry is inside a message (as `scenario.py roundtrip` checks);
    '/N comment' labels and 'command/comment' lines are dev notes."""
    import scenario
    for sid, _, ents, ti in scenario.scripts((TREE,)):
        t = scenario.text_of(ents[ti])
        covered = {k for m in scenario.parse(t, sid) for k in range(m.first, m.last + 1)}
        miss = [k for k, (s, _) in enumerate(scenario._lines(t))
                if k not in covered and (s is None or not s.split('/')[0].isascii())]
        assert miss == [], (sid, miss[:5])


def test_choices_roundtrip():
    import scenario
    for sid, _, ents, ti in scenario.scripts((TREE,)):
        fl = ents[ti - 1]
        assert scenario.patch_choices(fl, sid, lambda _, s: s.encode('cp932')) == fl, sid


def _ja(name):
    return json.loads((ROOT / f'script/ja/{name}.json').read_text('utf-8'))


def test_script_ja_current():
    """script/ja is what the extractors give today (re-run `python -X utf8 tools/<mod>.py extract` after a change)."""
    import event
    import exe
    import item
    import scenario
    import system
    assert _ja('ITEM') == item.parse(item.load(TREE)[0])
    assert _ja('EVENT') == event.parse(event.load(TREE)[0])
    assert _ja('EXE') == exe.parse(exe.load(TREE))
    for kind, msgs in system.parse(system.load(TREE)[0]).items():
        assert _ja(kind) == msgs, kind
    ch = []
    for sid, _, ents, ti in scenario.scripts((TREE,)):
        assert _ja(sid) == [asdict(m) for m in scenario.parse(scenario.text_of(ents[ti]), sid)], sid
        ch += [{'id': cid, 'text': t} for cid, _, t in scenario.choices(ents[ti - 1], sid)]
    assert _ja('CHOICE') == ch


def test_coverage():
    import textcov
    assert textcov.uncovered(TREE) == []


def test_coverage_catches_a_gap():
    """Self-check: drop one extractor's claim and the runs it held come back uncovered."""
    import textcov
    cov = textcov.extracted(TREE)
    del cov[('DATA2/SYSTEM.ARC', 477)]
    assert {(p, k) for p, k, _, _ in textcov.uncovered(TREE, cov)} == {('DATA2/SYSTEM.ARC', 477)}
