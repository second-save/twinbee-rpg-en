"""Find Japanese text (runs of >= MIN table characters, Fx yy / Ex yy codes) outside the extracted scene messages.
usage: textscan.py [DATA.DAT|SLPM_860.77 ...] [--min N]   -> one line per run: file, offset, sector, text
Default files: work/orig/DATA.DAT and work/orig/SLPM_860.77. Kana/kanji only count (not Latin fragments)."""
import os, sys, re, bisect
sys.path.insert(0, os.path.dirname(__file__))
import script, scenes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TBL = script.load_tbl(os.path.join(ROOT, 'tools/twinbee.tbl'))
JP = re.compile(r'[　-ヿ一-鿿・ー！？。、]')


def runs(d, minlen):
    i, n = 0, len(d)
    while i < n - 1:
        j, txt = i, []
        while j < n - 1 and d[j] >= 0xF0:
            ch = TBL.get(d[j] << 8 | d[j + 1])
            if not ch or not JP.match(ch): break
            txt.append(ch); j += 2
        if len(txt) >= minlen:
            yield i, ''.join(txt); i = j
        else:
            i += 1


def covered_ranges(d):
    out = []
    for s in scenes.find_scenes(d):
        for v in {v for _, v in s['slots']}:
            try: _, e = script.tokens(d, s['base'] + v)
            except script.BadOp: continue
            out.append((s['base'] + v, e))
    return sorted(out)


def main():
    a = sys.argv[1:]
    mn = int(a[a.index('--min') + 1]) if '--min' in a else 4
    files = [x for x in a if not x.startswith('--') and not x.isdigit()] or \
        [os.path.join(ROOT, 'work/orig/DATA.DAT'), os.path.join(ROOT, 'work/orig/SLPM_860.77')]
    total = 0
    for f in files:
        d = open(f, 'rb').read()
        cov = covered_ranges(d) if f.endswith('DATA.DAT') else []
        starts = [c[0] for c in cov]
        for o, t in runs(d, mn):
            k = bisect.bisect(starts, o) - 1
            if k >= 0 and cov[k][0] <= o < cov[k][1]: continue
            print(f'{os.path.basename(f)}\t{o:#09x}\t{o // 2048}\t{t}'); total += 1
    print(f'# {total} runs', file=sys.stderr)


if __name__ == '__main__':
    main()
