"""Dialogue-box contact sheet for a scene-tour run: finds the magenta-bordered text box in each shot, keeps one crop
per distinct page (the most typed-out frame of it), stacks the crops (frame number on the left) into
OUT.png, OUT_2.png.. (12 per page). Much cheaper to read than whole-frame sheets.
usage: boxsheet.py work/debug/tour/NAME OUT.png"""
import glob, os, sys
import numpy as np
from PIL import Image, ImageDraw

src, out = sys.argv[1], sys.argv[2]
PER, M = 12, 6


def box(a):
    mag = (a[..., 0] > 150) & (a[..., 1] < 110) & (a[..., 2] > 110)
    rows = np.where(mag.sum(1) > 80)[0]
    if len(rows) < 2 or rows[-1] - rows[0] < 20: return None
    y0, y1 = rows[0], rows[-1]
    cols = np.where(mag[y0:y1 + 1].sum(0) > 10)[0]
    if len(cols) < 2: return None
    return max(0, y0 - M), min(a.shape[0], y1 + M + 1), max(0, cols[0] - M), min(a.shape[1], cols[-1] + M + 1)


def ink(c):  # text pixels: saturated or dark, not the beige/grey box or the magenta border
    c = c.astype(int)
    sat = c.max(2) - c.min(2)
    mag = (c[..., 0] > 150) & (c[..., 1] < 110) & (c[..., 2] > 110)
    return ((sat > 70) | (c.sum(2) < 250)) & ~mag


keep = []  # [frame, crop, ink mask, box]
for f in sorted(glob.glob(os.path.join(src, 'f[0-9]*.png'))):
    a = np.asarray(Image.open(f).convert('RGB'))
    b = box(a)
    if not b: continue
    c = a[b[0]:b[1], b[2]:b[3]]
    m = ink(c)
    if m.sum() < 30: continue  # empty box
    if keep and keep[-1][3] == b:
        p = keep[-1][2]
        if (p & ~m).sum() < 15:  # same page, more typed (or equal): replace
            keep[-1] = [f, c, m, b]; continue
        if (m & ~p).sum() < 15: continue  # same page, less ink
    if any(k[3] == b and (k[2] ^ m).sum() < 15 for k in keep): continue  # a page seen before (choice loops)
    keep.append([f, c, m, b])

for i in range(0, max(len(keep), 1), PER):
    part = keep[i:i + PER]
    if not part: break
    w, h = 40 + max(k[1].shape[1] for k in part), sum(k[1].shape[0] + 2 for k in part)
    img = Image.new('RGB', (w, h), (40, 0, 40))
    d, y = ImageDraw.Draw(img), 0
    for f, c, _, _ in part:
        img.paste(Image.fromarray(c), (40, y))
        d.text((2, y + 2), os.path.basename(f)[1:7].lstrip('0'), fill=(255, 255, 0))
        y += c.shape[0] + 2
    p = out if i == 0 else out[:-4] + f'_{i // PER + 1}.png'
    img.save(p)
print(f'{out}: {len(keep)} pages of text', ' '.join(os.path.basename(k[0])[1:7] for k in keep))
