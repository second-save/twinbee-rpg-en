"""LZ codec of FUN_8010E9B0 (overlays kept compressed in VRAM, e.g. the field options menu, DATA 0xC75800).
Blob = 16-byte header [8 zero bytes][u32 unpacked size][u32 packed size] + stream.
Stream: flag bits LSB first, fetched a byte at a time as needed. 0 = literal byte. 1 = reference, then a bit:
  0 = long: bytes hi, lo: dist = (hi<<8|lo)>>4 (1..4095); lo&15 != 0 -> count = (lo&15)+2 (3..17),
      else count = third byte + 1 (1..256); hi = lo = 0 ends the stream.
  1 = short: two bits a, b -> count = a*2 + b + 2 (2..5), then a byte dist (0 = 256)."""
import struct


class _Bits:
    def __init__(self, src, pos): self.s, self.p, self.n, self.c = src, pos, 0, 0

    def bit(self):
        if self.n == 0: self.c, self.n, self.p = self.s[self.p], 8, self.p + 1
        b = self.c & 1; self.c >>= 1; self.n -= 1
        return b

    def byte(self):
        v = self.s[self.p]; self.p += 1
        return v


def decompress(blob):
    usize, csize = struct.unpack_from('<II', blob, 8)
    r, out = _Bits(blob, 16), bytearray()
    while True:
        if not r.bit(): out.append(r.byte()); continue
        if not r.bit():
            hi, lo = r.byte(), r.byte()
            if hi == 0 and lo == 0: break
            dist = (hi << 8 | lo) >> 4
            n = (lo & 15) + 2 if lo & 15 else r.byte() + 1
        else:
            a = r.bit(); b = r.bit()
            n = a * 2 + b + 2
            dist = r.byte() or 256
        for _ in range(n): out.append(out[-dist])
    return bytes(out), r.p


class _Out:
    def __init__(self): self.buf, self.flagpos, self.nbits = bytearray(), None, 8

    def bit(self, b):
        if self.nbits == 8: self.flagpos = len(self.buf); self.buf.append(0); self.nbits = 0
        if b: self.buf[self.flagpos] |= 1 << self.nbits
        self.nbits += 1


def compress(data):
    """Greedy LZ (hash chains); returns a whole blob with header."""
    o, i, n = _Out(), 0, len(data)
    heads = {}
    while i < n:
        best_len, best_d = 0, 0
        if i + 2 < n:
            for j in reversed(heads.get(data[i:i + 3], [])[-64:]):
                d = i - j
                if d > 4095: break
                L = 0
                while i + L < n and L < 256 and data[j + L] == data[i + L]: L += 1
                if L > best_len: best_len, best_d = L, d
        if best_len >= 2 and best_d <= 256 and best_len <= 5 and not (best_len >= 3 and best_d > 256):
            o.bit(1); o.bit(1); m = best_len - 2; o.bit(m >> 1); o.bit(m & 1); o.buf.append(best_d & 0xFF)
        elif best_len >= 3:
            o.bit(1); o.bit(0)
            if best_len <= 17: o.buf += bytes(((best_d << 4) >> 8, ((best_d << 4) & 0xF0) | (best_len - 2)))
            else: o.buf += bytes(((best_d << 4) >> 8, (best_d << 4) & 0xF0, best_len - 1))
        else:
            best_len = 1; o.bit(0); o.buf.append(data[i])
        for k in range(i, i + best_len):
            if k + 2 < n: heads.setdefault(data[k:k + 3], []).append(k)
        i += best_len
    o.bit(1); o.bit(0); o.buf += b'\0\0'
    return b'\0' * 8 + struct.pack('<II', len(data), len(o.buf)) + bytes(o.buf)


if __name__ == '__main__':
    import os
    d = open(os.path.join(os.path.dirname(__file__), '../work/orig/DATA.DAT'), 'rb').read()
    blob = d[0xC75800:0xC75800 + 0x2000]
    out, end = decompress(blob)
    usize, csize = struct.unpack_from('<II', blob, 8)
    assert len(out) == usize and 0 <= csize - (end - 16) < 4, (len(out), usize, end - 16, csize)  # padded to 4
    ram = os.path.join(os.path.dirname(__file__), '../work/run/m10/ram_000120.bin')
    if os.path.exists(ram):                       # the last bytes are variables the menu has already changed
        r = open(ram, 'rb').read()[0x1C0004:0x1C0004 + usize]
        assert sum(a != b for a, b in zip(r, out)) < 16, 'differs from RAM'
    again = compress(out)
    assert decompress(again)[0] == out
    print(f'lz ok: {usize} bytes, packed {csize} (ours {len(again) - 16})')
