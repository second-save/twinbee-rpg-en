"""Title-menu buttons (8bpp LZ blobs, 128x128, uploaded to VRAM (512,0)/(576,0); CLUT at VRAM (512,224)).
apply(dat): in each button, the Japanese label is cleared to the button's own row colours and the English
label is drawn with tools/font/latin12.txt in bold (fill = the original text's darkest colour, 1-px outline =
its lightest), then the blob is re-packed in place (asserts it fits its room).
  title.py sheet OUT.png   -> before/after of every blob (needs work/run/ti/clut.npy, from a title VRAM dump)"""
import os, sys, collections
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import lz, blobs, eng

# blob offset -> labels of its buttons, top to bottom
BLOBS = {0x11E0F44: ['Continue', 'New Game', 'Continue', 'New Game'],
         0x129E810: ['Continue', 'New Game', 'Continue', 'New Game'],
         0x11E1EA4: ['Sound', 'Sound', 'Message Speed', 'Message Speed'],
         0x11E5838: ['Extras', 'Extras', 'Vibration', 'Vibration'],
         0x12A264C: ['Extras', 'Extras']}
X0, X1 = 14, 106                       # interior columns that may hold the label (pill ends excluded)
# 15-bit CLUT colours are not on disc in a form we read here: luminance comes from the index's colour,
# so the CLUT dumped from VRAM is cached in the repo (tools/title_clut.bin, 256 x u16).
CLUT = os.path.join(os.path.dirname(__file__), 'title_clut.bin')


def lum(cl, i):
    c = int(cl[i]); return (c & 31) * 3 + ((c >> 5) & 31) * 6 + ((c >> 10) & 31)


def buttons(a):
    """[(y0, y1)] row spans of the pills (column 60 nonzero), at least 16 rows tall."""
    out, y = [], 0
    while y < 128:
        if a[y, 60] and a[y, 4:8].any() is not None:
            s = y
            while y < 128 and a[y, 60]: y += 1
            if y - s >= 16 and a[s:y, 2].any(): out.append((s, y))
        y += 1
    return out


def text_mask(label, span=(1, 10), bold=True):
    """bold label (np bool, 12 rows)."""
    g = {name: (adv, rows) for name, adv, rows in eng.GLYPHS}
    cols = []
    for ch in label:
        adv, rows = g[ch]
        bm = np.zeros((12, adv), bool)
        for r, pat in rows.items(): bm[r, :len(pat[:adv])] = [c == '#' for c in pat[:adv]]
        cols.append(bm)
    m = np.hstack(cols)
    m = m[span[0]:span[1]]                                        # default: caps rows 1-9, no descenders
    m = np.pad(m, ((0, 0), (0, 1)))
    if bold: m[:, 1:] |= m[:, :-1]                              # bold: smear one column right
    return m


def redraw(a, cl, labels):
    a = a.copy()
    spans = buttons(a)
    assert len(spans) == len(labels), (spans, labels)
    for (y0, y1), label in zip(spans, labels):
        inner = a[y0 + 3:y1 - 3, X0:X1]
        bg = [collections.Counter(r).most_common(1)[0][0] for r in inner]
        diff = np.array([r != b for r, b in zip(inner, bg)])
        ys, xs = np.nonzero(diff)
        t0, t1 = ys.min(), ys.max() + 1
        ink = collections.Counter(inner[diff].tolist()).most_common(6)
        fill = min((i for i, _ in ink), key=lambda i: lum(cl, i))
        edge = max((i for i, _ in ink), key=lambda i: lum(cl, i))
        bx0, bx1 = X0 + xs.min() - 1, X0 + xs.max() + 2
        for r in range(y0 + 3, y1 - 3):                     # clear: tile the 2 clean pixels left of the text
            tile = a[r, bx0 - 2:bx0].copy()                  # (period 2 keeps the dither of the grey pills)
            for x in range(bx0, bx1): a[r, x] = tile[(x - bx0) % 2]
        m = text_mask(label, (1, 12) if set(label) & set('gjpqy') else (1, 10))
        h, w = m.shape
        ty = y0 + 3 + (t0 + t1) // 2 - 9 // 2               # centre on the old text
        tx = (X0 + X1) // 2 - w // 2
        assert tx >= X0 and tx + w + 1 <= X1, label
        a[ty + 1:ty + h + 1, tx + 1:tx + w + 1][m] = edge     # drop shadow, as the original
        a[ty:ty + h, tx:tx + w][m] = fill
    return a


