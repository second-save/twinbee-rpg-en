"""MIPS recon over the EXE (or a RAM dump): find immediates, disassemble.
usage: re.py imm VALUE [--ram DUMP]      instructions whose 16-bit immediate == VALUE
       re.py dis ADDR [N] [--ram DUMP]   disassemble N instructions at ADDR
EXE is loaded at 0x800E1200 (header stripped); a RAM dump covers 0x80000000-0x801FFFFF."""
import sys, os
from capstone import Cs, CS_ARCH_MIPS, CS_MODE_MIPS32, CS_MODE_LITTLE_ENDIAN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
if '--ram' in args:
    i = args.index('--ram'); data = open(args[i + 1], 'rb').read(); base = 0x80000000; del args[i:i + 2]
else:
    data = open(os.path.join(ROOT, 'work/orig/SLPM_860.77'), 'rb').read()[0x800:]; base = 0x800E1200
md = Cs(CS_ARCH_MIPS, CS_MODE_MIPS32 | CS_MODE_LITTLE_ENDIAN)

def dis(addr, n):
    off = addr - base
    for ins in md.disasm(data[off:off + n * 4], addr):
        print(f'{ins.address:08x}: {ins.mnemonic} {ins.op_str}')

if args[0] == 'imm':
    val = int(args[1], 0) & 0xFFFF
    for off in range(0, len(data) - 3, 4):
        w = int.from_bytes(data[off:off + 4], 'little')
        op = w >> 26
        if op in (8, 9, 10, 11, 12, 13, 14, 15) and (w & 0xFFFF) == val:
            for ins in md.disasm(data[off:off + 4], base + off): print(f'{ins.address:08x}: {ins.mnemonic} {ins.op_str}')
elif args[0] == 'dis':
    dis(int(args[1], 16), int(args[2]) if len(args) > 2 else 40)
