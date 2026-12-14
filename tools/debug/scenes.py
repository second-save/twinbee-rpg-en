"""Write tools/debug/scenes.tsv: every scene file sNNN -> the map location(s) that load it and its events'
trigger conditions, decoded from the original DATA.DAT (docs: tools/debug/README.md).
Event table entry (scene hdr+0xC) = [cond, script, msgtab]. cond = u16 ops, AND-ed, 0 ends (FUN_80152e08, handler
table 0x80186D60): 1 F = flag F set, 2 F = flag F clear, 3 lo hi = hero x in range, 4 lo hi = hero z in range,
5 x0 x1 z0 z1 = box, 8/9 N = party member N in/out (FUN_8014c4e4),
0xA N L = member N level >= L, 0xD first = room-entry event (run once when the room loads, FUN_8014de04; else checked every frame).
NPC talk is not here: it is the scene's object table (hdr+4), listed by objects.py, others printed raw. Script = event VM bytes
(handler table 0x80186DFC + 8*op, operand count byte 0x80186E00 + 8*op): op 1 = message (ignored, idx), 5 = set
flag (u16), 6 = clear flag, 0x13 = room change. usage: scenes.py  (rewrites tools/debug/scenes.tsv)"""
import os, re, struct, glob

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DAT = open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()
EXE = open(os.path.join(ROOT, 'work/orig/SLPM_860.77'), 'rb').read()
COUNT = [EXE[0x80186E00 + 8 * n - 0x800E1200 + 0x800] for n in range(0x56)]
NARGS = {1: 1, 2: 1, 3: 2, 4: 2, 5: 4, 8: 1, 9: 1, 0xA: 2, 0xD: 0, 0x1D: 0}

# Map location -> scene files of the map's own group (first group read after the warp; cdlog runs on the JP disc,
# 2026-12-15, work/debug/cd/<loc>). Debug-menu label in brackets. Neighbouring maps are prefetched, not listed.
LOCS = {
    30: ('02', 's024'), 80: ('07', 's054 s055'), 90: ('08', 's056 s057'), 100: ('09', 's058'),
    120: ('11', 's004 s005 s006 s007'), 140: ('13', 's011 s012'), 150: ('14', 's013'), 160: ('15', 's015'),
    170: ('16', 's016 s017 s018 s019'), 180: ('17', 's020'), 210: ('20', 's025'), 220: ('21', 's026'),
    230: ('22', 's027'), 240: ('23', 's028'), 270: ('26', 's029 s030 s031'), 300: ('29', 's041'),
    301: ('T18', 's123 s124 s125 s126 s127 s128 s129 s130'), 303: ('T24', 's131 s132 s133 s134 s135 s136'),
    305: ('G1', 's075'), 306: ('G2', 's076'), 307: ('G3', 's077'), 308: ('WA0', 's139'), 320: ('R2', 's113'),
    330: ('R3', 's114 s115'), 340: ('ch5 start', 's116 s117'), 380: ('FISH', 's073'), 1000: ('D-1', 's068 s069'),
    1040: ('MERO1', 's097'), 1050: ('MERO2', 's097'), 1060: ('S-1', 's122'), 1070: ('K-1', 's088'),
    1080: ('F-1', 's074'), 1090: ('N-1', 's109'), 1100: ('L-1', 's090 s092 s093'), 1130: ('B-1', 's059 s060 s061'),
    1160: ('I-1', 's083'), 1250: ('R-1', 's118 s119'), 1270: ('C-1', 's064'), 1280: ('M-1', 's098 s099'),
    1350: ('G-1', 's078'), 1490: ('SEA', 's121'), 3350: ('NAK000', 's105 s106 s107'), 3480: ('NDE000', 's108'),
    3630: ('ch3 start', 's042 s044'),
    # 2026-12-15 RAM scan (warp.lua DUMP + ramscenes.py, work/debug/scan/<loc>); 30xx-35xx = interiors, parent map
    # from exits.py: 3030/3060/3070 of 80 (Dandelion Town), 3110-3160 of 270, 3260-3350 of 230 (Tulip Village)
    1123: ('L-1 stage', 's090 s092 s093'), 1124: ('L-1 control room', 's090 s092 s093'), 3000: ('in', 's008 s009 s010'), 3030: ('in 80', 's054 s055'),
    3060: ('in 80', 's052 s053'), 3070: ('in 80 inn', 's000 s001 s023'), 3110: ('in 270', 's001 s021 s022 s023'),
    3120: ('in 270 shop', 's032 s033 s034'), 3180: ('in', 's004 s005 s006 s007'), 3190: ('in', 's048 s049 s050 s051'),
    3260: ('in 230', 's016 s017 s018 s019'), 3330: ('in 230 inn', 's001 s023'), 3370: ('in', 's134 s135 s136'),
    3380: ('in', 's123 s124 s125 s126 s127 s128'), 3390: ('in', 's123 s128 s129 s130'),
    3490: ('in', 's110 s111 s112'), 3510: ('in', 's116 s117'), 3530: ('in', 's114 s115'), 3570: ('in', 's087'),
}
SCENE_LOC = {}
for loc, (label, ss) in LOCS.items():
    for s in ss.split(): SCENE_LOC.setdefault(s, []).append(f'{loc} {label}')


