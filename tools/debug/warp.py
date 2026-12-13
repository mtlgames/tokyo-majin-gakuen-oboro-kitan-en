"""Warp to a scene from a cold boot (no memory card, no save, no playthrough). Scenes: tools/debug/scenes.tsv.

    python -X utf8 tools/debug/warp.py s29_1 [--cue BUILD.cue] [--frames N] [--every 600] [--state-out]
    python -X utf8 tools/debug/warp.py all [-j 4] [--cue BUILD.cue]   # every scene: shots, sheet, work/states/<scene>
    python -X utf8 tools/debug/warp.py --list
-> work/qa/warp/<scene>/sheet.png (+ work/states/<scene>.sstate with --state-out or `all`, at the last frame).
Exit 1 if any run failed or its log lacks the scene's `expect` line (the RAM proof logged by warp.lua).
How it works: tools/routes/hub.txt boots to the hub; `warp` keys open 講堂 and confirm 観る, and warp.lua has patched
the hub dispatcher to run ACT instead (docs/re/debug.md). Dialogue advances with R1, mashed once the route ends.
"""
import argparse
import csv
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(ROOT / 'tools/debug'))
from skill import SKILL

CUE = 'rom/Tokyo Majin Gakuen - Oboro Kitan (Japan).cue'
WARP_KEYS = 'down down circle w900 circle'


def scenes():
    with open(ROOT / 'tools/debug/scenes.tsv', encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f, delimiter='\t'))
    for r in rows:      # a lost tab shifts every column after it (part_end once had frames "30000r1+circle")
        card = r.get('card') or '-'
        assert r['frames'].isdigit() and (card == '-' or '=' in card), f"scenes.tsv row {r['scene']}: columns shifted"
    return {r['scene']: r for r in rows}


def blank_card():
    import save
    p = ROOT / 'work/saves/blank.mcd'
    if not p.exists() or p.read_bytes() != save.blank():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(save.blank())
    return str(p)


SYS_BASE = ROOT / 'work/saves/sys_fresh.mcd'


def sys_base(cue=None):
    """The game-written system-data card that `card` edits start from; made once by the save_sys scene."""
    if not SYS_BASE.exists():
        name, ok, tail = run(scenes()['save_sys'], cue)
        assert ok, f'save_sys failed: {tail}'
        SYS_BASE.write_bytes((ROOT / 'work/qa/warp/save_sys/memcard1.mcd').read_bytes())


def sys_card(edits, out):
    import save
    card = out / 'card_in.mcd'
    card.write_bytes(save.edit(SYS_BASE.read_bytes(), edits.split()))
    return str(card)


def keys_of(keys):
    return ' '.join(WARP_KEYS if k == 'warp' else '' if k == '-' else k for k in keys.split()).split()


def route(keys):
    """boot.txt plus keys when they start with `boot` (a key name presses it, then 20 frames; wN waits N frames);
    else hub.txt alone: warp.lua presses the keys (var HUB_KEYS) once the hub is up in RAM."""
    keys = keys_of(keys)
    base = 'boot' if keys[:1] == ['boot'] else 'hub'
    lines = (ROOT / f'tools/routes/{base}.txt').read_text(encoding='utf-8').splitlines()
    for k in keys[1:] if base == 'boot' else ():
        lines += [f'{k[1:]} -'] if re.fullmatch(r'w\d+', k) else [f'6 {k}', '20 -']
    return '\n'.join(lines) + '\n'


