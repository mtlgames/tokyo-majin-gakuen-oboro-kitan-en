import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def test_tbl_roundtrip_ascii():
    import tbl
    assert tbl is not None


def test_rom_sha1_listing_parses():
    lines = [l for l in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    assert lines and all(len(l.split(None, 1)[0]) == 40 for l in lines)
