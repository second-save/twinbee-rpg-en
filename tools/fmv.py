"""English staff roll burned into STR/END_WS.STR (the ending movie; the credits are drawn on its black panels).

fmv.py segs [CARD..]     print the Japanese text segments jPSXdec-decoded key frames hold (to author CARDS)
fmv.py render            -> work/fmv/out/END_WS.STR (2048-byte file, same size), cached; build.py patches it in
fmv.py preview OUT       contact sheet: key frame of every card, original | patched (decoded back)
Method (from Kaisoku Tenshi's tools/fmvsubs.py): jPSXdec whole-frame replace on a copy of the extracted file,
then zero the stale bytes jPSXdec leaves after each shorter bitstream. Per card the Japanese text mask is taken
from the key frame; every frame where it shows (fades included, scaled by its measured brightness) gets the
mask painted with the panel black and the English drawn at the same line positions.
jPSXdec: tools/jpsxdec -> ~/develop/tools/jpsxdec (shared, gitignored).
"""
import os, re, struct, subprocess, sys, hashlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
JAR = f'{R}/tools/jpsxdec/jpsxdec_v2.1-beta/jpsxdec.jar'
SRC = f'{R}/work/orig/STR/END_WS.STR'
W = f'{R}/work/fmv'
OUT = f'{W}/out/END_WS.STR'
# shortcut: macOS system font, bundle a TTF if someone builds elsewhere
FONT = '/System/Library/Fonts/Supplemental/Arial.ttf'
SIZE, SS = 11, 4

# black panels the text sits on (x0, y0, x1, y1); the video covers the rest of the 320x224 frame
PANEL = {'R': (161, 0, 320, 224), 'L': (0, 0, 159, 224), 'B': (0, 113, 320, 224), 'T': (0, 0, 320, 111)}
# (key frame, panel, align, English per Japanese segment in (row, x) order). Names: Western order, no macrons.
CARDS = [
    (100, 'R', 'l', ['● Cast']),
    (180, 'R', 'l', ['TwinBee', 'Mayumi Tanaka', 'Light', 'Kappei Yamaguchi', 'WinBee', 'Miss Apple',
                     'Kumiko Nishihara']),
    (250, 'R', 'l', ['Pastel', 'Hekiru Shiina', 'Mint', 'GwinBee', 'Miss Peach', 'Miki Ito', 'Dr. Cinnamon',
                     'Kazumi Tanaka']),
    (420, 'L', 'l', ['Madoka', 'Mariko Koda', 'Little', 'Tomoko Maruo', 'Lapis', 'Hinako Kanamaru']),
    (560, 'L', 'l', ['White', 'Atsushi Kisaichi', 'Mustard', 'Hiroshi Kamiya', 'Dr. Warumon', 'Yukimasa Kishino']),
    (760, 'B', 'l', None),
    (860, 'B', 'l', None),
    (1010, 'T', 'l', None),
    (1110, 'T', 'l', None),
    (1250, 'L', 'l', ['● Staff']),
    (1290, 'L', 'l', ['Producer', 'Gozo Kitao', 'Scenario', 'Yasunori Ide', '(DessinDoll)', 'Junko Kawano']),
    (1400, 'L', 'l', ['Character Design', 'Hidenori Matsubara', '(Studio Ebisu)', 'Planning', 'Junko Kawano']),
    (1580, 'R', 'l', ['Director', 'Katsuaki Miyauchi', 'Programming', 'Katsuaki Miyauchi', 'Michio Horikiri',
                      'Nozomu Akimoto', 'Atsushi "Ucchii" Mizutani', 'Koji Kakichi', 'Hiroki Ikawa', 'SHUTARO']),
    (1700, 'R', 'l', ['Graphics', 'Takako Okamura', 'Junko Kawano', 'Mihoko Kimura', 'Masashi Tsuboyama',
                      'Tomohisa Koike', 'Yoshiyuki Suzuki', 'Ai Muroi', 'Masayuki Saruta']),
    (1850, 'R', 'l', ['Opening', 'Animation', 'Storyboard', 'Yasunori Ide', '(DessinDoll)', 'CG Animation',
                      'Makoto Toyama', 'Takahide Murakami', 'Naomi Hara']),
    (1980, 'R', 'l', ['Ending Animation', 'Kenichiro "Salvador" Imaizumi', 'Package &', 'Product Design',
                      'Yumiko Nozawa']),
    (2160, 'T', 'l', None),
    (2230, 'T', 'l', None),
    (2300, 'T', 'c', None),
    (2420, 'R', 'c', ['Opening Theme', '"Kitto, Zutto"', 'Vocals', 'Mariko Koda', 'Lyrics',
                      'PON & the TwinBee RPG', 'Lyrics Committee', 'Music', 'Hiroshi Tamawari',
                      'Maron Nagatsuki', 'Arrangement', 'Seiji Kameda']),
    (2520, 'R', 'c', ['Ending Theme', '"Aikotoba wa Be!!"', 'Vocals', 'Mariko Koda', 'Lyrics', 'Mariko Koda',
                      'Music', 'Miki Matsubara', 'Arrangement', 'Seiji Kameda']),
    (2680, 'L', 'l', ['Special Thanks', 'Domu', 'Teruhisa Ryu', 'Yukihiro Sato']),
    (2800, 'L', 'l', ['Executive', 'Producer', 'Kazumi Kitaue']),
]
# two-column cards: English keyed by the segment's (column, index in column) since rows don't line up
COLS = {
    760: (['Zakobee', 'Yusuke Numata', 'Shiizu', 'Megumi Ogata'],
          ['Salute', 'Wakana Yamazaki', 'Fortune Teller', 'Princess Melora', 'Kikuko Inoue']),
    860: (['Digger 1', 'Student', 'Conductor', 'Shogo Sakamoto'], ['Digger 2', 'Mayor', 'Yoshiyuki Kono']),
    1010: (['Machine Voice', 'Kid', 'Yukiko Mitsunaka', 'Morte', 'Noriko Hidaka'],
           ['Fieren', 'Omi Minami', 'Greed', 'Nobuo Tobita']),
    1110: (['Central Recording', 'Yoshikazu Iwanami', 'Arts Vision', 'Aoni Production', 'Ezaki Productions'],
           ['Ohsawa Office', 'Kyosen Ohashi Office', 'Gekidan 21seiki FOX', 'Production Baobab']),
    2160: (['Music', 'Hiroshi Tamawari', 'Sound Effects', 'Tomoo Sekine'],
           ['Sound Programmer', 'AKT', 'Voice Editing', 'Hideki Kasai']),
    2230: (['Booking Coordinator', 'Noboru Sakaue'], ['Sound Engineer', 'Imohore Imai']),
    2300: (['Opening/Ending Theme', 'Producer', 'Michael Maesawa', '(KME)'],
           ['Coordinator', 'Fumie Aoyagi', '(KME)']),
}


