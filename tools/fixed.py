"""Fixed-slot strings outside the scene scripts (menus, items, battle, overlays): replaced in place.
  fixed.py extract  -> script/ja/fixed.tsv   (file, offset, capacity, Japanese)
  apply(dat, exe)   <- script/en/fixed.tsv   (same columns + English; empty English = keep Japanese)
A string starts after a 00 terminator and is parsed with the text VM tokenizer; its capacity runs to the next
4-byte boundary after its terminator (the pools are word-aligned), so English must fit in place.
Newline A0 is written '\\n' in the TSV."""
import os, sys, csv, re, hashlib, struct
sys.path.insert(0, os.path.dirname(__file__))
import script, textscan, insert, cache, blobs, lz
from extract import msg_text, text_bytes, ja_enc
from textscan import JP, TBL

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {'DATA.DAT': 'work/orig/DATA.DAT', 'SLPM_860.77': 'work/orig/SLPM_860.77'}
EXE_BASE = 0x800E1200 - 0x800
NAMES = (0x8017DFBC - EXE_BASE, 0x8017E268 - EXE_BASE)     # insert-name pool: tools/insert.py insert_names
MENU_OK = {0x01, 0x02, 0x10, 0xA0} | set(range(0xB0, 0xD0))  # commands seen in menu strings


def a4(x): return (x + 3) & ~3


def start_of(d, o):
    s = o
    while s >= 3 and (d[s - 2] >= 0xE0 and d[s - 1] != 0 or
                      d[s - 2] == 0x02 and d[s - 1] < 0x20 and d[s - 3] < 0xE0):   # not the 2nd byte of 'ff 02'
        s -= 2                                                        # earlier characters, icons (02 xx)
    return s


def parse(d, s):
    """-> (kind, tokens, end) for a clean menu-style string at s, else None. kind 'z': word-aligned after a 00;
    'n': one count byte (= its number of characters) at the aligned slot before it."""
    if s < 2: return None
    try: toks, end = script.tokens(d, s, limit=512)
    except script.BadOp: return None
    nch = sum(k == 'ch' for k, _ in toks)
    if not nch: return None
    if any(k == 'cmd' and v[0] not in MENU_OK for k, v in toks):     # VM message embedded in overlay code
        if toks[0] == ('cmd', b'\x19') and s % 4 == 0 and d[s - 1] == 0: return 'v', toks, end
        return None
    if s % 4 == 0 and d[s - 1] == 0: return 'z', toks, end
    if s % 4 == 1 and d[s - 1] == nch and d[s - 2] == 0: return 'n', toks, end
    return None


def strings(name, d, skip=lambda o: False):
    """-> [(name, start, kind, capacity, text)] for the menu-style strings in d."""
    rows, seen = [], set()
    for o, _ in textscan.runs(d, 2):
        if skip(o): continue
        s = start_of(d, o)
        if s in seen: continue
        p = parse(d, s)
        if not p:                                   # VM message: aligned {19} after a 00, up to 96 bytes back
            for t in range(o & ~3, max(0, o - 96), -4):
                if d[t] == 0x19 and d[t - 1] == 0:
                    q = parse(d, t)
                    if q and q[0] == 'v' and q[2] > o: s, p = t, q
                    break
            if not p or s in seen: continue
        seen.add(s)
        kind, toks, end = p
        txt = msg_text(toks)
        odd = len(re.findall(r'\{[ef][0-9a-f]{3}\}', txt)); plain = len(JP.findall(txt))
        icon = any(k == 'cmd' and v[0] == 0x02 for k, v in toks)      # button icon: real UI text
        chars = [TBL.get(v[0] << 8 | v[1]) for k, v in toks if k == 'ch']
        kana = all(chars) and any(re.match(r'[ぁ-ゖァ-ヺ]', c) for c in chars)   # noise rarely has kana
        if not icon and not kana and (plain < 2 or plain < 0.7 * (plain + odd)): continue   # code/graphics bytes
        rows.append((name, s, kind, a4(end) - s, txt.replace('\n', '\\n')))
    return rows


