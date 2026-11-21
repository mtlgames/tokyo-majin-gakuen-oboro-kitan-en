"""Debug tool tests: save.py (fast) and, with `tools/check.py --slow`, a game-written save edited by save.py loading in
the emulator (and a bad check byte being refused)."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tools/debug'))
CUE = ROOT / 'rom/Tokyo Majin Gakuen - Oboro Kitan (Japan).cue'


def test_save_selftest():
    import save
    save.selftest()


def test_scenes_tsv_columns():
    rows = (ROOT / 'tools/debug/scenes.tsv').read_text(encoding='utf-8').splitlines()
    assert all(len(r.split('\t')) in (7, 8) for r in rows), 'scenes.tsv: 7 or 8 tab-separated columns per row'


def boot_sysdata(card, out):
    from skill import SKILL
    r = subprocess.run([sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', str(CUE), '--out', str(out),
                        '--sav', str(card), '--route', 'tools/routes/boot.txt', '--frames', '3100',
                        '--shot-every', '3000', '--script', 'tools/debug/sysdata.lua'], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return bytes.fromhex(re.search(r'sysdata (\w+)', (out / 'log.txt').read_text()).group(1))


@pytest.mark.slow
@pytest.mark.skipif(not CUE.exists(), reason='no original disc')
def test_edited_save_loads(tmp_path):
    import save
    r = subprocess.run([sys.executable, '-X', 'utf8', 'tools/debug/warp.py', 'save_sys'], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    written = (ROOT / 'work/qa/warp/save_sys/memcard1.mcd').read_bytes()
    assert save.sys_block(written)   # the game wrote system data
    edited = save.edit(written, ['0x08=0x1234:2', '0x0C-0x11F=0xFF'])
    (tmp_path / 'ok.mcd').write_bytes(edited)
    got = boot_sysdata(tmp_path / 'ok.mcd', tmp_path / 'ok')
    base = save.sys_block(edited) + save.DATA
    assert got[8:] == edited[base + 8:base + save.SIZE]   # loaded as edited (+0 is a running play counter)
    bad = bytearray(edited)
    bad[base + save.SIZE + 1] ^= 1
    (tmp_path / 'bad.mcd').write_bytes(bytes(bad))
    assert boot_sysdata(tmp_path / 'bad.mcd', tmp_path / 'bad')[8:10] != b'\x34\x12'   # refused