def jpsxdec(*args):
    os.makedirs(W, exist_ok=True)
    r = subprocess.run(['java', '-jar', JAR, *args], capture_output=True, text=True, cwd=W)   # its *.log files
    if r.returncode:
        raise SystemExit(f'jpsxdec {" ".join(args)}: {r.stdout[-500:]}{r.stderr[-500:]}')


def decode(stri, outdir):
    """Decode every frame of a 2048-byte STR file -> outdir/<name>[0][NNNN].png"""
    idx = f'{outdir}.idx'
    if os.path.exists(idx):
        os.remove(idx)
    jpsxdec('-f', stri, '-x', idx)
    jpsxdec('-x', idx, '-i', '0', '-vf', 'png', '-noaud', '-dir', outdir)
    return lambda n: f'{outdir}/{os.path.basename(stri)}[0][{n:04d}].png'


ORIG = lambda n: f'{W}/png/STR/END_WS.STR[0][{n:04d}].png'   # jPSXdec decode of the disc (fmv.md survey)
if not os.path.exists(ORIG(0)):
    ORIG = None


def frame(n):
    global ORIG
    if ORIG is None:
        ORIG = decode(SRC, f'{W}/orig_end')
    return np.asarray(Image.open(ORIG(n)).convert('RGB')).astype(np.int16)


def textmask(a, panel):
    """Bright grey pixels inside the panel = credit text."""
    x0, y0, x1, y1 = panel
    m = np.zeros(a.shape[:2], bool)
    sub = a[y0:y1, x0:x1]
    m[y0:y1, x0:x1] = (sub.max(2) > 70) & (sub.max(2) - sub.min(2) < 60)
    return m


