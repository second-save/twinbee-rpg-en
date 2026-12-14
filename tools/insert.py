"""Insert English scene messages (script/en/sNNN.txt, same blocks as script/ja) into DATA.DAT, in place.
Per raw piece (tools/groups.py): every message span of its scenes is freed, new messages are placed first-fit in
those spans, then in the piece tail; message-table slots are repointed (B-relative). A piece that outgrows its
sectors (cap 52 = the 0x1A000 load buffer) gets its whole group chain copied to the end of DATA.DAT (blank
padding after it, psxdisc grows the file), with the previous piece's s16[4] and every EXE entry of that LBA updated.
English text: {hex} commands as in script/ja, '\\n' = A0, plain text via eng.encode; {1400=Name} keeps the insert.
A message with no English keeps its Japanese bytes.
insert(dat, exe, marker=False) edits both bytearrays; marker=True replaces every message by its [sNNN mMMM] id.
usage: insert.py [--marker]   -> dry run: placement stats, growth, overflows"""
import os, sys, re, glob, struct
sys.path.insert(0, os.path.dirname(__file__))
import scenes, script, groups, eng

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE_BASE = 0x800E1200 - 0x800
CAP_SECTORS = 52
HDR = re.compile(r'### (s\d{3}) (m\d{3}) @([0-9a-f]+)\+([0-9a-f]+)\n')


def a4(x): return (x + 3) & ~3


def load_blocks(lang):
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, f'script/{lang}/s*.txt'))):
        parts = HDR.split(open(f, encoding='utf-8').read())
        for i in range(1, len(parts), 5):
            sid, mid, base, off, text = parts[i:i + 5]
            out[(int(base, 16), int(off, 16))] = (f'{sid} {mid}', text[:-1] if text.endswith('\n') else text)
    return out


QUIET = ('{03}', '{23', '{62', '{63', '{70', '{84')  # commands that draw nothing (03 flag, colour, face, voice, wait)


VAR = ('{c1}', '{1400}', '{1418}', '{143b}', '{143c}')    # inserts whose cell parity is only known at runtime


def en_bytes(text, quiet=QUIET, tail='line'):
    """Dialogue text -> bytes. An odd run leaves a blank half cell; when the next run on the same row follows
    only colour commands ({23xx}), it starts with a single-letter code that fills that half (the writer's S
    path), or drops its leading space (the blank half is the space): no double gap around highlighted names.
    After a VAR insert (hero name, dot strings: their parity is runtime), letters are single codes, which adapt
    to any parity: to the end of the row (tail='line'), or up to the first space (tail='word', shorter)."""
    out, half, var = bytearray(), False, False
    for part in re.split(r'(\{[0-9a-f]+\}|\n)', re.sub(r'\{([0-9a-f]+)=[^}]*\}', r'{\1}', text)):
        if not part: continue
        if part == '\n': out += b'\xa0'; half = var = False
        elif part.startswith('{'):
            # icons take a whole cell: after an odd run ending in a space, the space + blank half = a 16-px gap;
            # drop that space (the icon's own margin is the gap). Even runs before icons read best (lint).
            if part.startswith('{02') and half and out[-2:] == eng.encode(' '): del out[-2:]
            out += bytes.fromhex(part[1:-1])
            if part in VAR: var = True
            elif not part.startswith(quiet): half = var = False
        elif var:
            n = len(part) if tail == 'line' else part.find(' ') + 1 or len(part)
            out += b''.join(eng.encode(c) for c in part[:n]); half = False
            if n < len(part):
                var = False; out += eng.encode(part[n:]); half = len(part[n:]) % 2 == 1
        else:
            if half and part[0] == ' ': part = part[1:]
            elif half: out += eng.encode(part[0]); part = part[1:]          # 1 letter -> single code
            if part: out += eng.encode(part); half = len(part) % 2 == 1
            else: half = False
    return bytes(out) + b'\x00'


def en_fit(text, cap):
    """en_bytes, else shorter variants for a fixed slot: single letters only to the first space, then colour-only."""
    for kw in ({}, {'tail': 'word'}, {'tail': 'word', 'quiet': ('{23',)}):
        b = en_bytes(text, **kw)
        if len(b) <= cap: return b
    return b


