"""MSCD message sets (DATA/TALK.ARC, DATA/EVENT.ARC; docs/re/text.md).

Block: 'MSCD', u32 2, u32 size (from 'MSCD' to the end), u32 0, then 4-aligned records 'u16 op, u16 id, ...':
  op 8: u16 n, n bytes of SJIS text incl. its NUL.   op 7: u16 0, u16 0, u32 value.   op 9: 12 bytes.
  op 5: u32 target (offset from the first record: a jump).   ops 0, 10, 11, 12: 4 bytes.
TALK.ARC entries hold several blocks behind a u32 LE offset list (first = list size, last = entry end);
EVENT.ARC entries are one bare block.

    python -X utf8 tools/mscd.py dump FILE.ARC [entry]
"""
import struct
import sys

SIZE = {0: 4, 5: 8, 7: 12, 9: 12, 10: 4, 11: 4, 12: 4}
BODY = 16


def parse(block, raw=False):
    """[(op, id, payload)]: text without NUL/padding; a jump's payload is the index of its target record.
    raw: (op, id, payload, record bytes) instead; text padding holds stale bytes on this disc (EVENT.ARC 0)."""
    assert block[:4] == b'MSCD', block[:4]
    size = struct.unpack_from('<I', block, 8)[0]
    out, raws, starts, p = [], [], {}, BODY
    while p < size:
        op, rid = struct.unpack_from('<2H', block, p)
        starts[p - BODY] = len(out)
        if op == 8:
            n = struct.unpack_from('<H', block, p + 4)[0]
            body = block[p + 6:p + 6 + n]
            assert body[-1:] == b'\0', (hex(p), body)
            out.append((op, rid, body[:-1]))
            q = p + -(-(6 + n) // 4) * 4
        else:
            assert op in SIZE, (hex(p), op)
            out.append((op, rid, block[p + 4:p + SIZE[op]]))
            q = p + SIZE[op]
        raws.append(block[p:q])
        p = q
    assert p == size, (p, size)
    for i, (op, rid, pay) in enumerate(out):
        if op == 5:
            out[i] = (op, rid, starts[struct.unpack('<I', pay)[0]])
    return [r + (w,) for r, w in zip(out, raws)] if raw else out


def build(records, like=None):
    """like: the original block, whose header words 1 and 3 are kept (this disc: 3 and 0x5E; the sister's 2 and 0)
    and whose text records are reused byte for byte (stale padding included) where record i is unchanged."""
    old = parse(like, raw=True) if like else []
    offs, p = [], 0
    for op, rid, pay in records:
        offs.append(p)
        p += -(-(6 + len(pay) + 1) // 4) * 4 if op == 8 else SIZE[op]
    body = b''
    for i, (op, rid, pay) in enumerate(records):
        if op == 8 and i < len(old) and old[i][:3] == (op, rid, pay):
            r = old[i][3]
        elif op == 8:
            r = struct.pack('<3H', op, rid, len(pay) + 1) + pay + b'\0'
            r = r.ljust(-(-len(r) // 4) * 4, b'\0')
        elif op == 5:
            r = struct.pack('<2HI', op, rid, offs[pay])
        else:
            r = struct.pack('<2H', op, rid) + pay
        body += r
    ver, tail = struct.unpack_from('<I4xI', like, 4) if like else (2, 0)
    return b'MSCD' + struct.pack('<3I', ver, BODY + len(body), tail) + body


def blocks(entry):
    """MSCD blocks of an ARC entry, and whether it had an offset list."""
    if entry[:4] == b'MSCD':
        return [entry], False
    head = struct.unpack_from('<I', entry)[0]
    offs = struct.unpack_from(f'<{head // 4}I', entry)
    return [entry[a:b] for a, b in zip(offs, offs[1:])], True


def join(blks, listed):
    if not listed:
        return blks[0]
    head = 4 * (len(blks) + 1)
    offs = [head]
    for b in blks:
        offs.append(offs[-1] + len(b))
    return struct.pack(f'<{len(offs)}I', *offs) + b''.join(blks)


if __name__ == '__main__':
    import arc
    ents, _ = arc.parse(open(sys.argv[2], 'rb').read())
    for ei, e in enumerate(ents):
        if len(sys.argv) > 3 and ei != int(sys.argv[3]):
            continue
        for bi, b in enumerate(blocks(e)[0]):
            for op, rid, pay in parse(b):
                print(ei, bi, op, rid, pay.decode('cp932') if op == 8 else pay if op == 5 else pay.hex(' '))
