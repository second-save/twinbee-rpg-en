"""Labelled OCR sheets of the dialogue font, one per high nibble x (codes Fx 00..Fx 9F), plus code usage counts.
usage: fontsheets.py VRAM.bin OUTDIR      -> OUTDIR/Fx.png (row label = yy high nibble, col = low nibble), usage.tsv"""
import sys, os, re, collections, numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(__file__))
from font import load, glyph

vram = load(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
Z, CW, CH = 3, 20, 16
for x in range(16):
    img = Image.new('L', ((16 * CW + 12) * Z, (10 * CH + 10) * Z), 255); dr = ImageDraw.Draw(img)
    for c in range(16): dr.text(((12 + c * CW + 6) * Z, 1 * Z), f'{c:X}', fill=0)
    for r in range(10):
        dr.text((1 * Z, (10 + r * CH + 3) * Z), f'{r:X}', fill=0)
        for c in range(16):
            g = glyph(vram, x, r * 16 + c)
            gi = Image.fromarray((~g).astype(np.uint8) * 255).resize((16 * Z, 12 * Z), Image.NEAREST)
            img.paste(gi, ((12 + c * CW) * Z, (10 + r * CH) * Z))
            dr.rectangle([(12 + c * CW - 1) * Z, (10 + r * CH - 1) * Z, (12 + c * CW + 17) * Z, (10 + r * CH + 13) * Z], outline=180)
    img.save(f'{out}/F{x:X}.png')

d = open(os.path.join(os.path.dirname(__file__), '..', 'work', 'orig', 'DATA.DAT'), 'rb').read()
cnt = collections.Counter()
for m in re.finditer(rb'\xd8((?:[\xf0-\xff][\x00-\x9f]|[\xb0-\xbf])+)\xd9', d):
    s = m.group(1); i = 0
    while i < len(s):
        if s[i] >= 0xF0: cnt[(s[i], s[i + 1])] += 1; i += 2
        else: i += 1
with open(f'{out}/usage.tsv', 'w') as f:
    for (a, b), n in sorted(cnt.items()): f.write(f'{a:02X}{b:02X}\t{n}\n')
print(len(cnt), 'codes used in quoted lines;', sum(cnt.values()), 'chars')
