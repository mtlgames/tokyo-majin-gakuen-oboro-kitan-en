"""Phase 3 identity: dumpsxiso -> mkpsxiso rebuilds the disc byte-identical (~10 s), and a changed file's layout entry
points at its built copy. Slow; skips without the dump."""
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build

pytestmark = [pytest.mark.slow, pytest.mark.skipif(not build.CUE.is_file(), reason='no rom')]


def test_layout_redirect():
    work = build.unpack()
    new = Path('X:/new.ARC')
    xml = build.layout(work, {'DATA2/EX/S27_1.ARC': new})
    assert xml.count(f'source="{new.as_posix()}"') == 1, 'changed file not redirected'
    line = next(l for l in xml.splitlines() if 'X:/new.ARC' in l)
    assert '<file name="S27_1.ARC"' in line and line.count('source=') == 1
    with pytest.raises(AssertionError):
        build.layout(work, {'DATA2/NOPE.ARC': new})


def test_identity_build():
    build.build(identity=True)      # asserts the rom.sha1 hash


def test_redirected_copy_identical(tmp_path):
    """A changed-file redirect with the original bytes still gives the original image: the redirect path is sound."""
    work = build.unpack()
    files = {}
    for p in ('SYSTEM.CNF', 'SLPS_020.15', 'DATA2/EX/S27_1.ARC'):
        f = tmp_path / p
        f.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(work / 'tree' / p, f)
        files[p] = f
    bin_, got = build.rebuild(work, files, 'redirect_test')
    try:
        assert got == build.orig_sha1()
    finally:
        bin_.unlink()
        for ext in ('.cue', '.xml'):
            bin_.with_suffix(ext).unlink(missing_ok=True)