assert en_bytes('ab{2301}cd') == script.from_text('ab{2301}cd', eng.encode)
assert en_bytes('abc{2301} d') == script.from_text('abc{2301}d', eng.encode)
assert en_bytes('ab {0200}') == en_bytes('ab{0200}')
assert en_bytes('“{03}ab') == eng.encode('“') + b'\3' + eng.encode('a') + eng.encode('b') + b'\0'   # 'a' fills the half


def tag(label): return '#' + label.replace(' ', '')     # 's050 m003' -> '#s050m003'


def marker_bytes(label, toks):
    """Original commands, text runs dropped, the id written where the first text run was."""
    out, done = bytearray(), False
    for k, v in toks:
        if k == 'end': break
        if k == 'ch' or v in (b'\xd8', b'\xd9'):
            if not done: out += eng.encode(tag(label)); done = True
            continue
        out += v
    if not done: out = eng.encode(tag(label)) + out
    return bytes(out) + b'\0'


# insert strings 01..3c and their area; 0x8017E268..7F = window CLUT pairs + text-speed table (zeroed = no typing)
NAME_TAB, NAME_AREA = 0x8017E280, (0x8017DFBC, 0x8017E268)


def insert_names(exe, log=print):
    """script/en/names.tsv -> pair-encoded strings packed into the original string area, table repointed."""
    p = os.path.join(ROOT, 'script/en/names.tsv')
    if not os.path.exists(p): return
    rows = [l.rstrip('\n').split('\t') for l in open(p, encoding='utf-8') if l.strip()]
    pos, end = NAME_AREA
    exe[pos - EXE_BASE:end - EXE_BASE] = b'\0' * (end - pos)
    for k, text in rows:
        # odd names: pad to a full pair; a trailing single-letter code is dropped on a fresh page ("TwinBe")
        if set(text) == {'.'}: b = b''.join(eng.encode(c) for c in text) + b'\0'   # dots: single letters (fill a pending half after a quote)
        else: b = eng.encode(text + ' ' * (len(text) % 2)) + b'\0'
        assert pos + len(b) <= end, f'insert strings overflow the area at {k}'
        exe[pos - EXE_BASE:pos - EXE_BASE + len(b)] = b
        struct.pack_into('<I', exe, NAME_TAB + int(k, 16) * 4 - EXE_BASE, pos)
        pos = a4(pos + len(b))
    log(f'insert strings: {len(rows)}, {pos - NAME_AREA[0]} of {end - NAME_AREA[0]} bytes')


