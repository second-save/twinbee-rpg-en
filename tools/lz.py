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


def _matches(data, i, chain, maxc=48):
    """-> [(dist, length)] of earlier matches at i (length >= 2), nearest first."""
    n, out = len(data), []
    for j in reversed(chain[-maxc:]):
        d = i - j
        if d > 4095: break
        lo, hi = 2, min(256, n - i)                      # binary search the match length with slice compares
        if hi < 2 or data[j:j + 2] != data[i:i + 2]: continue
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if data[j:j + mid] == data[i:i + mid]: lo = mid
            else: hi = mid - 1
        out.append((d, lo))
    return out


def compress(data):
    """Optimal parse (bit costs: literal 9, short 12, long 18, long+count byte 26); returns a whole blob."""
    n = len(data)
    chains, cand = {}, [None] * n
    for i in range(n - 1):
        key = data[i:i + 2]
        cand[i] = _matches(data, i, chains.get(key, []))
        chains.setdefault(key, []).append(i)
    INF = 1 << 60
    cost, step = [INF] * (n + 1), [None] * (n + 1)
    cost[n] = 0
    for i in range(n - 1, -1, -1):
        best, how = 9 + cost[i + 1], (0, 1)
        longest = 0
        for d, L in cand[i] or ():
            if d <= 256:
                for l in range(2, min(5, L) + 1):
                    c = 12 + cost[i + l]
                    if c < best: best, how = c, (d, l)
            for l in range(3, min(17, L) + 1):
                c = 18 + cost[i + l]
                if c < best: best, how = c, (d, l)
            if L > longest: longest, ld = L, d
        for l in range(18, longest + 1):
            c = 26 + cost[i + l]
            if c < best: best, how = c, (ld, l)
        cost[i], step[i] = best, how
    o, i = _Out(), 0
    while i < n:
        d, l = step[i]
        if d == 0: o.bit(0); o.buf.append(data[i])
        elif l <= 5 and d <= 256 and (l == 2 or 12 + cost[i + l] == cost[i]):
            o.bit(1); o.bit(1); m = l - 2; o.bit(m >> 1); o.bit(m & 1); o.buf.append(d & 0xFF)
        else:
            o.bit(1); o.bit(0)
            if l <= 17: o.buf += bytes(((d << 4) >> 8, ((d << 4) & 0xF0) | (l - 2)))
            else: o.buf += bytes(((d << 4) >> 8, (d << 4) & 0xF0, l - 1))
        i += l
    o.bit(1); o.bit(0); o.buf += b'\0\0'
    while len(o.buf) % 4: o.buf.append(0)                # packed sizes are word multiples
    return b'\0' * 8 + struct.pack('<II', n, len(o.buf)) + bytes(o.buf)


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
