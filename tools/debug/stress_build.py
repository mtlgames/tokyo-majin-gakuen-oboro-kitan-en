"""Width-gate stress build: build.py with the per-variant cell budgets raised, so a --qa line can overflow its box.

    python -X utf8 tools/debug/stress_build.py [--cells N] -- --marker --qa 'TRIAL-00=...' ...
Raises system.FIT (not SHOUT), item.ROW_CELLS to N cells (default 30); everything after -- goes to build.py. Debug only: a
release never comes from this (budgets in docs/re/windows.md).
"""
import runpy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import item  # noqa: E402
import system  # noqa: E402

cells = 30
if sys.argv[1:2] == ['--cells']:
    cells = int(sys.argv[2])
    del sys.argv[1:3]
if sys.argv[1:2] == ['--']:
    del sys.argv[1]
system.FIT.update({k: (cells, *v[1:]) for k, v in system.FIT.items() if k != 'SHOUT'})  # SHOUT: fixed 42-B record
item.ROW_CELLS = cells
sys.argv[0] = str(ROOT / 'build.py')
runpy.run_path(sys.argv[0], run_name='__main__')
