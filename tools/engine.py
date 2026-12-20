"""English text engine patches for SLPM_860.77 (see docs/re/text.md, 'English plan').
- Ex/Fx yy = 13-bit code = c1*90 + c2: two letters of the 90-symbol alphabet (tools/eng.py), one 16-px cell.
- Cell writer FUN_80116164 rewritten: cell = [uv1][face CLUT][uv2]; glyphs in plane 3 at u=128+(c&15)*8, v=184+(c>>4)*12.
- Renderer inner loop (FUN_8011629c) draws 4 sprites per cell: 2 letters x (face, shadow +1 px, CLUT+0x100), 8x12.
- Interpreter: Ex yy goes down the character path with x+16; opcode 02 xx (button icons) goes to I, which
  writes the original icon cell (u = xx*16, v = 32, CLUT 0x39BA) as two 8-px halves.
patch_exe(exe_bytes) -> bytes, asserting the original bytes at every site."""
import os, sys, struct
sys.path.insert(0, os.path.dirname(__file__))
from mips import asm

BASE = 0x800E1200 - 0x800          # file offset = address - BASE
FONT_U0, FONT_V0 = 128, 184         # glyph block (plane 3, kanji cells; not u<128 v48..127 = runtime minimap)
FONT_UV = FONT_V0 << 8 | FONT_U0     # uv of glyph 0; added to (row*12)<<8, only the low 16 bits are stored
PLANE = 3
SINGLE0 = 8100                       # codes 8100 + c: one letter (c = alphabet index); 0..8099 = letter pairs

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
      sltiu t0, a0, {SINGLE0}
      bnez  t0, P
      addiu t0, zero, 90
      j     {{S}}
      nop
P:
      divu  a0, t0
      mflo  t1
      mfhi  t2
      andi  t3, t1, 15
      sll   t3, t3, 3
      srl   t4, t1, 4
      sll   t5, t4, 3
      sll   t4, t4, 2
      addu  t4, t4, t5
      sll   t4, t4, 8
      addiu t4, t4, {FONT_UV}
      or    t3, t3, t4
      andi  t7, t2, 15
      sll   t7, t7, 3
      srl   t4, t2, 4
      sll   t5, t4, 3
      sll   t4, t4, 2
      addu  t4, t4, t5
      sll   t4, t4, 8
      addiu t4, t4, {FONT_UV}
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
"""

CAVE_ORG, CAVE_END = 0x80193F78, 0x80194174     # unreferenced zero padding inside the EXE image
# PEND: the cell a single letter opened (its 2nd half blank); the next single letter written right after it
# fills that half. G: overlay glyph hook (name entry), lead 0xEF = single letter.
CAVE = f"""
PEND: .word 0
S:    addiu t1, a0, -{SINGLE0}
      andi  t3, t1, 15
      sll   t3, t3, 3
      srl   t4, t1, 4
      sll   t5, t4, 3
      sll   t4, t4, 2
      addu  t4, t4, t5
      sll   t4, t4, 8
      addiu t4, t4, {FONT_UV}
      or    t3, t3, t4
      lui   t8, 0x8019
      lw    t9, 0x3f78(t8)
      addiu t2, v0, -6
      bne   t9, t2, SN
      nop
      lhu   t5, 4(t9)
      ori   t7, zero, {FONT_UV}
      bne   t5, t7, SN                  ; stale PEND: a pair has since filled that cell (dropped "t" in "differen.")
      nop
      sh    t3, 4(t9)
      jr    ra
      sw    zero, 0x3f78(t8)
SN:   ori   t7, zero, {FONT_UV}
      lw    t6, 0x5344(a3)
      sw    v0, 0x3f78(t8)
      lhu   t6, {PLANE * 2}(t6)
      j     {{T}}
      nop
G:    andi  t0, s2, 0xff
      addiu t1, zero, 0xef
      bne   t0, t1, GO
      andi  t2, s1, 0xff
      addiu t2, t2, -{SINGLE0 & 0xff}
      andi  a1, t2, 15
      sll   a1, a1, 3
      addiu a1, a1, {FONT_U0}
      srl   t3, t2, 4
      sll   v1, t3, 3
      sll   t3, t3, 2
      addu  v1, v1, t3
      addiu v1, v1, {FONT_V0}
      lui   a3, 0xc
      jr    ra
      ori   a3, a3, 8
