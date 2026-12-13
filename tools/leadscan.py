"""List EXE code spots that test text lead bytes (0xE0/0xF0/0xFE...), i.e. candidate text renderers.
usage: leadscan.py [EXE]"""
import struct, sys
from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_LITTLE_ENDIAN

BASE = 0x800E1200 - 0x800
exe = open(sys.argv[1] if len(sys.argv) > 1 else 'work/orig/SLPM_860.77', 'rb').read()
md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 + CS_MODE_LITTLE_ENDIAN)
md.skipdata = True                     # capstone stops at the first data word otherwise
ins =list(md.disasm(exe[0x800:], 0x800E1200))
LEADS = ('0xe0', '0xf0', '0xfe', '0xff', '0xfc', '0xfa', '-0xe0', '-0xf0', '0xef')
hits = {}
for i, x in enumerate(ins):
    if x.mnemonic in ('slti', 'sltiu', 'addiu', 'andi', 'xori', 'ori') and x.op_str.split(', ')[-1] in LEADS:
        win = ins[max(0, i - 12):i + 12]
        imms = {y.op_str.split(', ')[-1] for y in win if y.mnemonic in ('slti', 'sltiu', 'addiu', 'andi', 'xori', 'ori')}
        if len(imms & set(LEADS)) >= 2 and any(y.mnemonic.startswith('lb') for y in win):
            hits.setdefault(x.address & ~0xFF, []).append((hex(x.address), x.mnemonic, x.op_str))
for k in sorted(hits):
    print(hex(k), hits[k][:4])
