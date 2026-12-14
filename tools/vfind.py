"""Find where a bit of screen comes from in VRAM: the bright pixels of SHOT's rect become a mask, and every
4bpp and 8bpp texture position whose pixels are one index on the mask (and another off it) is reported.
usage: vfind.py SHOT.png x,y,w,h DUMP.vram.bin [--thresh 200] [--dark]   (needs a 1:1 screen, 512 or 320 wide)"""
import sys
import numpy as np
from PIL import Image


def find(m, vram):
    v = np.frombuffer(open(vram, 'rb').read(), '<u2')[:512 * 1024].reshape(512, 1024)
    h, w = m.shape
    on, off = np.argwhere(m), np.argwhere(~m)
    out = []
    for bpp, n in ((4, 4), (8, 2)):
        p = np.zeros((512, 1024 * n), np.int16)
        for i in range(n): p[:, i::n] = (v >> (bpp * i)) & ((1 << bpp) - 1)
        H, W = p.shape
        ref = p[on[0][0]:on[0][0] + H - h, on[0][1]:on[0][1] + W - w]
        ok = ref != 0
        for y, x in on[1:]:
            ok &= p[y:y + H - h, x:x + W - w] == ref
            if not ok.any(): break
        for y, x in off[:80]: ok &= p[y:y + H - h, x:x + W - w] != ref
        out += [(bpp, int(x) // n, int(y), int(x) % n) for y, x in np.argwhere(ok)[:5]]
    return out          # (bpp, VRAM halfword x, y, pixel within the halfword)


if __name__ == '__main__':
    shot, rect, vram = sys.argv[1:4]
    x, y, w, h = map(int, rect.split(','))
    t = int(sys.argv[sys.argv.index('--thresh') + 1]) if '--thresh' in sys.argv else 200
    L = np.array(Image.open(shot).convert('L')).astype(int)[y:y + h, x:x + w]
    m = L < 60 if '--dark' in sys.argv else L > t
    ys, xs = np.nonzero(m)
    m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    print('mask', m.shape, 'at', x + xs.min(), y + ys.min())
    for r in find(m, vram): print('bpp %d  vram x %d (+%d px)  y %d' % (r[0], r[1], r[3], r[2]))
