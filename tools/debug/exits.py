"""List a map's exits (destination loc + spawn x/z) from a warp.lua RAM dump (DUMP=n -> ram.bin).
Exit record (16 bytes, found in the loaded map data): s16 [?, ?, ?, ?, x, y?, z, loc]; x/z = the spawn in the
destination room (event coordinates, usable as warp.lua X/Z). Records are matched by shape, so expect a few false hits.
usage: exits.py work/debug/X/ram.bin [loc ranges, default 1-3999]"""
import struct, sys

ram = open(sys.argv[1], 'rb').read()
lo, hi = (int(v) for v in (sys.argv[2].split('-') if len(sys.argv) > 2 else ('1', '3999')))
for o in range(0x10000, len(ram) - 16, 4):
    h = struct.unpack_from('<8h', ram, o)
    if lo <= h[7] <= hi and h[0] == 0 and -4096 < h[1] < 0 and h[2] == 0 and h[3] == 0 and 100 < h[4] and 100 < h[6] and h[5] >= 0:
        print(f'{0x80000000 + o:08x} loc={h[7]} x={h[4]} z={h[6]} ({h[1]} {h[5]})')
