"""Fixed-slot strings outside the scene scripts (menus, items, battle, overlays): replaced in place.
  fixed.py extract  -> script/ja/fixed.tsv   (file, offset, capacity, Japanese)
  apply(dat, exe)   <- script/en/fixed.tsv   (same columns + English; empty English = keep Japanese)
A string starts after a 00 terminator and is parsed with the text VM tokenizer; its capacity runs to the next
4-byte boundary after its terminator (the pools are word-aligned), so English must fit in place.
Newline A0 is written '\\n' in the TSV."""
import os, sys, csv, re
sys.path.insert(0, os.path.dirname(__file__))
import script, textscan, insert, cache
from extract import msg_text, text_bytes, ja_enc
from textscan import JP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = {'DATA.DAT': 'work/orig/DATA.DAT', 'SLPM_860.77': 'work/orig/SLPM_860.77'}
EXE_BASE = 0x800E1200 - 0x800
NAMES = (0x8017DFBC - EXE_BASE, 0x8017E280 - EXE_BASE)     # insert-name pool: tools/insert.py insert_names
MENU_OK = {0x01, 0x02, 0x10, 0xA0} | set(range(0xB0, 0xD0))  # commands seen in menu strings


def a4(x): return (x + 3) & ~3


def start_of(d, o):
    s = o
    while s >= 2 and d[s - 1] != 0 and (d[s - 2] >= 0xE0 or d[s - 2] == 0x02 and d[s - 1] < 0x20):
        s -= 2                                                        # earlier characters, icons (02 xx)
    return s


def parse(d, s):
    """-> (kind, tokens, end) for a clean menu-style string at s, else None. kind 'z': word-aligned after a 00;
    'n': one count byte (= its number of characters) at the aligned slot before it."""
    if s < 2: return None
    try: toks, end = script.tokens(d, s, limit=512)
    except script.BadOp: return None
    nch = sum(k == 'ch' for k, _ in toks)
    if not nch or any(k == 'cmd' and v[0] not in MENU_OK for k, v in toks): return None
    if s % 4 == 0 and d[s - 1] == 0: return 'z', toks, end
    if s % 4 == 1 and d[s - 1] == nch and d[s - 2] == 0: return 'n', toks, end
    return None


def extract():
    rows, seen = [], set()
    for name, path in FILES.items():
        d = open(os.path.join(ROOT, path), 'rb').read()
        cov = textscan.covered_ranges(d) if name == 'DATA.DAT' else []
        for o, _ in textscan.runs(d, 2):
            if name != 'DATA.DAT' and NAMES[0] <= o < NAMES[1]: continue
            if any(a <= o < b for a, b in cov): continue
            s = start_of(d, o)
            if (name, s) in seen: continue
            p = parse(d, s)
            if not p: continue
            seen.add((name, s))
            kind, toks, end = p
            txt = msg_text(toks)
            odd = len(re.findall(r'\{[ef][0-9a-f]{3}\}', txt)); plain = len(JP.findall(txt))
            if plain < 2 or plain < 0.7 * (plain + odd): continue      # graphics/code bytes that parse
            rows.append((name, s, kind, a4(end) - s, txt.replace('\n', '\\n')))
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
    Column 7 'd' = drawn by the dialogue writer (pair codes); default = font-cell renderers (glyph cache).
    Raises if a string doesn't fit or the Japanese bytes moved."""
    out = []
    for row in load('en'):
        if len(row) < 6 or not row[5].strip(): continue
        name, off, kind, cap, ja, en = row[0], int(row[1], 16), row[2], int(row[3]), row[4], row[5]
        b = bufs[name]
        orig = text_bytes(ja.replace('\\n', '\n'), ja_enc)
        assert b[off:off + len(orig)] == orig, (name, hex(off), ja)
        if row[6:7] == ['d']: new = insert.en_bytes(en.replace('\\n', '\n'))
        else: new = script.from_text(en.replace('\\n', '\n'), cache.encode)
        assert len(new) <= cap, f'{name} {off:#x}: "{en}" needs {len(new)} bytes, room {cap}'
        if kind == 'n':                                   # count byte = cells drawn
            toks, _ = script.tokens(new, 0)
            lead = bytes((sum(k == 'ch' for k, _ in toks),))
        else: lead = b'\0'
        out.append((name, off - 1, lead + new + b'\0' * (cap - len(new))))
    return out


def apply(dat, exe, log=print):
    bufs = {'DATA.DAT': dat, 'SLPM_860.77': exe}
    c = cache.Cache()
    es = edits(bufs, c)
    for name, s, new in es: bufs[name][s:s + len(new)] = new
    c.pack(dat)
    log(f'fixed strings: {len(es)} in place; glyph cache {len(c.cells)} of {len(c.free)} cells')


def swapfile(path):
    """Pairs for tools/lua/swap.lua: original slot bytes -> English slot bytes (test without a cold boot;
    glyph-cache strings still need a cold boot for the font)."""
    bufs = {k: bytearray(open(os.path.join(ROOT, p), 'rb').read()) for k, p in FILES.items()}
    with open(path, 'w') as f:
        for name, s, new in edits(bufs, cache.Cache()): f.write(f'{bufs[name][s:s + len(new)].hex()} {new.hex()}\n')
    print('swap pairs ->', path)


if __name__ == '__main__':
    if sys.argv[1:] == ['extract']: extract()
    elif sys.argv[1:2] == ['swapfile']: swapfile(sys.argv[2])
    else: print(__doc__)
