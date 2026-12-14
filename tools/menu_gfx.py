"""Field-menu tabs (Select): ベルパワー / アイテム / ミキサー / つよさ / せってい / ならびかえ.
They are small-font strings ([count][E-lead pairs][00], pointer table at RAM 0x801C5550) in the field-menu
overlay, which is the LZ blob at EXE 0x53F4C (unpacked to RAM 0x801C2000; the raw copy at DATA 0x100C500 is
not what the game loads), drawn by FUN_801150E8 as 12x7 sprites from the E font page (VRAM (448,448), DATA
0x11BE868 = u<128, 0x11BF868 = u>=128; 4bpp holding two 2bpp layers: lead&2 picks the layer, lead&1 the half;
pixel 2 = blue ink, 1 = light shadow). The count right-aligns the label (12 px a pair).
apply(dat): each English label is drawn in a 7-row bold caps font (2-px stems, 2-px shadow to the right, as the
kana), cut into 12-px cells written into free font cells, and the strings are rewritten to those cells."""
import os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
import lz

FONT0, BLOB, BLOB_END, RAM = 0x11BE868, 0x53F4C, 0x55768, 0x801C2000     # BLOB_END: the next blob's header
OVL, PTRS = 0x3500, 0x3550                     # offsets in the unpacked overlay (RAM 0x801C5500 / 0x801C5550)
# Blank cells (half 1, row 4; rows 5-7 are overwritten at runtime by the MENU logo), then kana of the tab words
# (ベルパワつよさ): tools/small.py keeps those cells (UV_LABELS) and no untranslated small-font row uses them.
# アイテム/ミキサー/ー stay: the Item/Mixer pages' side tags are sprites pointing straight at those kana.
FREE = [(0xE1, b) for b in range(0xC2, 0xCA)] + [(0xE3, b) for b in range(0xC4, 0xCA)] + \
       [(0xE2, 0xF2), (0xE2, 0xC8), (0xE2, 0xF4), (0xE2, 0xD1), (0xE0, 0xE5), (0xE1, 0x85), (0xE0, 0xD8)]
TABS = ['BELL POWER', 'ITEMS', 'BLENDER', 'STATUS', 'SETTINGS', 'SORT']        # pointer-table order
# string slots (offset, bytes) of the original strings (small.py rewrites them first); STATUS does not fit
# つよさ's 8 bytes, so STATUS and SORT swap slots
CRC = 0x792BC238      # crc32 of the FREE cells' original layer pixels: an earlier build step must not touch them
SLOTS = [(0x3518, 12), (0x3500, 12), (0x350C, 12), (0x3538, 12), (0x352C, 12), (0x3524, 8)]

G = {' ': ['..', '..', '..', '..', '..', '..', '..'],
     'A': ['.###.', '##.##', '##.##', '#####', '##.##', '##.##', '##.##'],
     'B': ['####.', '##.##', '##.##', '####.', '##.##', '##.##', '####.'],
     'D': ['####.', '##.##', '##.##', '##.##', '##.##', '##.##', '####.'],
     'E': ['####', '##..', '##..', '###.', '##..', '##..', '####'],
     'G': ['.####', '##...', '##...', '##.##', '##.##', '##.##', '.####'],
     'I': ['##'] * 7,
     'L': ['##..', '##..', '##..', '##..', '##..', '##..', '####'],
     'M': ['##...##', '###.###', '#######', '##.#.##', '##...##', '##...##', '##...##'],
     'N': ['##..##', '###.##', '######', '##.###', '##..##', '##..##', '##..##'],
     'O': ['.###.', '##.##', '##.##', '##.##', '##.##', '##.##', '.###.'],
     'P': ['####.', '##.##', '##.##', '####.', '##...', '##...', '##...'],
     'R': ['####.', '##.##', '##.##', '####.', '##.#.', '##.##', '##.##'],
     'S': ['.####', '##...', '##...', '.###.', '...##', '...##', '####.'],
     'T': ['######', '..##..', '..##..', '..##..', '..##..', '..##..', '..##..'],
     'U': ['##.##', '##.##', '##.##', '##.##', '##.##', '##.##', '.###.'],
     'W': ['##...##', '##...##', '##.#.##', '##.#.##', '##.#.##', '#######', '.##.##.']}


