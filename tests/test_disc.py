"""Container and script roundtrips on the unpacked disc (work/disc/tree, from dumpsxiso). Slow: run with
`tools/check.py --slow`; skipped when the disc has not been unpacked."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
TREE = ROOT / 'work/disc/tree/DATA2'
NOT_ARC = {'SE.ARC', 'SKILL.ARC'}           # different container formats (docs/re/disc.md)

pytestmark = [pytest.mark.slow, pytest.mark.skipif(not TREE.is_dir(), reason='disc not unpacked')]


def test_arc_roundtrip():
    import arc
    n = 0
    for p in sorted(TREE.rglob('*.ARC')):
        if p.name in NOT_ARC or 'SOUND' in p.parts:
            continue
        data = p.read_bytes()
        ents, hs = arc.parse(data)
        assert arc.build(ents, hs) == data, p
        n += 1
    assert n >= 40


def test_scenario_roundtrip():
    import scenario
    n = 0
    for sid, _, ents, ti in scenario.scripts():
        t = scenario.text_of(ents[ti])
        assert scenario.rebuild(t, sid, scenario.encode_ja) == t, sid
        n += 1
    assert n == 34
