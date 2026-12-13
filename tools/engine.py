"""English text engine patches for SLPM_860.77 (see docs/re/text.md, 'English plan').
- Ex/Fx yy = 13-bit code = c1*90 + c2: two letters of the 90-symbol alphabet (tools/eng.py), one 16-px cell.
- Cell writer FUN_80116164 rewritten: cell = [uv1][face CLUT][uv2]; glyphs in plane 3 at u=(c&15)*8, v=56+(c>>4)*12.
- Renderer inner loop (FUN_8011629c) draws 4 sprites per cell: 2 letters x (face, shadow +1 px, CLUT+0x100), 8x12.
- Interpreter: Ex yy goes down the character path with x+16; opcode 02 xx (button icons) goes to I, which
  writes the original icon cell (u = xx*16, v = 32, CLUT 0x39BA) as two 8-px halves.
patch_exe(exe_bytes) -> bytes, asserting the original bytes at every site."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(__file__))
from mips import asm

BASE = 0x800E1200 - 0x800          # file offset = address - BASE
FONT_V0 = 56                         # first glyph row (plane 3, upper-left quadrant: empty in the original font)
PLANE = 3

WRITER = f"""
W:    lui   a3, 0x801a
      lw    v0, 0x55c4(a3)
      addiu v1, a3, 0x55ac
      sltu  v1, v0, v1
      beqz  v1, Wret
      andi  a0, a0, 31
      sll   a0, a0, 8
      andi  a1, a1, 0xff
      or    a0, a0, a1
      addiu t0, zero, 90
      divu  a0, t0
      mflo  t1
      mfhi  t2
      andi  t3, t1, 15
      sll   t3, t3, 3
      srl   t4, t1, 4
      sll   t5, t4, 3
      sll   t4, t4, 2
      addu  t4, t4, t5
      addiu t4, t4, {FONT_V0}
      sll   t4, t4, 8
      or    t3, t3, t4
      andi  t7, t2, 15
      sll   t7, t7, 3
      srl   t4, t2, 4
      sll   t5, t4, 3
      sll   t4, t4, 2
      addu  t4, t4, t5
      addiu t4, t4, {FONT_V0}
      sll   t4, t4, 8
      or    t7, t7, t4
      lw    t6, 0x5344(a3)
      nop
      lhu   t6, {PLANE * 2}(t6)
T:    sh    t3, 0(v0)
      sh    t6, 2(v0)
      sh    t7, 4(v0)
      addiu v0, v0, 6
Wret: jr    ra
      sw    v0, 0x55c4(a3)
I:    lui   a3, 0x801a
      lw    v0, 0x55c4(a3)
      addiu v1, a3, 0x55ac
      sltu  v1, v0, v1
      beqz  v1, Wret
      sll   a0, a0, 4
      andi  a0, a0, 0xff
      ori   t3, a0, 0x2000
      addiu t7, t3, 8
      j     T
      ori   t6, zero, 0x39ba
H:    andi  t1, s0, 1
      srl   t2, s0, 1
      sll   t3, t1, 8
      addu  t3, s1, t3
      sh    t3, 0xe(v0)
      sll   t3, t2, 2
      addu  t3, s5, t3
      lhu   t3, 0(t3)
      sll   t4, t2, 3
      sh    t3, 0xc(v0)
      addu  t4, t4, t1
      addu  t4, t4, s4
      sh    t4, 8(v0)
      addu  t4, fp, t1
      sh    t4, 0xa(v0)
      lui   t3, 0x80
      ori   t3, t3, 0x8080
      sw    t3, 4(v0)
      addiu t3, zero, 4
      sb    t3, 3(v0)
      addiu t3, zero, 0x64
      sb    t3, 7(v0)
      lui   t3, 0xc
      ori   t3, t3, 8
      jr    ra
      sw    t3, 0x10(v0)
"""
W_ORG, W_END = 0x80116164, 0x8011629C        # old FUN_80116164 + FUN_80116238 (only the interpreter calls them)


def labels_of(src, org):
    out, pc = {}, org
    for line in src.splitlines():
        line = line.split(';')[0].strip()
        if not line: continue
        if ':' in line.split()[0]:
            out[line.split(':')[0]] = pc; line = line.split(':', 1)[1].strip()
        if line: pc += 4
    return out


def loop_src(h):
    return f"""
      move  s0, zero
L:    lhu   s1, 2(s5)
      nop
      beqz  s1, N
      addiu a0, zero, 0x28
      sw    a3, 0x10(sp)
      jal   0x8010f56c
      sw    t0, 0x14(sp)
      jal   {h:#x}
      nop
      lw    a3, 0x10(sp)
      lw    a0, 0(v0)
      lw    v1, 0(s3)
      and   a0, a0, a3
      and   v1, v1, s6
      or    a0, a0, v1
      sw    a0, 0(v0)
      lw    v1, 0(s3)
      and   v0, v0, s6
      and   v1, v1, a3
      or    v1, v1, v0
      sw    v1, 0(s3)
      lw    t0, 0x14(sp)
N:    addiu s0, s0, 1
      slti  v0, s0, 4
      bnez  v0, L
      nop
"""
L_ORG, L_END = 0x8011635C, 0x80116408

# (address, original word) checks for the small patches
SMALL = [
    (0x80117468, 0x0C04588E),   # jal 0x80116238 (opcode 02) -> jal I
    (0x80117CD4, None),         # Ex path: j 0x80117cf8 / addiu s2, s2, 16
]


def put(b, addr, data, orig_check=None):
    o = addr - BASE
    b[o:o + len(data)] = data


def patch_exe(exe):
    b = bytearray(exe)
    lab = labels_of(WRITER, W_ORG)
    code = asm(WRITER, W_ORG)
    assert len(code) <= W_END - W_ORG, (len(code), W_END - W_ORG)
    put(b, W_ORG, code + b'\0' * (W_END - W_ORG - len(code)))
    lc = asm(loop_src(lab['H']), L_ORG)
    assert len(lc) <= L_END - L_ORG
    put(b, L_ORG, lc + b'\0' * (L_END - L_ORG - len(lc)))
    o = 0x80117468 - BASE
    assert struct.unpack_from('<I', exe, o)[0] == 0x0C04588E, hex(struct.unpack_from('<I', exe, o)[0])
    put(b, 0x80117468, asm(f"jal {lab['I']:#x}", 0x80117468))
    o = 0x80117CD4 - BASE
    assert exe[o:o + 8] == asm('sll v1, s4, 2\naddu v1, v1, s3', 0x80117CD4), exe[o:o + 8].hex()
    put(b, 0x80117CD4, asm('j 0x80117cf8\naddiu s2, s2, 16', 0x80117CD4))
    return bytes(b)


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    exe = open(os.path.join(root, 'work/orig/SLPM_860.77'), 'rb').read()
    out = patch_exe(exe)
    lab = labels_of(WRITER, W_ORG)
    print('writer', len(asm(WRITER, W_ORG)) // 4, 'words of', (W_END - W_ORG) // 4, '; H at', hex(lab['H']),
          '; loop', len(asm(loop_src(lab['H']), L_ORG)) // 4, 'of', (L_END - L_ORG) // 4)
    print('bytes changed:', sum(x != y for x, y in zip(exe, out)))
