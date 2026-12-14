"""Glyph cache: two-letter cells pre-drawn into font cells freed from Japanese, for every renderer that draws
original font cells (menu sprites FUN_801153BC, VRAM blit FUN_80114B9C, ...). A cell code Fx yy draws
plane x&3 at u = (yy&15)*16 + (x&8)*16, v = 8 + (yy>>4)*12 + (x&4)*32 (docs/re/text.md §Font).
On disc: u < 128 -> strip DATA 0x11BA868, u >= 128 -> strip 0x11B6868 (64 bytes per row, 256 rows).
Left-strip rows 0..47 and 128..143 are rewritten at runtime (VRAM diff; 48..127 is the field minimap but holds
no Japanese cells), and plane 3 of the right strip from v=184 holds the dialogue letters (tools/eng.py): those
cells are never used."""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
import script, eng

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRIP = {0: 0x11BA868, 8: 0x11B6868}
JP = re.compile(r'^[ぁ-ゖァ-ヺ一-鿿々ー]$')


def cell_uv(code):
    x, yy = code >> 8, code & 0xFF
    return x & 3, ((yy & 15) * 16 + (x & 8) * 16) & 0xFF, 8 + (yy >> 4) * 12 + (x & 4) * 32   # u is a byte


def free_cells():
    """Codes whose physical cell only ever holds Japanese text glyphs (x and x^8 codes alias cells)."""
    tbl = script.load_tbl(os.path.join(ROOT, 'tools/twinbee.tbl'))
    by_cell = {}
    for x in range(0xF0, 0x100):
        for yy in range(0xA0): by_cell.setdefault(cell_uv(x << 8 | yy), []).append(x << 8 | yy)
    out = []
    for (plane, u, v), codes in sorted(by_cell.items(), key=lambda kv: kv[1][0]):
        if not all(c in tbl and JP.match(tbl[c]) for c in codes): continue
        if u < 128 and (v < 48 or 128 <= v < 144): continue                 # runtime-written rows
        if u >= eng.U0 and v >= eng.V0 and plane == eng.PLANE: continue      # dialogue letters
        out.append(codes[0])
    return out


class Cache:
    def __init__(self):
        self.free = free_cells()
        self.cells = {}                     # 'ab' -> code

    def code(self, pair):
        if pair not in self.cells:
            assert len(self.cells) < len(self.free), 'glyph cache full'
            self.cells[pair] = self.free[len(self.cells)]
        return self.cells[pair]

    def encode(self, text):
        text = ''.join(eng.SUBST.get(c, c) for c in text)
        for c in text: assert c in eng.INDEX, f'no glyph for {c!r} in {text!r}'
        if len(text) % 2: text += ' '
        out = bytearray()
        for i in range(0, len(text), 2):
            c = self.code(text[i:i + 2]); out += bytes((c >> 8, c & 0xFF))
        return bytes(out)

    def pack(self, dat):
        """Draw every allocated pair into its cell (DATA.DAT bytearray, in place)."""
        for pair, code in self.cells.items():
            plane, u0, v0 = cell_uv(code)
            base, u0 = STRIP[u0 & 128 and 8], u0 & 127
            for half, ch in enumerate(pair):
                _, adv, rows = eng.GLYPHS[eng.INDEX[ch]]
                x0 = max(0, (8 - adv) // 2)
                for r in range(12):
                    pat = rows.get(r, '')
                    for dx in range(8):
                        ink = x0 <= dx < x0 + len(pat) and pat[dx - x0] == '#'
                        u, v = u0 + half * 8 + dx, v0 + r
                        o = base + v * 64 + (u // 4) * 2
                        w = dat[o] | dat[o + 1] << 8
                        bit = 1 << ((u % 4) * 4 + plane)
                        w = (w | bit) if ink else (w & ~bit)
                        dat[o], dat[o + 1] = w & 0xFF, w >> 8


if __name__ == '__main__':
    c = Cache()
    print(len(c.free), 'free cells')
    b = c.encode('Vibration')
    assert len(b) == 10 and len(c.cells) == 5
    d = bytearray(open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()[:0x11C0000])
    c.pack(d)
    print('cache ok:', {k: hex(v) for k, v in c.cells.items()})