def unpack(d, o, room):
    us, cs = int.from_bytes(d[o + 8:o + 12], 'little'), int.from_bytes(d[o + 12:o + 16], 'little')
    a = np.frombuffer(lz.decompress(bytes(d[o:o + 16 + cs + 4]))[0], np.uint8).reshape(128, 128)
    if o == 0x11E1EA4:  # メッセージスピード fills its whole pill: start from the same-shaped サウンド pills instead
        a = a.copy(); a[48:96] = a[0:48]
    return a


def apply(dat):
    cl = np.frombuffer(open(CLUT, 'rb').read(), '<u2')
    room = {o: r for o, us, cs, r in blobs.find(dat)}
    for o, labels in BLOBS.items():
        a = redraw(unpack(dat, o, room[o]), cl, labels)
        p = lz.compress(a.tobytes())
        assert len(p) <= room[o], (hex(o), len(p), room[o])
        dat[o:o + room[o]] = p + b'\0' * (room[o] - len(p))
    print(f'title buttons: {len(BLOBS)} blobs redrawn')
    for pair in LOGO:
        a = np.hstack([unpack(dat, o, room[o]) for o in pair])
        a = subtitle(a)
        for k, o in enumerate(pair):
            p = lz.compress(np.ascontiguousarray(a[:, k * 128:k * 128 + 128]).tobytes())
            assert len(p) <= room[o], (hex(o), len(p), room[o])
            dat[o:o + room[o]] = p + b'\0' * (room[o] - len(p))
    name_buttons(dat)
    tags(dat, room)
    signs(dat, room)


# Outlined kana words in 8bpp title blobs: (blob, rows y0:y1 cleared, label, scale, fill, outline, halo or None).
# おしまい / ロード中・・・ / スタートをおしてね; English centred on the old word's columns.
SIGNS = [(0x129B000, 0, 24, 'The End', 2, 50, 57, 56),
         (0x129F770, 0, 15, 'Loading . . .', 1, 255, 70, None),
         (0x129F770, 72, 85, 'Press Start', 1, 74, 23, None)]


def dilate(m):
    p = np.pad(m, 1)
    return np.logical_or.reduce([p[1 + dy:p.shape[0] - 1 + dy, 1 + dx:p.shape[1] - 1 + dx]
                                 for dy in (-1, 0, 1) for dx in (-1, 0, 1)])


def sign(a, y0, y1, label, scale, fill, outline, halo):
    cols = np.nonzero(a[y0:y1].any(0))[0]
    a[y0:y1] = 0
    m = text_mask(label, (1, 12) if set(label) & set('gjpqy') else (1, 10), bold=scale == 1)  # 2x is thick already
    m = m.repeat(scale, 0).repeat(scale, 1)
    h, w = m.shape
    rings = 2 if halo is not None else 1
    H, W = h + 2 * rings, w + 2 * rings
    x = (cols.min() + cols.max() + 1) // 2 - W // 2
    y = y0 + (y1 - y0 - H) // 2
    assert y >= y0 and x >= 0 and x + W <= 128 and H <= y1 - y0, (label, x, y, W, H)
    big = np.zeros((H, W), bool); big[rings:rings + h, rings:rings + w] = m
    out1 = dilate(big)
    reg = a[y:y + H, x:x + W]
    if halo is not None: reg[dilate(out1)] = halo
    reg[out1] = outline
    reg[big] = fill


def signs(dat, room):
    for o in dict.fromkeys(s[0] for s in SIGNS):
        a = unpack(dat, o, room[o]).copy()
        for s in SIGNS:
            if s[0] == o: sign(a, *s[1:])
        p = lz.compress(a.tobytes())
        assert len(p) <= room[o], (hex(o), len(p), room[o])
        dat[o:o + room[o]] = p + b'\0' * (room[o] - len(p))


# Memory card screen tags ロード/セーブ/デリート: LZ blob (128x128 4bpp at VRAM (512,0)); per tag (first text
# row, fill, shadow); text index 1. Lettering area cols 84-122 (the pill continues in the next texture).
TAG_BLOB, TAGS = 0x17D79B4, [(85, 6, 0xD, 'Load'), (101, 5, 0xE, 'Save'), (117, 7, 0xF, 'Delete')]


