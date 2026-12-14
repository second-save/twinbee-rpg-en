"""List the talk objects of the scenes in a RAM dump (warp.lua DUMP=n -> ram.bin): for each scene file in RAM, its
object table (scene header +4: entries [s16 a, b, c, d, cond?, talk list]) and the live field objects whose +0x70
points to that talk list, with their x/z (obj +0xC/+0x10, warp.lua X/Z units) and the first condition of each
talk event. Use: walk the hero next to x/z, or pass the obj address to talk.lua (TALK=..).
usage: objects.py work/debug/X/ram.bin"""
import glob, os, re, struct, sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import psxdisc

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAT = psxdisc.Disc(os.path.join(ROOT, 'build/twinbee.bin')).read('/DATA.DAT')
ram = open(sys.argv[1], 'rb').read()
u32 = lambda a: struct.unpack_from('<I', ram, a & 0x1fffff)[0]
ok = lambda p: 0x80010000 <= p < 0x80200000


def refs(v):
    p, j, out = struct.pack('<I', v), 0, []
    while (j := ram.find(p, j)) >= 0:
        out.append(0x80000000 + j); j += 4
    return out


def conds(p):
    out = []
    for i in range(12):
        op, a = struct.unpack_from('<2H', ram, (p & 0x1fffff) + 4 * i)
        if not op: break
        out.append(f'{op:x}:{a:x}')
    return ' '.join(out)


for f in sorted(glob.glob(os.path.join(ROOT, 'script/ja/s[0-9]*.txt'))):
    b, o = (int(v, 16) for v in re.search(r'@([0-9a-f]+)\+([0-9a-f]+)', open(f, encoding='utf-8').read()).groups())
    i = ram.find(DAT[b + o:b + o + 48])
    if i < 0: continue
    base = 0x80000000 + i - o
    tab = u32(base + u32(base) + 4)
    if not ok(tab): continue
    k = 0
    while ok(e := u32(tab + 4 * k)) and k < 64:
        h = struct.unpack_from('<4h', ram, e & 0x1fffff)
        lst = u32(e + 12)
        evs = []
        if ok(lst):
            j = 0
            while ok(t := u32(lst + 4 * j)) and j < 16:
                evs.append(conds(u32(t)) or 'always'); j += 1
        objs = [r - 0x70 for r in refs(lst) if r - 0x70 > 0x80100000] if ok(lst) else []
        pos = ' '.join(f'obj {a:08x} x={struct.unpack_from("<h", ram, (a & 0x1fffff) + 0xc)[0]} '
                       f'z={struct.unpack_from("<h", ram, (a & 0x1fffff) + 0x10)[0]}' for a in objs)
        print(f'{os.path.basename(f)[:4]} #{k} {h} {pos or "(no live object)"} | ' + ' / '.join(evs))
        k += 1