def u32(o): return struct.unpack_from('<I', DAT, o)[0]


def cond(o):
    w = lambda i: struct.unpack_from('<H', DAT, o + 2 * i)[0]
    out, i = [], 0
    while w(i) and i < 40:
        op = w(i)
        if op not in NARGS: out.append('raw ' + ' '.join(f'{w(j):x}' for j in range(i, i + 8))); break
        a = [w(i + 1 + k) for k in range(NARGS[op])]
        out.append({1: lambda: f'F{a[0]:x}', 2: lambda: f'!F{a[0]:x}', 3: lambda: f'x{a[0]}..{a[1]}',
                     4: lambda: f'z{a[0]}..{a[1]}', 5: lambda: f'box x{a[0]}..{a[1]} z{a[2]}..{a[3]}',
                     8: lambda: f'party{a[0]}', 9: lambda: f'!party{a[0]}', 0xA: lambda: f'lv(member{a[0]})>={a[1]}',
                     0xD: lambda: 'entry', 0x1D: lambda: 'op1d'}[op]())
        i += 1 + NARGS[op]
    return ' '.join(out)


def script(o, end):
    sets, clears, msgs, room = [], [], [], []
    while o < end:
        op = DAT[o]
        if op == 0xF or op >= len(COUNT): break
        if op == 5: sets.append(f'{struct.unpack_from("<H", DAT, o + 1)[0]:x}')
        if op == 6: clears.append(f'{struct.unpack_from("<H", DAT, o + 1)[0]:x}')
        if op == 1: msgs.append(DAT[o + 2])
        if op == 0x13: room.append(DAT[o + 1])
        o += 1 + COUNT[op]
    return sets, clears, msgs, room


def main():
    rows = ['scene\tlocs (loc label)\tevent\ttrigger\tsets flags\tclears\n']
    for f in sorted(glob.glob(os.path.join(ROOT, 'script/ja/s[0-9]*.txt'))):
        s = os.path.basename(f)[:4]
        B = int(re.search(r'@([0-9a-f]+)\+', open(f, encoding='utf-8').read()).group(1), 16)
        hdr = B + u32(B)
        ev = u32(hdr + 0xC)
        locs = ', '.join(SCENE_LOC.get(s, ['?']))
        if not ev:
            rows.append(f'{s}\t{locs}\t-\tNPC/object talk only\t\t\n'); continue
        e, i = B + ev, 0
        while u32(e) and i < 64:
            c, sc, _ = struct.unpack_from('<3I', DAT, e)
            nxt = u32(e + 12 + 4) if u32(e + 12) else 0x1000
            st, cl, ms, _ = script(B + sc, B + max(nxt, sc + 1) if nxt > sc else B + sc + 0x400)
            rows.append(f'{s}\t{locs}\t{i}\t{cond(B + c)}\t{" ".join(st)}\t{" ".join(cl)}\n')
            e += 12; i += 1
    open(os.path.join(ROOT, 'tools/debug/scenes.tsv'), 'w').writelines(rows)
    print(len(rows) - 1, 'rows')


if __name__ == '__main__':
    main()
