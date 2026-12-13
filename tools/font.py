"""TwinBee RPG dialogue font, read from a VRAM dump (font page at VRAM x=960, y=256, 4bpp, one glyph per bit plane).
Character code Fx yy (from FUN_80116164 in the EXE):
  plane = x & 3, v = 8 + (yy >> 4) * 12 + (x & 4) * 32, u = (yy & 15) * 16 + (x & 8) * 16
usage: font.py VRAM.bin render HEXBYTES OUT.png     draw a byte string (Fx yy pairs; other bytes as gaps)
       font.py VRAM.bin sheet OUT.png              every code, 16 per row, x by x
Library: glyph(vram, x, yy) -> 12x16 numpy bool array"""
import sys, numpy as np
from PIL import Image


def load(path):
    return np.frombuffer(open(path, 'rb').read(), '<u2')[:512 * 1024].reshape(512, 1024)


def glyph(vram, x, yy):
    u = ((yy & 15) * 16 + (x & 8) * 16) & 0xFF   # byte arithmetic in the game: x bit 3 shifts by half a row, wrapping
    v = 8 + (yy >> 4) * 12 + (x & 4) * 32
    out = np.zeros((12, 16), bool)
    for dy in range(12):
        for dx in range(16):
            px = u + dx
            w = vram[256 + v + dy][960 + px // 4]
            out[dy, dx] = (w >> (4 * (px % 4) + (x & 3))) & 1
    return out


def render(vram, codes):
    cells = []
    i = 0
    while i < len(codes):
        b = codes[i]
        if b >= 0xF0 and i + 1 < len(codes):
            cells.append(glyph(vram, b & 15, codes[i + 1])); i += 2
        else:
            cells.append(np.zeros((12, 16), bool)); i += 1
    img = np.hstack(cells) if cells else np.zeros((12, 16), bool)
    return Image.fromarray((~img).astype(np.uint8) * 255).resize((img.shape[1] * 3, 36), Image.NEAREST)


if __name__ == '__main__':
    vram = load(sys.argv[1])
    if sys.argv[2] == 'render':
        render(vram, bytes.fromhex(sys.argv[3])).save(sys.argv[4])
    elif sys.argv[2] == 'sheet':
        rows = []
        for x in range(16):
            for r in range(10):
                rows.append(np.hstack([np.pad(glyph(vram, x, r * 16 + c), 1) for c in range(16)]))
        img = np.vstack(rows)
        Image.fromarray((~img).astype(np.uint8) * 255).save(sys.argv[3])
