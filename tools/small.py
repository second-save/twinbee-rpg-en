"""Small-font strings (lead E0-E3, 12x8 cells, FUN_80114FA0 / FUN_801150E8; docs/re/text.md §Small font).
  small.py extract  -> script/ja/small.tsv   (file, string offset, kind, capacity, Japanese)
  apply(dat) / apply_exe(exe)  <- script/en/small.tsv (same columns + English in capitals)
English is drawn in a narrow 5x7 font: page E0 90-C5 (space, quotes, '.', apostrophe, ( ), A-Z, - ! ?) is redrawn
as one 6-px letter per cell, and kana cells no English string needs are rewritten at build time as two-letter
cells (12 px) so long names fit the Japanese byte slots. The renderers advance 6 px after a narrow letter,
12 px after any other E code (kana / two-letter cells) and as before after digits and B spaces (apply_exe).
Kind 'n': count byte before the string = its width in 12-px units (the menus centre with it); 'z': none."""
import os, sys, csv, re
sys.path.insert(0, os.path.dirname(__file__))
from mips import asm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {'DATA.DAT': 'work/orig/DATA.DAT', 'SLPM_860.77': 'work/orig/SLPM_860.77'}
EXE_BASE = 0x800E1200 - 0x800

# OCR of the font (DATA 0x11BE868 / 0x11BF868): E0/E1 = plane bits 0-1, E2/E3 = bits 2-3; code lo = 80 + row*16 + col
PAGES = {0xE0: '0123456789 「」『』()ABCDEFGHIJKLMNOPQRSTUVWXYZ-!?♡★あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみ',
         0xE1: 'むめもやゆよらりるれろわをんがぎぐげござじずぜぞだぢづでどばびぶべぼぱぴぷぺぽぁ№:',
         0xE2: 'ぃぅぇぉゃゅょっアイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲンガギグゲゴザ'
               'ジズゼゾダヂヅデドバビブベボパピプペポァ',
         0xE3: 'ィゥェォャュョッー-/、%Ⅲ鉄王ウ差込口◎123456789FUL!!'}
