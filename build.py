"""Build the patched disc: build/tmgok_en.bin/.cue.

    python -X utf8 build.py [--identity]
Steps: check rom.sha1; unpack the disc once (dumpsxiso -> work/disc/tree + layout.xml); write changed files to
build/files/<path>; rebuild with mkpsxiso from a layout whose changed files point at build/files.
--identity builds with no changes and asserts the original SHA-1 (phase 3 test, tests/test_identity.py).
"""
import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
import check_rom

MKPSX = ROOT / 'tools/mkpsxiso/mkpsxiso-2.30-win64'
CUE = ROOT / 'rom/Tokyo Majin Gakuen - Oboro Kitan (Japan).cue'
WORK = ROOT / 'work/disc'
OUT = ROOT / 'build'


def orig_sha1() -> str:
    for line in (ROOT / 'rom.sha1').read_text(encoding='utf-8').splitlines():
        if line.strip() and not line.startswith('#'):
            return line.split()[0].lower()
    raise SystemExit('rom.sha1 has no entry')


def unpack(work=WORK):
    """dumpsxiso the original once; regenerable (work/ is gitignored)."""
    if not (work / 'layout.xml').is_file():
        work.mkdir(parents=True, exist_ok=True)
        subprocess.run([MKPSX / 'dumpsxiso.exe', '-x', work / 'tree', '-s', work / 'layout.xml', CUE],
                       check=True, capture_output=True)
    return work


def layout(work, files):
    """The dumped layout with absolute tree paths and each changed file's source pointed at its built copy.
    files: {'DATA2/EX/S27_1.ARC': Path}"""
    xml = (work / 'layout.xml').read_text(encoding='utf-8')
    tree = (work / 'tree').as_posix()
    xml = xml.replace('source="tree"', f'source="{tree}"')
    xml = re.sub(r'<license file="tree/', f'<license file="{tree}/', xml)
    stack, out, seen = [], [], set()
    for line in xml.splitlines():
        m = re.match(r'\s*<dir name="([^"]+)"', line)
        if m and not line.rstrip().endswith('/>'):
            stack.append(m.group(1))
        elif re.match(r'\s*</dir>', line):
            stack.pop()
        m = re.match(r'(\s*<file name="([^"]+)")(.*)', line)
        if m:
            path = '/'.join(stack + [m.group(2)])
            if path in files:
                rest = re.sub(r'\s*source="[^"]*"', '', m.group(3))
                line = f'{m.group(1)} source="{files[path].as_posix()}"{rest}'
                seen.add(path)
        out.append(line)
    missing = set(files) - seen
    assert not missing, f'changed files not in the layout: {sorted(missing)}'
    return '\n'.join(out) + '\n'


def changes(tree) -> dict:
    """{disc path: new bytes}. Empty until phase 5 inserts text."""
    return {}


def rebuild(work, files, name):
    """mkpsxiso the layout with `files` redirected -> (build/<name>.bin, its sha1)."""
    OUT.mkdir(exist_ok=True)
    xml = OUT / f'{name}.xml'
    xml.write_text(layout(work, files), encoding='utf-8')
    bin_, cue = OUT / f'{name}.bin', OUT / f'{name}.cue'
    subprocess.run([MKPSX / 'mkpsxiso.exe', '-y', '-q', '-o', bin_, '-c', cue, xml], check=True, cwd=work)
    with open(bin_, 'rb') as f:
        return bin_, hashlib.file_digest(f, 'sha1').hexdigest()


def build(identity=False):
    work = unpack()
    files = {}
    for path, data in ({} if identity else changes(work / 'tree')).items():
        f = OUT / 'files' / path
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
        files[path] = f
    bin_, got = rebuild(work, files, 'identity' if identity else 'tmgok_en')
    if identity:
        assert got == orig_sha1(), f'identity build differs: {got}'
        print('identity: identical')
    print(bin_, len(files), 'files changed, sha1', got)
    return bin_


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--identity', action='store_true', help='no changes; assert the original SHA-1')
    a = ap.parse_args()
    check_rom.check()
    build(a.identity)