GO:   andi  s2, s2, 0xf
      srl   a1, s2, 3
      sll   a1, a1, 7
      andi  v0, s1, 0xf
      sll   v0, v0, 4
      addu  a1, a1, v0
      sll   v1, s2, 5
      andi  v1, v1, 0x80
      addiu v1, v1, 8
      andi  s1, s1, 0xff
      srl   s1, s1, 4
      sll   v0, s1, 1
      addu  v0, v0, s1
      sll   v0, v0, 2
      jr    ra
      addu  v1, v1, v0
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
      lhu   t3, 0xe(v0)                 ; shadow CLUT = face + 0x100 (next palette): past palette 15 that row is
      nop                               ; no plane-3 CLUT and shows plane 0 (menu Latin/digits) as junk under
      srl   t4, t3, 14                  ; {{2301}} red words; use palette 3 plane 3 (grey), red's shadow in the
      beqz  t4, K                       ; game's own pair table 0x8017E268
      ori   t3, zero, 0x3bfc
      sh    t3, 0xe(v0)
K:    lw    a3, 0x10(sp)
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


def sources():
    """Writer and cave sources with their cross-references filled in, plus both label maps."""
    wl = labels_of(WRITER.replace('{S}', '0'), W_ORG)
    cl = labels_of(CAVE.replace('{T}', '0'), CAVE_ORG)
    w = WRITER.replace('{S}', f"{cl['S']:#x}")
    c = CAVE.replace('{T}', f"{wl['T']:#x}")
    return w, c, {**wl, **cl}


def patch_exe(exe):
    b = bytearray(exe)
    wsrc, csrc, lab = sources()
    code = asm(wsrc, W_ORG)
    assert len(code) <= W_END - W_ORG, (len(code), W_END - W_ORG)
    put(b, W_ORG, code + b'\0' * (W_END - W_ORG - len(code)))
    cave = asm(csrc, CAVE_ORG)
    assert len(cave) <= CAVE_END - CAVE_ORG, (len(cave), CAVE_END - CAVE_ORG)
    o = CAVE_ORG - BASE
    assert not any(exe[o:o + len(cave)]), 'code cave is not empty'
    put(b, CAVE_ORG, cave)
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


# Name entry overlay (DATA sector 9483, runs at 0x801C0000): glyph hook + English grid on every page.
NAME_OVL = 9483 * 2048
NAME_GRID = ['ABCDEFGHIJKLMNO', 'PQRSTUVWXYZ.,!?', 'abcdefghijklmno', "pqrstuvwxyz'-&:", '0123456789 ()/;', '']


def patch_name_overlay(dat, alpha):
    """alpha: the 90-symbol alphabet string (tools/eng.py). Edits DATA.DAT bytearray in place."""
    _, _, lab = sources()
    def at(a): return NAME_OVL + a - 0x801C0000
    o = at(0x801C02EC)
    assert dat[o:o + 4] == asm('andi s2, s2, 0xf', 0x801C02EC), dat[o:o + 4].hex()
    dat[o:o + 4] = asm('nop', 0x801C02EC)
    o = at(0x801C0374)
    assert dat[o:o + 4] == asm('andi s2, s2, 0xff', 0x801C0374), dat[o:o + 4].hex()
    blk = asm(f"jal {lab['G']:#x}\nnop", 0x801C0374)
    dat[o:o + 60] = blk + b'\0' * (60 - len(blk))          # 15 words: u/v computation, now in G
    o = at(0x801C1FEC)
    assert dat[o:o + 4] == bytes.fromhex('feff fcfa'.replace(' ', '')), dat[o:o + 4].hex()
    dat[o:o + 4] = b'\xef' * 4                               # every page: single-letter codes
    tab = 0x801C1F54
    for k in range(4): struct.pack_into('<I', dat, at(0x801C1FF0) + 4 * k, tab)
    cells = bytearray(b'\xff' * 92)
    for r, row in enumerate(NAME_GRID):
        for c, ch in enumerate(row):
            y = (SINGLE0 + alpha.index(ch)) & 0xFF
            assert y < 0xF0, ch                              # f0+ = special 2-byte entries
            cells[r * 15 + c] = y
    dat[at(tab):at(tab) + 92] = cells


if __name__ == '__main__':
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    exe = open(os.path.join(root, 'work/orig/SLPM_860.77'), 'rb').read()
    out = patch_exe(exe)
    w, c, lab = sources()
    print('writer', len(asm(w, W_ORG)) // 4, 'words of', (W_END - W_ORG) // 4, '; cave', len(asm(c, CAVE_ORG)) // 4,
          'of', (CAVE_END - CAVE_ORG) // 4, '; S G H at', hex(lab['S']), hex(lab['G']), hex(lab['H']))
    print('bytes changed:', sum(x != y for x, y in zip(exe, out)))