def tags(dat, room):
    o = TAG_BLOB
    b = np.frombuffer(lz.decompress(bytes(dat[o:o + 16 + room[o]]))[0], np.uint8).reshape(128, 64)
    p = np.zeros((128, 128), np.uint8); p[:, 0::2] = b & 15; p[:, 1::2] = b >> 4
    for y0, fill, shadow, label in TAGS:
        reg = p[y0 - 1:y0 + 9, 84:123]
        reg[np.isin(reg, (1, shadow))] = fill
        m = text_mask(label, bold=False)
        h, w = m.shape
        x = 103 - w // 2
        assert x >= 84 and x + w + 1 <= 123, label
        sh = p[y0:y0 + h, x + 1:x + w + 1]
        sh[m & (sh == fill)] = shadow
        p[y0 - 1:y0 - 1 + h, x:x + w][m] = 1
    new = lz.compress((p[:, 0::2] | p[:, 1::2] << 4).tobytes())
    assert len(new) <= room[o], (len(new), room[o])
    dat[o:o + room[o]] = new + b'\0' * (room[o] - len(new))

# Logo subtitle ロールプレイングゲーム: white (255) on the black band (184) of the logo, 8bpp, split over two
# side-by-side blobs (VRAM (896,0) and (960,0)); rows 53-61, columns 34-164 of the joined 256-px image.
LOGO = [(0x11E7B28, 0x11E9014), (0x12A5010, 0x12A64FC)]


def subtitle(a, label='Role-Playing Game'):
    a = a.copy()
    a[53:62, 30:165] = 184
    m = text_mask(label, (1, 12))                                # bold, with descenders (rows 62-63 are band)
    h, w = m.shape
    x = 99 - w // 2
    assert x >= 34 and x + w <= 165, w
    a[53:53 + h, x:x + w][m] = 255
    return a


# Name-entry buttons: raw 4bpp image, 128 px wide (64 bytes a row), at DATA 0x1295800 (VRAM (768,0)).
# Row 0-11: ひら カタ 英数 もどる (32 px each), rows 12-23: OK (kept). Index 1 = fill, f = ink, a = anti-alias.
# Every page of the patched grid is the same English page, so the three page buttons all say ABC.
NAME_IMG, NAME_LABELS = 0x1295800, ['ABC', 'ABC', 'ABC', 'Del']


def name_buttons(dat):
    b = np.frombuffer(bytes(dat[NAME_IMG:NAME_IMG + 64 * 12]), np.uint8)
    p = np.zeros((12, 128), np.uint8); p[:, 0::2] = (b & 15).reshape(12, 64); p[:, 1::2] = (b >> 4).reshape(12, 64)
    for k, label in enumerate(NAME_LABELS):
        cell = p[:, k * 32:k * 32 + 32]
        cell[1:11][np.isin(cell[1:11], (0xA, 0xF))] = 1
        cell[1:10, 2:25][cell[1:10, 2:25] == 9] = 1             # 9 = kana shading here, pill shadow further right
        g = {name: (adv, rows) for name, adv, rows in eng.GLYPHS}
        m = np.hstack([np.array([[c == '#' for c in (rows.get(r, '') + '.' * adv)[:adv]] for r in range(1, 10)])
                       for adv, rows in (g[ch] for ch in label)])
        h, w = m.shape
        x = 15 - w // 2
        cell[1:1 + h, x:x + w][m] = 0xF
    dat[NAME_IMG:NAME_IMG + 64 * 12] = (p[:, 0::2] | p[:, 1::2] << 4).tobytes()


if __name__ == '__main__' and sys.argv[1:2] == ['sheet']:
    from PIL import Image
    d = open(os.path.join(os.path.dirname(CLUT), '../work/orig/DATA.DAT'), 'rb').read()
    cl = np.frombuffer(open(CLUT, 'rb').read(), '<u2')
    rgb = lambda a: np.stack([(cl[a] & 31) << 3, ((cl[a] >> 5) & 31) << 3, ((cl[a] >> 10) & 31) << 3], -1).astype(np.uint8)
    room = {o: r for o, us, cs, r in blobs.find(d)}
    rows = [np.hstack([rgb(a := unpack(d, o, room[o])), rgb(redraw(a, cl, l))]) for o, l in BLOBS.items()]
    Image.fromarray(np.vstack(rows)).resize((512, 1024), 0).save(sys.argv[2])