def insert(dat, exe, marker=False, log=print):
    insert_names(exe, log)
    orig = bytes(dat)
    sc = scenes.find_scenes(orig)
    gs = groups.groups(bytes(exe), orig)
    ja, en = load_blocks('ja'), ({} if marker else load_blocks('en'))
    raw = {}                                          # raw piece offset -> (sectors, [group indices])
    for gi, g in enumerate(gs):
        for o, n, r in g['pieces']:
            if r: raw.setdefault(o, [n, []])[1].append(gi)
    stats = {'en': 0, 'ja': 0, 'moved': 0, 'grown_sectors': 0}
    appended = len(orig) // 2048                     # next free DATA sector
    for s in sc:                                      # scenes outside any known raw piece: fixed size
        if not any(o <= s['base'] < o + n * 2048 for o, (n, _) in raw.items()):
            rp = groups.raw_piece_covering(orig, s['base'])
            assert rp, f"scene {s['base']:#x}: no raw piece found"
            raw.setdefault(rp[0], [rp[1], []])
    for P, (n, gis) in sorted(raw.items()):
        inside = [s for s in sc if P <= s['base'] < P + n * 2048]
        msgs, lo = {}, {}                             # abs offset -> (end, new bytes); lowest allowed address
        for s in inside:
            B = s['base']
            for v in {v for _, v in s['slots']}:
                a = B + v
                lo[a] = max(lo.get(a, 0), B)          # B-relative offsets must stay positive
                if a in msgs: continue
                try: toks, end = script.tokens(orig, a)
                except script.BadOp: continue     # not text after all (1 case): leave it alone
                label, _ = ja.get((B, v), ('?', None))
                if marker: new = marker_bytes(label, toks); stats['en'] += 1
                elif (B, v) in en: new = en_bytes(en[(B, v)][1]); stats['en'] += 1
                else: new = orig[a:end]; stats['ja'] += 1
                msgs[a] = (end, new)
        if not msgs: continue
        spans = []
        for a in sorted(msgs):
            e = a4(msgs[a][0])
            if spans and spans[-1][1] >= a: spans[-1][1] = max(spans[-1][1], e)
            else: spans.append([a, e])
        piece_end = P + n * 2048
        last_nz = len(orig[P:piece_end].rstrip(b'\0'))
        tail = a4(P + last_nz) + 16
        if tail <= spans[-1][1]: tail = spans[-1][1]
        cap = P + (CAP_SECTORS * 2048 if gis else n * 2048)
        buf = bytearray(orig[P:P + CAP_SECTORS * 2048] if gis else orig[P:piece_end])
        buf += b'\0' * (cap - P - len(buf))
        buf[piece_end - P:] = b'\0' * (cap - piece_end)       # past the piece: not ours on disc
        for a, e in spans: buf[a - P:e - P] = b'\0' * (e - a)
        free = [list(x) for x in spans] + [[tail, cap]]
        newabs = {}
        for a in sorted(msgs, key=lambda a: -len(msgs[a][1])):  # biggest first packs better
            need = a4(len(msgs[a][1]))
            for f in free:
                if f[1] - f[0] >= need and f[0] >= lo[a]:
                    newabs[a] = f[0]; buf[f[0] - P:f[0] - P + len(msgs[a][1])] = msgs[a][1]; f[0] += need; break
            else:
                raise SystemExit(f'piece {P:#x}: text does not fit (cap {(cap - P) // 2048} sectors)')
        for s in inside:
            for slot, v in s['slots']:
                if s['base'] + v in newabs:
                    struct.pack_into('<I', buf, slot - P, newabs[s['base'] + v] - s['base'])
        used = max([P + n * 2048] + [newabs[a] + len(msgs[a][1]) for a in newabs]) - P
        n2 = -(-used // 2048)
        if n2 <= n:
            dat[P:piece_end] = buf[:n * 2048]
            continue
        stats['moved'] += 1; stats['grown_sectors'] += n2 - n
        assert gis, f'piece {P:#x} must grow {n}->{n2} sectors but no group loads it'
        log(f'  piece {P:#x}: {n} -> {n2} sectors, groups {[hex(gs[g]["lba"]) for g in gis]}')
        for gi in {gs[gi]['lba']: gi for gi in gis}.values():   # one copy per chain (EXE entries share LBAs)
            g = gs[gi]; new_lba = 502 + appended
            for k, (o, pn, r) in enumerate(g['pieces']):
                if r: chunk = bytes(buf[:n2 * 2048])
                else:
                    chunk = bytearray(orig[o:o + pn * 2048])
                    if k + 1 < len(g['pieces']) and g['pieces'][k + 1][2]:
                        struct.pack_into('<h', chunk, 8, -n2)
                dat[appended * 2048:appended * 2048] = b''  # no-op, keeps intent obvious
                if len(dat) < appended * 2048: dat += b'\0' * (appended * 2048 - len(dat))
                dat[appended * 2048:appended * 2048 + len(chunk)] = chunk
                appended += len(chunk) // 2048
            for o in range(0, len(exe) - 12, 4):     # every EXE entry pointing at the old chain
                size, lba = struct.unpack_from('<II', exe, o)
                if lba == g['lba'] and size == g['pieces'][0][1] * 2048:
                    struct.pack_into('<I', exe, o + 4, new_lba)
    stats['data_sectors'] = len(dat) // 2048
    log(f"messages: {stats['en']} new, {stats['ja']} kept Japanese; pieces moved {stats['moved']} "
        f"(+{stats['grown_sectors']} sectors), DATA.DAT {stats['data_sectors']} sectors "
        f"(+{stats['data_sectors'] - len(orig) // 2048} of 2271 free)")
    assert stats['data_sectors'] - len(orig) // 2048 <= 2271, 'DATA.DAT outgrew the blank padding'
    return stats


if __name__ == '__main__':
    from psxdisc import Disc
    d = Disc(os.path.join(ROOT, 'rom/twinbee.bin'))
    insert(bytearray(d.read('/DATA.DAT')), bytearray(d.read('/SLPM_860.77')), marker='--marker' in sys.argv)