def segments(m):
    """Text lines: row bands (an empty row between), each split at horizontal gaps > 24 px; a line taller than
    15 px is two touching lines (機械/子供), cut at its sparsest middle row. -> [(x0, y0, x1, y1)]"""
    rows = np.flatnonzero(m.any(1))
    out = []
    for band in np.split(rows, np.flatnonzero(np.diff(rows) > 1) + 1):
        y0, y1 = band[0], band[-1] + 1
        cols = np.flatnonzero(m[y0:y1].any(0))
        for c in np.split(cols, np.flatnonzero(np.diff(cols) > 24) + 1):
            x0, x1 = int(c[0]), int(c[-1]) + 1
            r = np.flatnonzero(m[y0:y1, x0:x1].any(1)) + y0
            a, b = int(r[0]), int(r[-1]) + 1
            if b - a > 15:
                cut = a + 6 + int(np.argmin(m[a + 6:b - 6, x0:x1].sum(1)))
                out += [(x0, a, x1, cut), (x0, cut, x1, b)]
            else:
                out.append((x0, a, x1, b))
    return sorted(out, key=lambda s: (s[1], s[0]))


def english(key, segs, align):
    """-> [(segment, text)] for a card."""
    card = next(c for c in CARDS if c[0] == key)
    if card[3] is not None:
        assert len(card[3]) == len(segs), f'card {key}: {len(segs)} segments, {len(card[3])} English lines'
        return list(zip(segs, card[3]))
    left, right = COLS[key]
    full = [s for s in segs if s[0] < 140 and s[2] > 180]          # a heading across both columns
    lc = [s for s in segs if s not in full and s[0] < 160]
    rc = [s for s in segs if s not in full and s[0] >= 160]
    assert len(full) + len(lc) == len(left) and len(rc) == len(right), \
        f'card {key}: segments {len(full)}+{len(lc)}/{len(rc)}, English {len(left)}/{len(right)}'
    return list(zip(full + lc, left)) + list(zip(rc, right))


def dilate(m, r):
    return np.asarray(Image.fromarray(m.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * r + 1))) > 0


def plan():
    """-> per card: (key, frame range, mask to erase, English alpha layer, text colour)"""
    font = ImageFont.truetype(FONT, SIZE * SS)
    out = []
    for key, pk, align, _ in CARDS:
        panel = PANEL[pk]
        a = frame(key)
        m = textmask(a, panel)
        segs = segments(m)
        erase = np.zeros_like(m)       # whole line boxes: the MDEC halo around the glyphs is below the mask threshold
        for x0, y0, x1, y1 in segs:
            erase[max(y0 - 2, panel[1]):min(y1 + 2, panel[3]), max(x0 - 2, panel[0]):min(x1 + 2, panel[2])] = True
        ring = dilate(erase, 2) & ~erase
        col = np.median(a[m], 0)
        lum = lambda f: f[m].mean() - f[ring].mean()
        k0 = lum(a)
        # shown = the Japanese lines brighter than the black around them (a bright video frame there is not)
        # and the same lines (correlation with the key frame: the next card often reuses the positions)
        D = dilate(m, 2)
        kd = a[D].astype(np.float32).mean(1); kd -= kd.mean()

        def vis(n):
            f = frame(n)
            if f[ring].mean() >= 30:
                return 0
            fd = f[D].astype(np.float32).mean(1); fd -= fd.mean()
            c = (fd * kd).sum() / (np.sqrt((fd * fd).sum() * (kd * kd).sum()) + 1e-6)
            return lum(f) / k0 if c > 0.6 else 0
        lo = key
        while lo > 0 and vis(lo - 1) > 0.04:
            lo -= 1
        hi = key
        while hi < 3240 and vis(hi + 1) > 0.04:
            hi += 1
        layer = Image.new('L', (320 * SS, 224 * SS))                # drawn 4x, box-filtered down: even spacing
        d = ImageDraw.Draw(layer)
        for (x0, y0, x1, y1), s in english(key, segs, align):
            dot = s.startswith('● ')                                  # Arial's bullet is tiny: draw the JP-size dot
            s = s[2:] if dot else s
            w = d.textlength(s, font=font) / SS + (11 if dot else 0)
            x = (x0 + x1 - w) / 2 if align == 'c' else x0
            x = max(panel[0] + 3, min(x, panel[2] - 3 - w))
            assert x + w <= panel[2] - 2, f'card {key}: "{s}" too wide ({w:.0f} px)'
            base = (y0 + y1) / 2 + 4                                 # cap height ~8 px, centred on the JP line
            if dot:
                d.ellipse(((x + 0.5) * SS, (base - 7.5) * SS, (x + 7.5) * SS, (base - 0.5) * SS), fill=255)
                x += 11
            d.text((x * SS, base * SS), s, font=font, fill=255, anchor='ls')
        layer = layer.resize((320, 224), Image.BOX)
        out.append((key, lo, hi, erase, np.asarray(layer).astype(np.float32) / 255, col, m, ring, k0))
    return out


