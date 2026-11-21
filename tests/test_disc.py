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


def test_cell_map_layout():
    """CELL header sizes match the entry; its layer count and size match the @MAP after it (tools/cellmap.py)."""
    import struct
    import arc
    ents = arc.parse((TREE / 'MAP.ARC').read_bytes())[0]
    n = 0
    for i, e in enumerate(ents):
        if e[:4] != b'CELL':
            continue
        tw, th, count, nclut, map_size = struct.unpack_from('<4HI', e, 4)
        assert 16 + 512 * nclut + count * tw * th <= len(e) < 16 + 512 * nclut + count * tw * th + 0x800, i
        layers, cols, rows = struct.unpack_from('<I2H', ents[i + 1], 4)
        assert ents[i + 1][:4] == b'@MAP' and layers == nclut, i
        assert map_size == 8 + 4 * layers + layers * cols * rows * 2, i
        n += 1
    assert n == 66


def test_scenario_roundtrip():
    import scenario
    n = 0
    for sid, _, ents, ti in scenario.scripts():
        t = scenario.text_of(ents[ti])
        assert scenario.rebuild(t, sid, scenario.encode_ja) == t, sid
        n += 1
    assert n == 34