def run(sc, cue=None, frames=None, every=600, state_out=False, sav=None, keys=None, root='work/qa/warp',
        probes=(), mash=None, debugger=False):
    if mash:
        sc = {**sc, 'mash': mash}
    out = ROOT / root / sc['scene']
    out.mkdir(parents=True, exist_ok=True)
    all_keys = sc['keys'] + (' ' + keys if keys else '')
    (out / 'route.txt').write_text(route(all_keys), encoding='utf-8')
    cmd = [sys.executable, '-X', 'utf8', f'{SKILL}/scripts/emu.py', cue or CUE, '--out', str(out),
           '--route', str(out / 'route.txt'), '--script', 'tools/debug/warp.lua',
           '--frames', str(frames or sc['frames']), '--shot-every', str(every), '--sheet', '--timeout', str(max(1800, int(frames or sc['frames']) // 20))]   # ~10k frames / 4 min at -j 3
    for p in probes:
        cmd += ['--script', p]
    if debugger:            # exec/read/write hooks (arcreads.lua, hit.lua, setreg.lua) need the interpreter
        cmd += ['--debugger']
    lua_keys = keys_of(all_keys)[:1] not in ([], ['boot'])
    if lua_keys:
        cmd += ['--var', f'HUB_KEYS="{" ".join(keys_of(all_keys))}"']  # not KEYS: emu.py's prelude has a local KEYS
    for v in sc['vars'].split() if sc['vars'] != '-' else []:
        cmd += ['--var', v]
    if sc['mash'] != '-':
        cmd += ['--var', f'WMASH="{sc["mash"]}"'] if lua_keys else ['--mash', '60', '--mash-key', sc['mash']]
    # Always a card: without --sav PCSX uses tools/pcsx/memcard1.mcd, which earlier runs may have saved to (system
    # data then skips the boot 警告 the route answers). The card the game writes is <out>/memcard1.mcd.
    card = sc.get('card') or '-'
    cmd += ['--sav', sav or (sys_card(card, out) if card != '-' else blank_card())]
    if state_out:
        (ROOT / 'work/states').mkdir(parents=True, exist_ok=True)
        cmd += ['--state-out', str(ROOT / 'work/states' / f"{sc['scene']}.sstate")]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    log = (out / 'log.txt').read_text(encoding='utf-8', errors='replace') if (out / 'log.txt').exists() else ''
    ok = r.returncode == 0 and (sc['expect'] == '-' or re.search(rf"\b{sc['expect']}\b", log) is not None)
    if 'ACT=' in sc['vars']:
        ok = ok and 'dispatcher patched' in log
    return sc['scene'], ok, (r.stdout + r.stderr).strip().splitlines()[-1:]


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('scene', nargs='?')
    ap.add_argument('--list', action='store_true')
    ap.add_argument('--frames', type=int)
    ap.add_argument('--every', type=int, default=600)
    ap.add_argument('--cue', help='a built disc instead of the original')
    ap.add_argument('--state-out', action='store_true')
    ap.add_argument('--sav', help='memory card (.mcd) for slot 1; a fresh copy per run')
    ap.add_argument('--keys', help='extra keys after the scene\'s own (same syntax as scenes.tsv)')
    ap.add_argument('-j', type=int, default=4)
    ap.add_argument('--out', default='work/qa/warp', help='run dirs go to OUT/<scene> (a tour: work/qa/tour)')
    ap.add_argument('--no-states', action='store_true', help='`all` without regenerating work/states')
    ap.add_argument('--probe', action='append', default=[], help='extra Lua probe (e.g. tools/debug/scriptpos.lua)')
    ap.add_argument('--mash', help="replace the scenes' mash keys (e.g. r1+circle)")
    ap.add_argument('--debugger', action='store_true', help='interpreter, for exec hooks in --probe scripts')
    a = ap.parse_args()
    S = scenes()
    if a.list or not a.scene:
        print(' '.join(S)); sys.exit()
    todo = list(S) if a.scene == 'all' else a.scene.split(',')
    assert all(s in S for s in todo), f'unknown scene in {a.scene}'
    blank_card()   # once, before the threads share it
    if any((S[s].get('card') or '-') != '-' for s in todo):
        sys_base(a.cue)
    with ThreadPoolExecutor(a.j) as ex:
        res = list(ex.map(lambda s: run(S[s], a.cue, a.frames, a.every,
                                        a.state_out or (a.scene == 'all' and not a.no_states), a.sav, a.keys, a.out,
                                        a.probe, a.mash, a.debugger),
                          todo))
    for s, ok, tail in res:
        print(s, 'ok' if ok else 'FAIL', *tail)
    sys.exit(1 if any(not ok for _, ok, _ in res) else 0)
