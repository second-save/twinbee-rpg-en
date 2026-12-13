"""Text VM bytecode tokenizer (operand lengths from the EXE handlers, see docs/re/text.md).
tokens(b, o) -> (list of (kind, bytes), end offset after the terminating 00)
  kind 'ch'  : a character (Fx yy / Ex yy), 'cmd': a command with its operands, 'end': the final 00
to_text(toks, tbl) -> readable string: characters via the table, commands as {hex}, newline A0 as '\\n'
from_text(s, enc) -> bytes (enc maps a run of plain characters to bytes)."""
import re

LEN = {0x01: 1, 0x02: 2, 0x03: 1, 0x0F: 1, 0x10: 1, 0x11: 2, 0x12: 1, 0x13: 1, 0x14: 2, 0x18: 1, 0x19: 1,
       0x1A: 2, 0x1B: 4, 0x20: 2, 0x21: 2, 0x22: 3, 0x23: 2, 0x30: 2, 0x31: 2,
       0x40: 2, 0x41: 2, 0x42: 2, 0x43: 2, 0x50: 2,
       0x60: 2, 0x61: 2, 0x62: 2, 0x63: 2, 0x64: 2, 0x66: 2, 0x67: 2, 0x68: 2, 0x69: 2, 0x6A: 2, 0x6E: 1, 0x6F: 1,
       0x70: 3, 0x71: 3, 0x72: 1, 0x73: 1, 0x80: 3, 0x81: 7, 0x82: 7, 0x83: 6, 0x84: 5,
       0xA0: 1, 0xD0: 3, 0xD8: 1, 0xD9: 1}
for _b in range(0x51, 0x60): LEN[_b] = 1
for _b in range(0xB0, 0xD0): LEN[_b] = 1


class BadOp(Exception): pass


def tokens(b, o, limit=0x4000):
    out, start = [], o
    while o < len(b) and o - start < limit:
        x = b[o]
        if x == 0: out.append(('end', b[o:o + 1])); return out, o + 1
        if x >= 0xE0: out.append(('ch', b[o:o + 2])); o += 2; continue
        n = LEN.get(x)
        if n is None: raise BadOp(f'opcode {x:02x} at {o:#x}')
        out.append(('cmd', b[o:o + n])); o += n
    raise BadOp(f'no end within {limit:#x} from {start:#x}')


def to_text(toks, tbl):
    s = []
    for k, v in toks:
        if k == 'ch': s.append(tbl.get((v[0] << 8) | v[1], '{%s}' % v.hex()))
        elif k == 'cmd':
            if v == b'\xa0': s.append('\n')
            elif v == b'\xd8': s.append('「')
            elif v == b'\xd9': s.append('」')
            else: s.append('{%s}' % v.hex())
    return ''.join(s)


def from_text(s, enc):
    """Inverse of to_text for edited text: {hex} commands kept verbatim, '\\n' = A0, plain runs via enc(run)."""
    out = bytearray()
    for part in re.split(r'(\{[0-9a-f]+\}|\n)', s):
        if not part: continue
        if part == '\n': out += b'\xa0'
        elif part.startswith('{'): out += bytes.fromhex(part[1:-1])
        else: out += enc(part)
    return bytes(out) + b'\x00'


def load_tbl(path):
    t = {}
    for line in open(path, encoding='utf-8'):
        if '=' in line and not line.startswith('#'):
            k, v = line.rstrip('\n').split('=', 1); t[int(k, 16)] = v
    return t
