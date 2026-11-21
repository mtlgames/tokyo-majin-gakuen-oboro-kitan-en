"""Decode a disc STR video (dumpsxiso's 2336-byte MODE2 sectors) to PNG frames with ffmpeg.

    python tools/strframes.py work/disc/tree/TOMA1.STR work/str/TOMA1 [--fps 1]
ffmpeg's psxstr demuxer wants raw 2352-byte sectors, so each sector gets a sync + MSF header first (temp file).
"""
import argparse
import subprocess
import tempfile
from pathlib import Path

SYNC = b'\x00' + b'\xff' * 10 + b'\x00'


def bcd(v):
    return (v // 10) << 4 | v % 10


def to_raw(data):
    assert len(data) % 2336 == 0, f'not 2336-byte sectors: {len(data)}'
    out = bytearray()
    for i in range(len(data) // 2336):
        lba = 150 + i
        out += SYNC + bytes([bcd(lba // 4500), bcd(lba // 75 % 60), bcd(lba % 75), 2]) + data[i * 2336:(i + 1) * 2336]
    return bytes(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('out')
    ap.add_argument('--fps', default='1')
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = Path(tmp) / 'v.raw'
        raw.write_bytes(to_raw(Path(a.src).read_bytes()))
        subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-f', 'psxstr', '-i', str(raw),
                        '-vf', f'fps={a.fps}', str(out / 'f%04d.png')], check=True)
    print(len(list(out.glob('f*.png'))), 'frames ->', out)


if __name__ == '__main__':
    main()