def paint(n, cards):
    a = frame(n).astype(np.float32)
    hit = False
    for key, lo, hi, erase, layer, col, m, ring, k0 in cards:
        if not lo <= n <= hi:
            continue
        hit = True
        v = max(0.0, min(1.0, (a[m].mean() - a[ring].mean()) / k0))
        a[erase] = np.median(a[ring], 0)
        # the English may reach past the Japanese: it must still land on dark panel
        under = (layer > 0.2) & ~erase
        if under.any() and a[under].max() > 60:
            print(f'warning: frame {n} card {key}: English over bright pixels ({a[under].max():.0f})')
        al = (layer * v)[..., None]
        a = a * (1 - al) + col * al
    return Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8)) if hit else None


def stamp():
    return hashlib.sha1(open(__file__, 'rb').read()).hexdigest()


def render():
    if os.path.exists(f'{OUT}.stamp') and open(f'{OUT}.stamp').read() == stamp():
        return OUT
    cards = plan()
    os.makedirs(f'{W}/out/png', exist_ok=True)
    xml = ['<?xml version="1.0"?>', '<str-replace version="0.3">']
    frames = []
    for n in range(3241):
        im = paint(n, cards)
        if im:
            p = f'{W}/out/png/{n:04d}.png'
            im.save(p)
            # whole-frame replace: partial-replace keeps the frame's quantization, too coarse for small text
            xml.append(f'<replace frame="{n}">{p}</replace>')
            frames.append(n)
    xml.append('</str-replace>')
    open(f'{W}/out/END_WS.xml', 'w').write('\n'.join(xml) + '\n')
    tmp = f'{OUT}.tmp'
    open(tmp, 'wb').write(open(SRC, 'rb').read())
    idx = f'{W}/out/target.idx'
    if os.path.exists(idx):
        os.remove(idx)
    jpsxdec('-f', tmp, '-x', idx)
    jpsxdec('-x', idx, '-i', '0', '-replaceframes', f'{W}/out/END_WS.xml')
    zero_tails(tmp, frames)
    assert os.path.getsize(tmp) == os.path.getsize(SRC)
    os.replace(tmp, OUT)
    open(f'{OUT}.stamp', 'w').write(stamp())
    print(f'END_WS.STR: {len(frames)} frames with English credits ({len(cards)} cards)')
    return OUT


def zero_tails(path, frames):
    """jPSXdec leaves the old frame's bytes after the new (shorter) bitstream; the original encoder zero-padded.
    Zero every payload byte past 'used bytes' (header +0x0C) in the replaced frames' sectors."""
    want = set(frames)
    with open(path, 'r+b') as f:
        data = bytearray(f.read())
        order = []
        for o in range(0, len(data), 2048):
            s = data[o:o + 2048]
            if s[0:4] != b'\x60\x01\x01\x80':
                continue
            fn = struct.unpack_from('<I', s, 8)[0]
            if fn not in order:
                order.append(fn)
            if order.index(fn) not in want:
                continue
            chunk, used = struct.unpack_from('<H', s, 4)[0], struct.unpack_from('<I', s, 12)[0]
            keep = max(0, min(2016, used - chunk * 2016))
            data[o + 32 + keep:o + 2048] = bytes(2016 - keep)
        f.seek(0)
        f.write(data)


def preview(out, stri=OUT):
    """Key frame of every card: original left, decoded-back patched right."""
    new = decode(stri, f'{W}/check')
    sheet = Image.new('RGB', (640, 224 * len(CARDS)))
    for i, c in enumerate(CARDS):
        sheet.paste(Image.open(ORIG(c[0]) if ORIG else ''), (0, 224 * i))
        sheet.paste(Image.open(new(c[0])), (320, 224 * i))
    sheet.save(out)


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'segs':
        for key, pk, align, _ in CARDS:
            if len(sys.argv) > 2 and str(key) not in sys.argv[2:]:
                continue
            print(key, pk, segments(textmask(frame(key), PANEL[pk])))
    elif cmd == 'render':
        render()
    elif cmd == 'preview':
        preview(sys.argv[2], *sys.argv[3:])
    else:
        print(__doc__)
