"""Render a PS1 VRAM dump (1024x512 16-bit) to PNG: as 15-bit colour, and as 4bpp greyscale (4096 wide).
usage: vram.py DUMP.vram.bin OUTPREFIX"""
import sys, numpy as np
from PIL import Image

v = np.frombuffer(open(sys.argv[1], 'rb').read(), '<u2')[:512 * 1024].reshape(512, 1024)  # Redux dumps 2 MB; the first 1 MB is VRAM
r, g, b = (v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3
Image.fromarray(np.dstack([r, g, b]).astype(np.uint8)).save(sys.argv[2] + '_16.png')
n = np.zeros((512, 4096), np.uint8)
for i in range(4): n[:, i::4] = ((v >> (4 * i)) & 15) * 17
Image.fromarray(n).save(sys.argv[2] + '_4.png')
