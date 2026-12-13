"""Extract every scene message to script/ja/sNNN.txt (one file per scene file, see tools/scenes.py).
Block format:
  ### sNNN mMMM @BASE+OFF
  <text>          characters as Japanese, commands as {hex}, A0 as a line break, D8/D9 as 「 」,
                  name inserts 11/14 xx as {11xx=Name}; a character whose table entry is ambiguous stays {hex}.
Roundtrip check: re-encoding every message gives the original bytes (exit 1 otherwise).
usage: extract.py [--check]"""
import os, sys, re, struct
sys.path.insert(0, os.path.dirname(__file__))
import scenes, script

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TBL = script.load_tbl(os.path.join(ROOT, 'tools/twinbee.tbl'))
EXE_BASE = 0x800E1200 - 0x800


def build_inv():
    """char -> the code the script uses most for it (x and x^8 codes draw the same glyph)."""
    import collections
    d = open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()
    use = collections.Counter()
    for s in scenes.find_scenes(d):
        for v in {v for t in s['msgtabs'].values() for v in t}:
            try: toks, _ = script.tokens(d, s['base'] + v)
            except script.BadOp: continue
            for k, b in toks:
                if k == 'ch': use[b[0] << 8 | b[1]] += 1
    inv = {}
    for code, ch in sorted(TBL.items(), key=lambda kv: -use[kv[0]]): inv.setdefault(ch, code)
    return inv


INV = build_inv()


NAME_TAB, NAME_N = 0x8017E280, 60          # insert strings for opcodes 11/14 xx (entry 0 = player name)


def names():
    e = open(os.path.join(ROOT, 'work/orig/SLPM_860.77'), 'rb').read()
    out = {}
    for i in range(1, NAME_N):
        p = struct.unpack_from('<I', e, NAME_TAB + i * 4 - EXE_BASE)[0]
        o, s = p - EXE_BASE, []
        while e[o]:
            s.append(TBL.get(e[o] << 8 | e[o + 1], '?')); o += 2
        out[i] = ''.join(s)
    out[0] = '主人公'
    return out


NAMES = names()


def msg_text(toks):
    s = []
    for k, v in toks:
        if k == 'ch':
            code = v[0] << 8 | v[1]; ch = TBL.get(code)
            plain = ch is not None and len(ch) == 1 and ch not in '「」{}\n' and INV.get(ch) == code
            s.append(ch if plain else '{%s}' % v.hex())
        elif k == 'cmd':
            if v == b'\xa0': s.append('\n')
            elif v == b'\xd8': s.append('「')
            elif v == b'\xd9': s.append('」')
            elif v[0] in (0x11, 0x14): s.append('{%s=%s}' % (v.hex(), NAMES.get(v[1], '?')))
            else: s.append('{%s}' % v.hex())
    return ''.join(s)


def ja_enc(run):
    out = bytearray()
    for ch in run:
        if ch == '「': out.append(0xD8)
        elif ch == '」': out.append(0xD9)
        else: c = INV[ch]; out += bytes((c >> 8, c & 0xFF))
    return bytes(out)


def text_bytes(s, enc):
    s = re.sub(r'\{([0-9a-f]+)=[^}]*\}', r'{\1}', s)
    return script.from_text(s, enc)


def messages(d):
    """Yield (scene index, scene, msg index, offset, tokens, end) for every distinct message, in offset order."""
    for si, s in enumerate(scenes.find_scenes(d)):
        offs = sorted({v for t in s['msgtabs'].values() for v in t})
        for mi, v in enumerate(offs):
            try:
                toks, end = script.tokens(d, s['base'] + v)
            except script.BadOp:
                continue
            yield si, s, mi, v, toks, end


def main():
    d = open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()
    os.makedirs(os.path.join(ROOT, 'script/ja'), exist_ok=True)
    files, bad, n = {}, 0, 0
    for si, s, mi, v, toks, end in messages(d):
        t = msg_text(toks)
        if text_bytes(t, ja_enc) != d[s['base'] + v:end]:
            bad += 1; print(f'roundtrip FAIL s{si:03d} m{mi:03d}'); continue
        files.setdefault(si, []).append(f"### s{si:03d} m{mi:03d} @{s['base']:07x}+{v:04x}\n{t}\n")
        n += 1
    if '--check' not in sys.argv:
        open(os.path.join(ROOT, 'script/ja/names.tsv'), 'w', encoding='utf-8').write(
            ''.join(f'{i:02x}\t{NAMES[i]}\n' for i in range(1, NAME_N)))
        for si, blocks in files.items():
            open(os.path.join(ROOT, f'script/ja/s{si:03d}.txt'), 'w', encoding='utf-8').write('\n'.join(blocks))
    print(n, 'messages in', len(files), 'files; roundtrip failures:', bad)
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()