TABLE = {lead << 8 | 0x80 + (i // 10) * 16 + i % 10: c for lead, s in PAGES.items() for i, c in enumerate(s)}
# field-menu tabs (ベルパワー..ならびかえ) are sprites pointing straight at these font cells, not E strings
UV_LABELS = 'ベルパワーアイテムミキサーつよさせっていならびかえ'
JUNK = {0xfeb578, 0x3d44bc, 0x13c4c6b}           # code tables / graphics data that decode by chance

NARROW = {**{c: 0x90 + i for i, c in enumerate(' “”.\'()')}, **{c: 0x97 + i for i, c in enumerate('ABC')},
          **{c: 0xA0 + i for i, c in enumerate('DEFGHIJKLM')}, **{c: 0xB0 + i for i, c in enumerate('NOPQRSTUVW')},
          **{c: 0xC0 + i for i, c in enumerate('XYZ-!?')}}

# 5x7 capitals ('#' = ink, colour 2; colour 1 = shade one pixel to the right)
GLYPHS = {
    'A': '.###. #...# #...# ##### #...# #...# #...#', 'B': '####. #...# #...# ####. #...# #...# ####.',
    'C': '.###. #...# #.... #.... #.... #...# .###.', 'D': '####. #...# #...# #...# #...# #...# ####.',
    'E': '##### #.... #.... ####. #.... #.... #####', 'F': '##### #.... #.... ####. #.... #.... #....',
    'G': '.###. #...# #.... #.### #...# #...# .####', 'H': '#...# #...# #...# ##### #...# #...# #...#',
    'I': '.###. ..#.. ..#.. ..#.. ..#.. ..#.. .###.', 'J': '..### ...#. ...#. ...#. ...#. #..#. .##..',
    'K': '#...# #..#. #.#.. ##... #.#.. #..#. #...#', 'L': '#.... #.... #.... #.... #.... #.... #####',
    'M': '#...# ##.## #.#.# #.#.# #...# #...# #...#', 'N': '#...# ##..# #.#.# #..## #...# #...# #...#',
    'O': '.###. #...# #...# #...# #...# #...# .###.', 'P': '####. #...# #...# ####. #.... #.... #....',
    'Q': '.###. #...# #...# #...# #.#.# #..#. .##.#', 'R': '####. #...# #...# ####. #.#.. #..#. #...#',
    'S': '.###. #...# #.... .###. ....# #...# .###.', 'T': '##### ..#.. ..#.. ..#.. ..#.. ..#.. ..#..',
    'U': '#...# #...# #...# #...# #...# #...# .###.', 'V': '#...# #...# #...# #...# #...# .#.#. ..#..',
    'W': '#...# #...# #...# #.#.# #.#.# #.#.# .#.#.', 'X': '#...# #...# .#.#. ..#.. .#.#. #...# #...#',
    'Y': '#...# #...# .#.#. ..#.. ..#.. ..#.. ..#..', 'Z': '##### ....# ...#. ..#.. .#... #.... #####',
    '0': '.###. #...# #..## #.#.# ##..# #...# .###.', '1': '..#.. .##.. ..#.. ..#.. ..#.. ..#.. .###.',
    '2': '.###. #...# ....# ...#. ..#.. .#... #####', '3': '####. ....# ....# .###. ....# ....# ####.',
    '4': '...#. ..##. .#.#. #..#. ##### ...#. ...#.', '5': '##### #.... ####. ....# ....# #...# .###.',
    '6': '..##. .#... #.... ####. #...# #...# .###.', '7': '##### ....# ...#. ..#.. .#... .#... .#...',
    '8': '.###. #...# #...# .###. #...# #...# .###.', '9': '.###. #...# #...# .#### ....# ...#. .##..',
    ' ': '..... ..... ..... ..... ..... ..... .....', '.': '..... ..... ..... ..... ..... .##.. .##..',
    "'": '..#.. ..#.. .#... ..... ..... ..... .....', '“': '.#.#. #.#.. #.#.. ..... ..... ..... .....',
    '”': '..#.# ..#.# .#.#. ..... ..... ..... .....', '(': '...#. ..#.. .#... .#... .#... ..#.. ...#.',
    ')': '.#... ..#.. ...#. ...#. ...#. ..#.. .#...', '-': '..... ..... ..... .###. ..... ..... .....',
    '!': '..#.. ..#.. ..#.. ..#.. ..#.. ..... ..#..', '?': '.###. #...# ....# ...#. ..#.. ..... ..#..',
    '/': '....# ....# ...#. ..#.. .#... #.... #....', '&': '.##.. #..#. #.#.. .#... #.#.# #..#. .##.#',
    ':': '..... .##.. .##.. ..... .##.. .##.. .....', ',': '..... ..... ..... ..... .##.. ..#.. .#...',
}
FONT_OFF = {0: 0x11BE868, 1: 0x11BF868}          # left / right 128-px half of the page, 64 bytes per row


def a4(x): return (x + 3) & ~3


def scan(d, name):
    """-> [(name, start, kind, capacity, japanese)]: count-prefixed ('n', word-aligned count byte) and 00-preceded
    ('z') runs of E codes ending in 00, with kana in them."""
    out = []
    for s in range(1, len(d) - 2):
        c, txt, j = d[s - 1], '', s
        kind = 'n' if s % 4 == 1 and 1 < c <= 24 else 'z' if d[s - 1] == 0 and 0xE0 <= d[s] <= 0xE3 else None
        if not kind or s in JUNK: continue
        while j < len(d) - 1 and (d[j] << 8 | d[j + 1]) in TABLE: txt += TABLE[d[j] << 8 | d[j + 1]]; j += 2
        if d[j] or len(txt) < 2 or not re.search('[ぁ-ヿ「鉄]', txt): continue
        if kind == 'n' and len(txt) != c: continue
        out.append((name, s, kind, a4(j + 1) - s, txt))
    return out


def extract():
    rows = []
    for name, path in FILES.items(): rows += scan(open(os.path.join(ROOT, path), 'rb').read(), name)
    with open(os.path.join(ROOT, 'script/ja/small.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        for r in rows: w.writerow((r[0], f'{r[1]:#x}', r[2], r[3], r[4]))
    print(len(rows), 'small-font strings -> script/ja/small.tsv')


def load():
    return [r for r in csv.reader(open(os.path.join(ROOT, 'script/en/small.tsv'), encoding='utf-8'), delimiter='\t')
            if len(r) > 5 and r[5]]


def free_cells(rows):
    """Kana cells (E0 C8-FF, E1 80-BF, E2, E3 80-87) whose kana no untranslated row uses, rarest first (an unseen
    string is likelier to use a common kana)."""
    use = {}
    for r in rows:
        for ch in r[4]: use[ch] = use.get(ch, 0) + 1
    kept = {ch for r in rows if not r[5] for ch in r[4]} | set(UV_LABELS)
    cells = [k for k in TABLE if (k >> 8, k & 0xFF >= 0xC8) == (0xE0, True) or k >> 8 == 0xE1 and k & 0xFF < 0xC0
             or k >> 8 == 0xE2 or k >> 8 == 0xE3 and k & 0xFF < 0x88]
    return sorted((k for k in cells if TABLE[k] not in kept), key=lambda k: (use.get(TABLE[k], 0), k))


def plan(rows):
    """-> ({pair: None}, {row index: [units]}): each English string split into narrow letters and two-letter units
    so it fits its slot, reusing pairs already planned (tightest strings first)."""
    pairs, out = {}, {}
    order = sorted(range(len(rows)), key=lambda i: (int(rows[i][3]) - 1) // 2 - len(rows[i][5]))
    for i in order:
        units = _fit(rows[i][5], (int(rows[i][3]) - 1) // 2, pairs)
        assert units, f'{rows[i][0]} {rows[i][1]}: "{rows[i][5]}" does not fit {(int(rows[i][3]) - 1) // 2} cells'
        for u in units:
            if len(u) == 2: pairs.setdefault(u)
        out[i] = units
    return pairs, out


def _fit(en, n, pairs):
    """Split en into <= n units (1 or 2 letters) with the fewest pairs not yet cached, then the most singles."""
    L = len(en)
    INF = (10 ** 9, 0)
    # dp[j][k] = min (new pairs, -singles) for en[:j] in k units
    dp = [[None] * (n + 1) for _ in range(L + 1)]
    dp[0][0] = (0, 0, None)
    for j in range(1, L + 1):
        for k in range(1, n + 1):
            c = []
            if dp[j - 1][k - 1]: c.append((dp[j - 1][k - 1][0], dp[j - 1][k - 1][1] - 1, 1))
            if j >= 2 and dp[j - 2][k - 1]:
                p = en[j - 2:j]
                c.append((dp[j - 2][k - 1][0] + (p not in pairs), dp[j - 2][k - 1][1], 2))
            if c: dp[j][k] = min(c)
    ks = [k for k in range(n + 1) if dp[L][k]]
    if not ks: return None
    k = min(ks, key=lambda k: dp[L][k][:2])
    units, j = [], L
    while j:
        w = dp[j][k][2]; units.append(en[j - w:j]); j -= w; k -= 1
    return units[::-1]


def draw(dat, code, text):
    """Draw 1-2 glyphs into font cell code (12x8, 2 bits in its plane); a 1-letter cell uses the left 6 px."""
    lead, lo = code >> 8, code & 0xFF
    x0, y0, sh = (lo & 15) * 12, ((lo >> 4) - 8) * 8, (lead & 2)
    base = FONT_OFF[lead & 1]
    px = [[0] * 12 for _ in range(8)]
    for n, ch in enumerate(text):
        rows = GLYPHS[ch].split()
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c == '#':
                    px[y][n * 6 + x] = 2
                    if x + 1 >= 5 or row[x + 1] != '#':
                        if not px[y][n * 6 + x + 1]: px[y][n * 6 + x + 1] = 1
    for y in range(8):
        for x in range(12):
            X = x0 + x; o = base + (y0 + y) * 64 + X // 2; s = (X & 1) * 4 + sh
            dat[o] = dat[o] & ~(3 << s) & 0xFF | px[y][x] << s


def encode(units, pairs):
    return b''.join(pairs[u].to_bytes(2, 'big') if len(u) == 2 else bytes((0xE0, 0x80 + int(u) if u.isdigit()
                                                                             else NARROW[u])) for u in units)


def edits():
    """-> ([(file, offset, bytes)], {code: text} cells to draw)."""
    rows = load()
    allrows = [r + [''] * (6 - len(r)) for r in csv.reader(open(os.path.join(ROOT, 'script/en/small.tsv'),
                                                                encoding='utf-8'), delimiter='\t')]
    pairs, units = plan(rows)
    cells = free_cells(allrows)
    assert len(pairs) <= len(cells), f'{len(pairs)} two-letter cells needed, {len(cells)} free'
    for p, c in zip(pairs, cells): pairs[p] = c
    out = []
    for i, r in enumerate(rows):
        name, s, kind, cap, j, en = r[0], int(r[1], 16), r[2], int(r[3]), r[4], r[5]
        new = encode(units[i], pairs)
        new += b'\0' * (cap - len(new))
        if kind == 'n':
            px = sum(6 if len(u) == 1 else 12 for u in units[i])
            new = bytes((max(1, round(px / 12)),)) + new
            s -= 1
        out.append((name, s, j, kind, new))
    draws = {**{v: k for k, v in NARROW.items()}, **{c: p for p, c in pairs.items()}}
    return out, draws


def check(d, name, s, ja, kind):
    o = s + (kind == 'n')
    got = ''.join(TABLE.get(d[o + 2 * i] << 8 | d[o + 2 * i + 1], '\0') for i in range(len(ja)))
    assert got == ja and d[o + 2 * len(ja)] == 0, (name, hex(o), ja)


def apply(dat):
    es, draws = edits()
    n = 0
    for name, s, ja, kind, new in es:
        if name != 'DATA.DAT': continue
        check(dat, name, s, ja, kind); dat[s:s + len(new)] = new; n += 1
    for code, text in draws.items(): draw(dat, 0xE000 | code if code < 0x100 else code, text)
    print(f'small-font strings: {n} DATA', end='; ')


# Renderer advance: 'j CAVE' replaces 'addiu s0, s0, PITCH' (the delay slot then advances t2 to the next pair).
CAVE_ORG, CAVE_END = 0x801940D4, 0x80194174          # tail of engine.py's code cave (its code ends at 0x801940d4; 0 bytes spare)
HOOKS = [(0x801150A0, 10, 0x801150A8), (0x801151E8, 12, 0x801151F0)]   # FUN_80114FA0, FUN_801150E8


def cave_src():
    src = ''
    for n, (at, pitch, back) in enumerate(HOOKS):
        src += f"""
C{n}:  lbu   v0, -2(t2)
      lbu   v1, -1(t2)
      addiu v0, v0, -0xe0
      bnez  v0, K{n}
      addiu s0, s0, {pitch}
      sltiu v0, v1, 0x90
      bnez  v0, R{n}          ; E0 digits: as before
      addiu v1, v1, -0x90
      sltiu v1, v1, 0x36
      beqz  v1, W{n}          ; E0 kana
      nop
      j     {back:#x}
      addiu s0, s0, {6 - pitch}   ; narrow letter
K{n}:  sltiu v0, v0, 4
      beqz  v0, R{n}          ; B space: as before
      nop
W{n}:  j     {back:#x}
      addiu s0, s0, {12 - pitch}  ; kana / two-letter cell
R{n}:  j     {back:#x}
      nop
"""
    return src


def apply_exe(exe):
    from engine import labels_of
    src = cave_src()
    code = asm(src, CAVE_ORG)
    assert len(code) <= CAVE_END - CAVE_ORG, len(code)
    o = CAVE_ORG - EXE_BASE
    assert not any(exe[o:o + len(code)]), 'small cave overlaps engine cave'
    exe[o:o + len(code)] = code
    lab = labels_of(src, CAVE_ORG)
    for n, (at, pitch, back) in enumerate(HOOKS):
        o = at - EXE_BASE
        assert exe[o:o + 4] == asm(f'addiu s0, s0, {pitch}', at), hex(at)
        exe[o:o + 4] = asm(f"j {lab[f'C{n}']:#x}", at)
    es, _ = edits()
    n = 0
    for name, s, ja, kind, new in es:
        if name != 'SLPM_860.77': continue
        check(exe, name, s, ja, kind); exe[s:s + len(new)] = new; n += 1
    print(f'{n} EXE')


assert _fit('ABCD', 2, {}) == ['AB', 'CD'] and _fit('ABC', 3, {}) == ['A', 'B', 'C']
if __name__ == '__main__' and sys.argv[1:] == ['extract']: extract()
