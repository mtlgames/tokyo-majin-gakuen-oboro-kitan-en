"""English of ids at a git revision, as a batches.py out.tsv (to revert lines through `batches.py merge`).

    python -X utf8 tools/en_at.py REV ID [ID..] > work/tl/<batch>.out.tsv
"""
import json, subprocess, sys
sys.path.insert(0, 'tools')
from batches import file_of

rev, ids = sys.argv[1], sys.argv[2:]
cache = {}
for i in ids:
    f = file_of(i)
    if f not in cache:
        cache[f] = json.loads(subprocess.run(['git', 'show', f'{rev}:script/en/{f}.json'], capture_output=True,
                                             check=True).stdout.decode('utf-8'))
    sys.stdout.buffer.write(f'{i}\t{cache[f][i]}\n'.replace('\r', '').encode('utf-8') if '\n' not in cache[f][i]
                            else f'{i}\t{cache[f][i]}'.replace('\n', '\\n').encode('utf-8') + b'\n')
