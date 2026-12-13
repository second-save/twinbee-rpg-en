"""Disc groups: EXE entries [u32 size][u32 LBA][u32 extra] whose first piece header agrees (docs/re/text.md §Scenes).
Piece header: s16[0] = own sectors, u32[1] = bytes, s16[4] = next piece sectors (<0: next is the last, raw piece
of -n sectors), s16[5] = type. Pieces are contiguous on disc.
groups(exe, dat) -> list of dict(entry=EXE file offset, lba, pieces=[(dat offset, sectors, raw)])
usage: groups.py  -> summary + scene-to-piece map check"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_LBA, DATA_SECTORS = 502, 12227


def chain(dat, sec):
    pieces = []
    for _ in range(64):
        o = sec * 2048
        if o + 16 > len(dat): return None
        own, nxt = struct.unpack_from('<h', dat, o)[0], struct.unpack_from('<h', dat, o + 8)[0]
        if own <= 0 or own > 64: return None
        pieces.append((o, own, False)); sec += own
        if nxt == 0: return pieces
        if nxt < 0:
            if nxt < -64: return None
            pieces.append((sec * 2048, -nxt, True)); return pieces
    return None


def raw_piece_covering(dat, off, back=200):
    """(dat offset, sectors) of the raw piece of a chain (no EXE entry needed) that holds dat offset off."""
    tgt = off // 2048
    for st in range(max(0, tgt - back), tgt + 1):
        p = chain(dat, st)
        if p and p[-1][2] and p[-1][0] <= off < p[-1][0] + p[-1][1] * 2048:
            return p[-1][0], p[-1][1]
    return None


def groups(exe, dat):
    out = []
    for o in range(0, len(exe) - 12, 4):
        size, lba = struct.unpack_from('<II', exe, o)
        if not (size and size % 2048 == 0 and size <= 0x40000 and DATA_LBA <= lba < DATA_LBA + DATA_SECTORS): continue
        sec = lba - DATA_LBA
        if struct.unpack_from('<h', dat, sec * 2048)[0] != size // 2048: continue
        p = chain(dat, sec)
        if p: out.append({'entry': o, 'lba': lba, 'pieces': p})
    return out


if __name__ == '__main__':
    import scenes
    exe = open(os.path.join(ROOT, 'work/orig/SLPM_860.77'), 'rb').read()
    dat = open(os.path.join(ROOT, 'work/orig/DATA.DAT'), 'rb').read()
    g = groups(exe, dat)
    raw = {p[0]: (gi, p) for gi, gr in enumerate(g) for p in gr['pieces'] if p[2]}
    print(len(g), 'groups,', len(raw), 'raw pieces; max raw sectors', max(p[1] for _, p in raw.values()))
    lbas = {}
    for gr in g: lbas.setdefault(gr['lba'], []).append(gr['entry'])
    print('entries sharing an LBA:', sum(len(v) > 1 for v in lbas.values()))
    for s in scenes.find_scenes(dat):
        B = s['base']; hit = [(o, p) for o, (gi, p) in raw.items() if o <= B < o + p[1] * 2048]
        last = max(s['ptrs'])
        print(f"scene {B:#09x}", f"raw piece {hit[0][0]:#x} +{B - hit[0][0]:#x} sectors {hit[0][1][1]}" if hit else 'NOT IN A RAW PIECE')
