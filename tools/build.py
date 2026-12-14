"""Build build/twinbee.bin: patched EXE (tools/engine.py), English font (tools/eng.py), text (tools/insert.py when
present, else the engine spike line). Checks the source disc hash first.
usage: build.py [--spike | --marker]   (--marker: every scene message shows its #sNNNmMMM id)"""
import os, sys, hashlib, shutil
sys.path.insert(0, os.path.dirname(__file__))
from psxdisc import Disc
from engine import patch_exe, patch_name_overlay
from eng import encode, pack_font, ALPHA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'rom/twinbee.bin')
OUT = os.path.join(ROOT, 'build/twinbee.bin')


def check_rom():
    want = open(os.path.join(ROOT, 'rom.sha1')).read().split()[0]
    h = hashlib.sha1()
    with open(SRC, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    assert h.hexdigest() == want, f'rom/twinbee.bin sha1 {h.hexdigest()} != rom.sha1'


def spike(dat):
    o = 6877 * 2048 + 0x509   # Melora scene choice: 「何もしない」/「手を貸す」
    old = bytes.fromhex('fa93f404fe42fe13fe24fe01fa94a0fa93f460fe54f662fe14fa94a0')
    assert dat[o:o + len(old)] == old
    l1, l2 = encode('“Do nothing”'), encode('“Help her”')
    new = l1 + b'\x0f' * (14 - len(l1)) + b'\xa0' + l2 + b'\x0f' * (12 - len(l2)) + b'\xa0'
    assert len(new) == len(old)
    dat[o:o + len(old)] = new


def main():
    check_rom()
    d = Disc(SRC)
    exe = bytearray(patch_exe(d.read('/SLPM_860.77')))
    dat = bytearray(d.read('/DATA.DAT'))
    pack_font(dat)
    patch_name_overlay(dat, ''.join(ALPHA))
    import title, small; title.apply(dat); small.apply(dat); small.apply_exe(exe)
    import menu_gfx; menu_gfx.apply(dat, exe)
    if '--spike' in sys.argv: spike(dat)
    else:
        from insert import insert
        import fixed
        if '--marker' not in sys.argv:                             # before insert: chain copies carry them
            c = fixed.apply(dat, exe); n = len(c.cells)
            menu_gfx.money(exe, c.encode('Money'))
            assert len(c.cells) == n, 'Money pairs must already be drawn (fixed.tsv has a "Money" row)'
        insert(dat, exe, marker='--marker' in sys.argv)
        fixed.mirror(dat, exe, skip=(menu_gfx.BLOB,))                # menu_gfx writes the field-menu blob itself
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    import fmv   # English staff roll in the ending movie (cached render, same size; XA sectors untouched)
    end = open(fmv.render(), 'rb').read()
    d.patch(OUT, {'/SLPM_860.77': bytes(exe), '/DATA.DAT': bytes(dat), '/STR/END_WS.STR': end})
    shutil.copyfile(os.path.join(ROOT, 'rom/twinbee.cue'), os.path.join(ROOT, 'build/twinbee.cue'))
    print('built', OUT)


if __name__ == '__main__':
    main()
