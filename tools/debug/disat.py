"""Disassemble the EXE at RAM addresses: python -X utf8 tools/debug/dis.py 0x8006F560:24 [0x8006F740:12 ..]"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from skill import SKILL  # noqa: E402

sys.path.insert(0, f'{SKILL}/scripts')
from disasm import dis  # noqa: E402

data = (ROOT / 'work/disc/tree/SLPS_020.15').read_bytes()   # RAM = file offset + 0x8000F800
for arg in sys.argv[1:]:
    a, _, n = arg.partition(':')
    print('\n'.join(dis(data, 0x8000F800, 'mips', int(a, 16), int(n or 16))))
    print()
