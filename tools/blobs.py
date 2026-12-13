"""LZ blobs (tools/lz.py) in DATA.DAT: find them and their room on disc.
find(d) -> [(offset, usize, csize, room)]; room = bytes from the blob start to the next nonzero byte (or the next
blob header), i.e. the original packed size plus its zero padding. Cached in work/blobs.json.
  blobs.py fit   -> re-pack every blob that holds Japanese text and report which would not fit."""
import os, sys, json, struct
sys.path.insert(0, os.path.dirname(__file__))
import lz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, 'work/blobs.json')


def find(d):
    if os.path.exists(CACHE): return [tuple(x) for x in json.load(open(CACHE))]
    hits = []
    for o in range(0, len(d) - 16, 4):
        if d[o:o + 8] != b'\0' * 8: continue
        us, cs = struct.unpack_from('<II', d, o + 8)
        if not (64 <= us <= 0x40000 and 32 <= cs < us and o + 16 + cs <= len(d)): continue
        try: out, end = lz.decompress(d[o:o + 16 + cs + 4])
        except (IndexError, struct.error): continue
        if len(out) == us and 0 <= cs - (end - 16) < 4: hits.append([o, us, cs])
    starts = {h[0] for h in hits}
    for h in hits:
        e = h[0] + 16 + h[2]
        while e < len(d) and d[e] == 0 and e not in starts: e += 1
        if e in starts: pass
        elif e > h[0] + 16 + h[2] + 8 and d[e - 8:e] == b'\0' * 8 and e - 8 in starts: e -= 8
        h.append((e & ~3) - h[0])
    json.dump(hits, open(CACHE, 'w'))
    return [tuple(x) for x in hits]


if __name__ == '__main__' and sys.argv[1:] == ['fit']:
    import textscan
    d = open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()
    bad = seen = 0
    done = {}
    for o, us, cs, room in find(d):
        out, _ = lz.decompress(d[o:o + 16 + cs + 4])
        if not any(True for _ in textscan.runs(out, 3)): continue
        seen += 1
        n = done.get(out) or len(lz.compress(out)); done[out] = n
        if n > room: bad += 1; print(f'{o:#x} us {us} cs {cs} room {room} ours {n - 16}')
    print(seen, 'text blobs,', bad, 'would not fit re-packed')
