"""Scene files in DATA.DAT, parsed the way the game relocates them (FUN_8014D84C, FUN_8014D79C, FUN_8014D708).
Scene file at B: hdr = B + u32[B]. All pointers are B-relative u32 on disc.
  hdr+0x0 -> list of pointers (0-terminated)
  hdr+0x4 -> list of objects (0-term); obj+8, obj+0xC are pointers; obj+0xC -> list of subs (0-term);
             sub+4, sub+8 pointers; sub+8 -> message table (u32 list, 0-term, <= 255)
  hdr+0x8 -> list of structs (0-term); s+8, s+0xC pointers
  hdr+0xC -> event table: 12-byte [a, b, msgtab] until a == 0; msgtab -> message table
parse(d, B) -> dict(base=B, ptrs=[file offsets of every pointer field], msgtabs={table off: [msg offs]},
                    slots=[(file offset of a message-table entry, B-relative message offset)]) or None
find_scenes(d) scans every 4-aligned B.  usage: scenes.py [--list]"""
import os, struct, sys, re, bisect

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIMIT = 0x10000


class Bad(Exception): pass


def parse(d, B):
    n = len(d)
    def u(o):
        if o < B or o + 4 > n: raise Bad
        return struct.unpack_from('<I', d, o)[0]
    ptrs, msgtabs, slots = [], {}, []
    def ptr(o):                       # a pointer field at file offset o; returns target file offset or None
        v = u(o)
        if v == 0: return None
        if v >= LIMIT or v & 1: raise Bad
        ptrs.append(o); return B + v
    def lst(o, cap=512):              # 0-terminated list of pointers starting at file offset o
        out = []
        for i in range(cap):
            t = ptr(o + 4 * i)
            if t is None: return out
            out.append((o + 4 * i, t))
        raise Bad
    def msgtab(t):
        if t is None: return
        if t & 3: raise Bad
        if t - B in msgtabs: return
        offs = []
        for i in range(255):
            v = u(t + 4 * i)
            if v == 0: break
            if v >= LIMIT or v & 3: raise Bad
            ptrs.append(t + 4 * i); offs.append(v); slots.append((t + 4 * i, v))
        else: raise Bad
        msgtabs[t - B] = offs
    h0 = u(B)
    if not (4 <= h0 < 0x100) or h0 & 3: return None
    hdr = B + h0
    try:
        a = ptr(hdr)
        if a is not None: lst(a)
        objs = ptr(hdr + 4)
        if objs is not None:
            for _, ob in lst(objs, 128):
                ptr(ob + 8); subs = ptr(ob + 0xC)
                if subs is not None:
                    for _, sb in lst(subs, 128):
                        ptr(sb + 4); msgtab(ptr(sb + 8))
        l3 = ptr(hdr + 8)
        if l3 is not None:
            for _, s in lst(l3, 128):
                ptr(s + 8); ptr(s + 0xC)
        ev = ptr(hdr + 0xC)
        if ev is not None:
            for i in range(256):
                if u(ev + 12 * i) == 0: break
                ptr(ev + 12 * i); ptr(ev + 12 * i + 4); msgtab(ptr(ev + 12 * i + 8))
            else: raise Bad
    except Bad:
        return None
    if not msgtabs: return None
    return {'base': B, 'ptrs': ptrs, 'msgtabs': msgtabs, 'slots': slots}   # slots: (file offset, B-rel msg)


def find_scenes(d):
    out, B = [], 0
    while B < len(d) - 32:
        s = parse(d, B)
        if s: out.append(s)
        B += 4
    return out


QUOTE = re.compile(rb'\xd8(?:(?:[\xf0-\xff][\x00-\x9f])|[\x14\x11].|\xa0|[\xb0-\xbf]|\x02.){3,120}?\xd9', re.S)

if __name__ == '__main__':
    d = open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()
    sc = find_scenes(d)
    msgs = sorted({s['base'] + v for s in sc for t in s['msgtabs'].values() for v in t})
    quotes = [m.start() for m in QUOTE.finditer(d)]
    # a quote is covered if it lies between a message start and the next 0x1000 bytes of that message
    covered = sum(1 for q in quotes if (i := bisect.bisect(msgs, q) - 1) >= 0 and q - msgs[i] < 0x1000)
    print(len(sc), 'scene files,', len(msgs), 'messages; quotes covered', covered, 'of', len(quotes))
    if '--list' in sys.argv:
        for s in sc: print(f"{s['base']:#09x} sector {s['base'] // 2048} tables {len(s['msgtabs'])} msgs {sum(map(len, s['msgtabs'].values()))}")