def label(text):
    """7-row image: 2 = ink, 1 = shadow (ink smeared 2 px right), 1-px gap between letters."""
    ink = np.hstack([np.pad(np.array([[c == '#' for c in r] for r in G[ch]]), ((0, 0), (0, 1))) for ch in text])
    ink = np.pad(ink, ((0, 0), (0, 1)))                  # room for the last letter's 2-px shadow
    sh = np.zeros_like(ink); sh[:, 1:] |= ink[:, :-1]; sh[:, 2:] |= ink[:, :-2]
    return np.where(ink, 2, np.where(sh, 1, 0)).astype(np.uint8)


def cells(img):
    """right-aligned 12x8 slices, left to right."""
    while img.shape[1] % 12 in (1, 2) and img[:, -1].max() < 2: img = img[:, :-1]   # drop a shadow-only tail
    n = -(-img.shape[1] // 12)
    full = np.zeros((8, n * 12), np.uint8)
    full[:7, n * 12 - img.shape[1]:] = img
    return [full[:, k * 12:k * 12 + 12] for k in range(n)]


def page(dat, half):
    b = np.frombuffer(bytes(dat[FONT0 + 0x1000 * half:FONT0 + 0x1000 * half + 0x1000]), np.uint8).reshape(64, 64)
    n = np.zeros((64, 128), np.uint8); n[:, 0::2] = b & 15; n[:, 1::2] = b >> 4
    return n


def cell(pages, lead, b):
    """(view of the 12x8 cell's 4bpp pixels, bit shift of its layer)"""
    return pages[lead & 1][(b >> 4) * 8 - 64:(b >> 4) * 8 - 56, (b & 15) * 12:(b & 15) * 12 + 12], 2 if lead & 2 else 0


def apply(dat, exe):
    ovl = bytearray(lz.decompress(bytes(exe[BLOB:BLOB_END]))[0])
    assert ovl[PTRS:PTRS + 24] == bytes.fromhex('1855 1c80 0055 1c80 0c55 1c80 2455 1c80 2c55 1c80 3855 1c80'), \
        'menu overlay pointer table moved'
    pages = [page(dat, 0), page(dat, 1)]
    crc = 0
    for lead, b in FREE:
        p, sh = cell(pages, lead, b); crc = zlib.crc32((p >> sh & 3).tobytes(), crc)
    assert crc == CRC, 'menu_gfx.FREE font cells were changed by an earlier build step'
    free, used, out = list(FREE), {}, []
    for en in TABS:
        codes = b''
        for c in cells(label(en)):
            key = c.tobytes()
            if key not in used:                            # identical slices share a cell (BLENDER/POWER "ER")
                lead, b = used[key] = free.pop(0)
                p, sh = cell(pages, lead, b)
                p[:] = (p & (~(3 << sh) & 15)) | (c << sh)
            codes += bytes(used[key])
        out.append(bytes([len(codes) // 2]) + codes + b'\0')
    for half in (0, 1):
        p = pages[half]
        dat[FONT0 + 0x1000 * half:FONT0 + 0x1000 * half + 0x1000] = (p[:, 0::2] | p[:, 1::2] << 4).tobytes()
    for k, (s, (o, n)) in enumerate(zip(out, SLOTS)):
        assert len(s) <= n, (TABS[k], len(s), n)
        ovl[o:o + n] = s + b'\0' * (n - len(s))
        ovl[PTRS + 4 * k:PTRS + 4 * k + 4] = (RAM + o).to_bytes(4, 'little')
    p = lz.compress(bytes(ovl))
    assert len(p) <= BLOB_END - BLOB, (len(p), BLOB_END - BLOB)
    exe[BLOB:BLOB_END] = p + b'\0' * (BLOB_END - BLOB - len(p))
    print(f'menu tabs: {len(TABS)} labels in {len(used)} font cells')


MONEY = 0x356C     # money-panel label おかね (F codes, RAM 0x801C556C): its kana cells are reused by the glyph cache


def money(exe, codes):
    """Write the glyph-cache codes of the money label (from fixed.apply's cache) into the overlay blob."""
    ovl = bytearray(lz.decompress(bytes(exe[BLOB:BLOB_END]))[0])
    assert ovl[MONEY:MONEY + 8] == bytes.fromhex('fe04fe05fe270000') and len(codes) < 8, 'money label moved'
    ovl[MONEY:MONEY + 8] = codes + b'\0' * (8 - len(codes))
    p = lz.compress(bytes(ovl))
    assert len(p) <= BLOB_END - BLOB, (len(p), BLOB_END - BLOB)
    exe[BLOB:BLOB_END] = p + b'\0' * (BLOB_END - BLOB - len(p))


assert label('I').shape == (7, 4) and len(cells(label('SORT'))) == 2
