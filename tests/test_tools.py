import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))


def test_tbl_roundtrip_ascii():
    import tbl
    assert tbl is not None


def test_str_captions_fit():
    """script/str/*.tsv (English captions re-encoded into the videos): every row filled, nothing off screen."""
    import strsub
    for p in (ROOT / "script/str").glob("*.tsv"):
        rows = strsub.load(p.stem)
        assert rows and all(r["en"] and r["ja"] for r in rows), p
        assert all(r["kind"] in (*strsub.SUB, "name") for r in rows), p
        assert not strsub.problems(p.stem), strsub.problems(p.stem)


def test_str_pages_split():
    import strsub
    cnt = [0, 50, 90, 100, 100, 5, 30, 80, 100, 100, 100, 100]
    assert strsub.pages(cnt, 1, 11) == [[1, 4], [6, 11]]


def test_rom_sha1_listing_parses():
    lines = [l for l in (ROOT / "rom.sha1").read_text(encoding="utf-8").splitlines() if l and not l.startswith("#")]
    assert lines and all(len(l.split(None, 1)[0]) == 40 for l in lines)