def blob_contents(d):
    """-> {'LZ:hash': (unpacked bytes, [(offset, packed size, room)])} for the LZ blobs of DATA.DAT."""
    out = {}
    for o, us, cs, room in blobs.find(d):
        u, _ = lz.decompress(d[o:o + 16 + cs + 4])
        out.setdefault('LZ:' + hashlib.sha1(u).hexdigest()[:10], (u, []))[1].append((o, cs, room))
    return out


def extract():
    rows = []
    for name, path in FILES.items():
        d = open(os.path.join(ROOT, path), 'rb').read()
        if name == 'DATA.DAT':
            cov = textscan.covered_ranges(d)
            rows += strings(name, d, lambda o: any(a <= o < b for a, b in cov))
            for key, (u, where) in blob_contents(d).items(): rows += strings(key, u)
        else: rows += strings(name, d, lambda o: NAMES[0] <= o < NAMES[1])
    out = os.path.join(ROOT, 'script/ja/fixed.tsv')
    with open(out, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        for r in rows: w.writerow((r[0], f'{r[1]:#x}', r[2], r[3], r[4]))
    print(len(rows), 'strings ->', out)


def load(lang):
    p = os.path.join(ROOT, f'script/{lang}/fixed.tsv')
    if not os.path.exists(p): return []
    return list(csv.reader(open(p, encoding='utf-8'), delimiter='\t'))


def edits(bufs, cache):
    """-> [(file, start, new bytes)] for every English row, from count byte (or the 00 before) to the slot end.
    Column 7 'd' = drawn by the dialogue writer (pair codes); default = pair codes for 'v', glyph cache otherwise.
    Raises if a string doesn't fit or the Japanese bytes moved."""
    out = []
    for row in load('en'):
        if len(row) < 6 or not row[5].strip(): continue
        name, off, kind, cap, ja, en = row[0], int(row[1], 16), row[2], int(row[3]), row[4], row[5]
        b = bufs[name]
        orig = text_bytes(ja.replace('\\n', '\n'), ja_enc)
        assert b[off:off + len(orig)] == orig, (name, hex(off), ja)
        if kind == 'v' or row[6:7] == ['d']: new = insert.en_fit(en.replace('\\n', '\n'), cap)
        else: new = script.from_text(en.replace('\\n', '\n'), cache.encode)
        assert len(new) <= cap, f'{name} {off:#x}: "{en}" needs {len(new)} bytes, room {cap}'
        if kind == 'n':                                   # count byte = cells drawn
            toks, _ = script.tokens(new, 0)
            lead = bytes((sum(k == 'ch' for k, _ in toks),))
        else: lead = bytes(b[off - 1:off])                # 00, or the tail of a pointer right before a 'v' menu
        out.append((name, off - 1, lead + new + b'\0' * (cap - len(new))))
    return out


class _Bufs(dict):
    """File buffers; 'LZ:hash' keys unpack that blob content on first use."""
    def __init__(self, dat, exe):
        super().__init__({'DATA.DAT': dat, 'SLPM_860.77': exe})
        self.dat, self.lz = dat, None

    def __missing__(self, key):
        if self.lz is None: self.lz = blob_contents(bytes(self.dat))
        self[key] = bytearray(self.lz[key][0])
        return self[key]


def apply(dat, exe, log=print):
    bufs = _Bufs(dat, exe)
    c = cache.Cache()
    es = edits(bufs, c)
    for name, s, new in es: bufs[name][s:s + len(new)] = new
    nblob = 0
    for key in [k for k in bufs if k.startswith('LZ:')]:
        packed = lz.compress(bytes(bufs[key]))
        for o, cs, room in bufs.lz[key][1]:
            assert len(packed) <= room, f'{key} at {o:#x}: packed {len(packed)} > room {room}'
            dat[o:o + room] = packed + b'\0' * (room - len(packed))
            nblob += 1
    c.pack(dat)
    log(f'fixed strings: {len(es)} in place, {nblob} LZ blobs re-packed; glyph cache {len(c.cells)} of {len(c.free)} cells')
    return c


def exe_blobs(exe):
    """-> [(EXE offset, room, unpacked)] for the LZ overlays in the EXE (room: up to the next nonzero byte)."""
    out = []
    for o in range(0, len(exe) - 16, 4):
        if exe[o:o + 8] != b'\0' * 8: continue
        us, cs = struct.unpack_from('<II', exe, o + 8)
        if not (64 <= us <= 0x40000 and 32 <= cs < us and o + 16 + cs <= len(exe)): continue
        try: u, end = lz.decompress(bytes(exe[o:o + 16 + cs + 4]))
        except (IndexError, struct.error): continue
        if len(u) != us: continue
        e = o + 16 + cs
        while e < len(exe) and exe[e] == 0: e += 1
        out.append((o, (e & ~3) - o, u))
    return out


def mirror(dat, exe, skip=()):
    """EXE LZ overlays (shop 0x55768, ...) have raw copies in DATA.DAT that the game never loads but fixed.tsv /
    small.tsv rows translate: re-pack each changed raw copy into its EXE blob. skip = blobs another step owns."""
    orig = open(os.path.join(ROOT, FILES['DATA.DAT']), 'rb').read()
    n = 0
    for o, room, u in exe_blobs(exe):
        r = orig.find(u)
        if o in skip or r < 0 or dat[r:r + len(u)] == u: continue
        p = lz.compress(bytes(dat[r:r + len(u)]))
        assert len(p) <= room, f'EXE blob {o:#x} (DATA copy {r:#x}): packed {len(p)} > room {room}'
        exe[o:o + room] = p + b'\0' * (room - len(p)); n += 1
    print(f'EXE overlays re-packed from their DATA copies: {n}')


def swapfile(path):
    """Pairs for tools/lua/swap.lua: original slot bytes -> English slot bytes (test without a cold boot;
    glyph-cache strings still need a cold boot for the font; blob rows are skipped)."""
    bufs = _Bufs(*(bytearray(open(os.path.join(ROOT, p), 'rb').read()) for p in FILES.values()))
    with open(path, 'w') as f:
        for name, s, new in edits(bufs, cache.Cache()):
            if not name.startswith('LZ:'): f.write(f'{bufs[name][s:s + len(new)].hex()} {new.hex()}\n')
    print('swap pairs ->', path)


UNIQUE = os.path.join(ROOT, 'script/en/fixed_unique.tsv')


def unique():
    """script/en/fixed_unique.tsv: one row per distinct Japanese string: id, copies, max letters, ja, en
    (en pre-filled from fixed.tsv). Max letters = smallest slot of its copies minus the terminator."""
    by = {}
    for r in load('en'):
        e = by.setdefault(r[4], [0, 10 ** 6, ''])
        e[0] += 1; e[1] = min(e[1], int(r[3]) - 1); e[2] = e[2] or (r[5] if len(r) > 5 else '')
    with open(UNIQUE, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        for i, (ja, (n, room, en)) in enumerate(by.items()): w.writerow((f'u{i:04d}', n, room, ja, en))
    print(len(by), 'unique ->', UNIQUE)


def merge():
    """Copy English from fixed_unique.tsv into every row of fixed.tsv with the same Japanese."""
    en = {r[3]: r[4] for r in csv.reader(open(UNIQUE, encoding='utf-8'), delimiter='\t') if len(r) > 4}
    rows = load('en')
    with open(os.path.join(ROOT, 'script/en/fixed.tsv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n')
        for r in rows:
            r = (r + [''])[:6] + r[6:]
            if en.get(r[4]): r[5] = en[r[4]]
            w.writerow(r)
    print('merged', sum(1 for v in en.values() if v), 'translations')


def check():
    """Encode every English row (as the build does) and report the ones that don't fit; exit 1 if any."""
    bad = 0
    for r in load('en'):
        if len(r) < 6 or not r[5].strip(): continue
        try:
            t = r[5].replace('\\n', '\n')
            n = len(insert.en_fit(t, int(r[3])) if r[2] == 'v' or r[6:7] == ['d'] else script.from_text(t, cache.Cache().encode))
            if n > int(r[3]): bad += 1; print(f'{r[0]} {r[1]}: {n} bytes > {r[3]}: {r[5]}')
            if r[2] == 'v':
                for e in vm_errors(r[4], r[5]): bad += 1; print(f'{r[0]} {r[1]}: {e}')
        except (AssertionError, KeyError, ValueError) as e:
            bad += 1; print(f'{r[0]} {r[1]}: {e}')
    print('fixed check:', bad, 'problems')
    return bad


def hazards():
    """Untranslated text in the original files that uses a font cell the glyph cache now overwrites
    (would show letter pairs instead of kanji). A run = >= 1 F char, after a 00 / 02xx / count byte, ending in 00."""
    c = cache.Cache()
    dat, exe = (bytearray(open(os.path.join(ROOT, p), 'rb').read()) for p in FILES.values())
    bufs = _Bufs(dat, exe)
    written = {}
    for name, s, new in edits(bufs, c): written.setdefault(name, []).append((s, s + len(new)))
    used = {cache.cell_uv(code) for code in c.cells.values()}
    out = 0
    for name, d in (('DATA.DAT', bytes(dat)), ('SLPM_860.77', bytes(exe))):
        cov = textscan.covered_ranges(d) if name == 'DATA.DAT' else []
        spans = sorted(written.get(name, []) + cov)
        i, n = 0, len(d)
        while i < n - 1:
            if d[i] < 0xF0: i += 1; continue
            j, hit = i, False
            while j < n - 1 and d[j] >= 0xF0:
                if (d[j + 1] < 0xA0 and cache.cell_uv(d[j] << 8 | d[j + 1]) in used): hit = True
                j += 2
            ok_end = j < n and d[j] == 0 and j - i >= 4                  # >= 2 characters
            aligned = i % 4 == 0 and d[i - 1] == 0 or i % 4 == 2 and d[i - 2] == 0x02 and d[i - 3] == 0
            chars = [TBL.get(d[k] << 8 | d[k + 1]) for k in range(i, j, 2)]
            texty = all(chars) and any(re.match(r'[ぁ-ゖァ-ヺ]', ch) for ch in chars)   # noise rarely has kana
            if hit and ok_end and aligned and texty and not any(a <= i < b for a, b in spans):
                out += 1
                if out <= 40: print(name, hex(i), d[i:j].hex())
            i = j + 1
    print('hazards:', out)
    return out


def vm_errors(ja, en):
    """Box rules of tools/lint.py for an embedded VM message (ja/en as in the TSV)."""
    import lint
    ja, en = ja.replace('\\n', '\n'), en.replace('\\n', '\n')
    pages, st, badc = lint.parse(en, True)
    errs = lint.page_errors(pages)
    if badc: errs.append(f'not in the font: {"".join(sorted(badc))}')
    jst = lint.parse(ja, False)[1]
    if st != jst: errs.append(f'commands differ: {st} vs {jst}')
    return errs


def fxcheck(path):
    """Check a translator batch (id, copies, max, ja, en): English fits max bytes and uses the alphabet."""
    bad = 0
    for r in csv.reader(open(path, encoding='utf-8'), delimiter='\t'):
        if len(r) < 5 or not r[4].strip(): continue
        try:
            if r[3].startswith('{19}'):                       # VM message: dialogue writer, box rules
                for e in vm_errors(r[3], r[4]): bad += 1; print(f'{r[0]}: {e}')
                n = len(insert.en_bytes(r[4].replace('\\n', '\n'))) - 1
            else:
                n = len(script.from_text(r[4].replace('\\n', '\n'), cache.Cache().encode)) - 1
                if r[3].count('\\n') != r[4].count('\\n'): bad += 1; print(f'{r[0]}: line count differs: {r[4]}')
            if n > int(r[2]): bad += 1; print(f'{r[0]}: {n} bytes > max {r[2]}: {r[4]}')
        except (AssertionError, KeyError, ValueError) as e:
            bad += 1; print(f'{r[0]}: {e}')
    print(path, bad, 'problems')
    return bad


if __name__ == '__main__':
    cmd = sys.argv[1:2]
    if cmd == ['fxcheck']: sys.exit(1 if fxcheck(sys.argv[2]) else 0)
    elif cmd == ['hazards']: sys.exit(1 if hazards() else 0)
    elif cmd == ['extract']: extract()
    elif cmd == ['swapfile']: swapfile(sys.argv[2])
    elif cmd == ['unique']: unique()
    elif cmd == ['merge']: merge()
    elif cmd == ['check']: sys.exit(1 if check() else 0)
    else: print(__doc__)
