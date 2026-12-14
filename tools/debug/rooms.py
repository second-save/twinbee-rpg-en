"""List the rooms (sub-locations) of the loaded map and the scene file each one runs, from a warp DUMP.
The hero object (*0x801ACE04) word 0x17 = current room object; room objects are chained by +0x48/+0x4C,
+0x6C = location id (3350, 3351.. = rooms of one map), +0x34 = scene base (FUN_800e8788 hands it to the scene
loader when the hero enters the room). Scene files are matched by the cond+script bytes of their first event in
the original DATA.DAT (not relocated, unchanged by the translation; moved groups break message matching);
twins with the same events print as s123/s128. Rooms without events print their scene address (or -).
usage: rooms.py work/debug/X/ram.bin"""
import glob, os, re, struct, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAT = open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()
r = open(sys.argv[1], 'rb').read()
u = lambda a: struct.unpack_from('<I', r, a & 0x1fffff)[0]
h = lambda a: struct.unpack_from('<h', r, a & 0x1fffff)[0]
d32 = lambda o: struct.unpack_from('<I', DAT, o)[0]
SIG = {}  # first event's cond 16 bytes + script 16 bytes -> scene names
for f in sorted(glob.glob(os.path.join(ROOT, 'script/ja/s[0-9]*.txt'))):
    B = int(re.search(r'@([0-9a-f]+)\+', open(f, encoding='utf-8').read()).group(1), 16)
    ev = d32(B + d32(B) + 0xC)
    if ev and d32(B + ev):
        c, s = d32(B + ev), d32(B + ev + 4)
        SIG.setdefault(DAT[B + c:B + c + 16] + DAT[B + s:B + s + 16], []).append(os.path.basename(f)[:4])


def name(s):
    if not s: return '-'
    rel = lambda p: p if p >= 0x80000000 else s + p  # pointers are relocated once the room is entered
    ev = rel(u(s + 4 + 0xC)) if u(s) == 4 and u(s + 4 + 0xC) else 0  # header at s+4
    if ev and 0x80000000 <= ev < 0x80200000 and u(ev):
        c, sc = rel(u(ev)), rel(u(ev + 4))
        k = r[c & 0x1fffff:(c & 0x1fffff) + 16] + r[sc & 0x1fffff:(sc & 0x1fffff) + 16]
        if k in SIG: return '/'.join(SIG[k])
    return hex(s)
cur = u(u(0x801ACE04) + 0x17 * 4)
a, seen = cur, {cur}
while u(a + 0x48) and h(u(a + 0x48) + 0x6C) > 0 and u(a + 0x48) not in seen:  # back to the first room
    a = u(a + 0x48); seen.add(a)
seen = set()
while 0x80000000 <= a < 0x80200000 and h(a + 0x6C) > 0 and a not in seen:  # the chain can be circular
    seen.add(a)
    s = u(a + 0x34)
    print(f'{h(a + 0x6C)}{" *" if a == cur else "  "} scene {name(s)}')
    a = u(a + 0x4C)
