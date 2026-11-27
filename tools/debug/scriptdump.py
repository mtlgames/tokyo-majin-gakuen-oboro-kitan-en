"""Dump one scenario script's text entry as numbered lines (line numbers = Message.first/last, scriptpos offsets map
to these): python -X utf8 tools/debug/scriptdump.py S34_2 [OUT.txt]  (default work/qa/<sid>.txt)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import scenario  # noqa: E402

sid = sys.argv[1]
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / f'work/qa/{sid}.txt'
for s, path, ents, ti in scenario.scripts():
    if s == sid:
        t = scenario.text_of(ents[ti]).decode('cp932', 'replace').split('\r\n')
        out.write_text('\n'.join(f'{i}\t{l}' for i, l in enumerate(t)), 'utf-8')
        print(len(t), 'lines ->', out)
