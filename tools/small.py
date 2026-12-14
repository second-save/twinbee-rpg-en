"""Small-font strings (lead E0-E3, 12x8 cells, FUN_80114FA0 / FUN_801150E8; docs/re/text.md).
The small font already holds digits, A-Z and a few marks in page E0, so English is written in capitals with
those codes: no glyphs drawn. Each entry: (DATA offset, original bytes hex, English); English must fit the
original length (a 00 terminator follows)."""
import os, sys

SMALL_MAP = {**{str(i): 0x80 + i for i in range(10)}, ' ': 0x90, '(': 0x95, ')': 0x96,
             **{c: 0x97 + i for i, c in enumerate('ABC')}, **{c: 0xA0 + i for i, c in enumerate('DEFGHIJKLM')},
             **{c: 0xB0 + i for i, c in enumerate('NOPQRSTUVW')}, **{c: 0xC0 + i for i, c in enumerate('XYZ-!?')}}

# memory card screens (overlay DATA sector 12210): メモリーカード差込口1 / 2
STRINGS = [(0x17DE240, 'e2c1e2c2e2c7e388e293e388e2e8e397e398e399e081', 'CARD SLOT 1'),
           (0x17DE258, 'e2c1e2c2e2c7e388e293e388e2e8e397e398e399e082', 'CARD SLOT 2')]


def encode(text):
    return b''.join(bytes((0xE0, SMALL_MAP[c])) for c in text.upper())


def apply(dat):
    for o, ja, en in STRINGS:
        old = bytes.fromhex(ja)
        assert dat[o:o + len(old) + 1] == old + b'\0', hex(o)
        new = encode(en)
        assert len(new) <= len(old), en
        dat[o:o + len(old)] = new + b'\0' * (len(old) - len(new))
    print(f'small-font strings: {len(STRINGS)}')


assert encode('A1') == bytes.fromhex('e097e081')
