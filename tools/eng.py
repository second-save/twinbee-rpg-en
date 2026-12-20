"""English text <-> game bytes, and the 8x12 font packed into DATA.DAT.
Alphabet: the glyphs of tools/font/latin12.txt in file order (<sp> = index 0), minus <pad> and the straight '"'
(use “ ”): exactly 90 symbols. Two letters per code: code = c1*90 + c2, bytes (0xE0 + ((code>>8) ^ 0x10), code & 0xFF)
(the engine sends Fx yy as code x<<8|yy and Ex yy as (x+16)<<8|yy).
encode(text) pads odd-length runs with a space. Font: plane 3, u = 128 + (c&15)*8, v = 184 + (c>>4)*12 in the
VRAM font page; on disc that is the right strip at DATA.DAT 0x11B6868 (32 words x 256 rows, 64 bytes per row).
Not the left strip: the field minimap is drawn into u < 128, v 48..127 of every plane at runtime."""
import os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_TXT = os.path.join(ROOT, 'tools/font/latin12.txt')
STRIP_RIGHT = 0x11B6868              # u 128..255
U0, V0, PLANE = 128, 184, 3          # 6 glyph rows of 12 px: v 184..255 (kanji cells, unused in English)


def load_font():
    glyphs, cur = [], None
    for line in open(FONT_TXT, encoding='utf-8'):
        line = line.rstrip('\n')
        if not line or (line.startswith('# ') and not re.fullmatch(r'# \d+', line)): continue  # '# 6' is the '#' glyph
        if ':' in line and line.split(':')[0].replace('-', '').isdigit():
            rng, pat = line.split(':', 1)
            a, b = (rng.split('-') + [rng])[:2]
            for r in range(int(a), int(b) + 1): cur[2][r] = pat
            continue
        name, adv = line.rsplit(' ', 1)
        name = {'<sp>': ' ', '<pad>': None}.get(name, name)
        cur = [name, int(adv), {}]; glyphs.append(cur)
    return [g for g in glyphs if g[0] is not None and g[0] != '"']


GLYPHS = load_font()
ALPHA = [g[0] for g in GLYPHS]
assert len(ALPHA) == 90, len(ALPHA)
INDEX = {c: i for i, c in enumerate(ALPHA)}
SINGLE0 = 8100                       # same as tools/engine.py: codes 8100 + c = one letter
SUBST = {'"': '”', '’': "'", '—': '-', '–': '-'}


def encode(text):
    text = ''.join(SUBST.get(c, c) for c in text)
    bad = [c for c in text if c not in INDEX]
    if bad: raise ValueError(f'not in alphabet: {bad!r} in {text!r}')
    out = bytearray()
    for i in range(0, len(text), 2):
        if i + 1 < len(text): code = INDEX[text[i]] * 90 + INDEX[text[i + 1]]
        else: code = SINGLE0 + INDEX[text[i]]                    # odd run: last letter on its own (half cell)
        out += bytes((0xE0 + ((code >> 8) ^ 0x10), code & 0xFF))   # engine: Fx -> x, Ex -> x + 16
    return bytes(out)


def decode_pair(b0, b1):
    code = (((b0 - 0xE0) ^ 0x10) << 8) | b1
    if code >= SINGLE0: return ALPHA[code - SINGLE0]
    return ALPHA[code // 90] + ALPHA[code % 90]


def glyph_x0(name, adv):
    """Ink offset in the 8-px cell: centred, but '.' ',' hug the previous cell ("“ ..." / "word ." gaps)."""
    return 1 if name in ('.', ',') else max(0, (8 - adv) // 2)


def pack_font(dat):
    """Write the 90 glyphs into plane 3 of the right font strip (bytearray DATA.DAT, in place)."""
    for c, (name, adv, rows) in enumerate(GLYPHS):
        u0, v0 = (c & 15) * 8, V0 + (c >> 4) * 12          # u relative to the strip (U0)
        x0 = glyph_x0(name, adv)
        for r in range(12):
            pat = rows.get(r, '')
            for dx in range(8):
                ink = dx - x0 < len(pat) and dx >= x0 and pat[dx - x0] == '#'
                u, v = u0 + dx, v0 + r
                o = STRIP_RIGHT + v * 64 + (u // 4) * 2
                w = dat[o] | (dat[o + 1] << 8)
                # planes 1-2 (kanji/kana) cleared: they showed under colour CLUTs ({2301} red). Plane 0 kept: it holds
                # the menus' Latin, Lv/HP/BP and small digits (clearing it blanked every number in the field menu).
                sh = (u % 4) * 4
                w = (w & ~(0xE << sh)) | ((1 << PLANE << sh) if ink else 0)
                dat[o], dat[o + 1] = w & 0xFF, w >> 8


if __name__ == '__main__':
    for s in ('Lend a hand!', 'Hi.', 'é♥>'):
        e = encode(s)
        assert ''.join(decode_pair(e[i], e[i + 1]) for i in range(0, len(e), 2)) == s, s
        assert all(0xE0 <= e[i] <= 0xFF for i in range(0, len(e), 2))
    print('eng ok:', ''.join(ALPHA))
