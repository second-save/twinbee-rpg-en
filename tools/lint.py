"""Width/structure lint for script/en (and calibration on script/ja).
Layout (docs/re/text.md): a page is the text between {01} commands; a {11xx} speaker header takes row 1 and
ends its row; text rows are A0-separated; a row holds 25 cells (English: 2 letters a cell, every text run
padded to whole cells). Player name {1100}/{1400} counted as PLAYER_CELLS.
Checks for English: cells per row <= MAX_CELLS, rows per page <= MAX_ROWS (+ header), only alphabet letters,
structural commands (everything but text, A0, 01, 10, 11xx, 14xx, 12/13, fc40-style chars) identical to the
Japanese, in order.
usage: lint.py [--ja] [sNNN ...]   (files filter) exit 1 on any error"""
import os, sys, re
sys.path.insert(0, os.path.dirname(__file__))
import insert, eng

MAX_CELLS, MAX_ROWS, PLAYER_CELLS = 25, 3, 4
TOK = re.compile(r'\{([0-9a-f]+)(?:=[^}]*)?\}|\n|[^{\n]+')
FREE = ('01', '10', '12', '13', 'd8', 'd9')


def parse(text, english):
    """-> (pages: list of list of row cell counts, header flags), structural command list, bad chars"""
    pages, rows, header, struct_, bad = [], [0], False, [], set()
    run = 0
    def flush():
        nonlocal run
        if run: rows[-1] += (run + 1) // 2 if english else run
        run = 0
    for m in TOK.finditer(text):
        t = m.group(0)
        if m.group(1) is not None:
            h = m.group(1)
            if h[0] in 'ef' and len(h) == 4:            # a character written as hex
                flush(); rows[-1] += 1; continue
            flush()
            if h == '01':
                pages.append((rows, header)); rows, header = [0], False
            elif h[:2] == '11':
                header = True; rows[-1] += 0; rows.append(0)
                if h in ('1100',): pass
            elif h[:2] == '14':
                rows[-1] += PLAYER_CELLS if h == '1400' else 0
            elif h == '12' and rows == [0]: header = True     # {12}name{13} header on the first row
            elif h == '13' and header and len(rows) == 1: rows.append(0)
            elif h in FREE: pass
            else: struct_.append(h)
        elif t == '\n':
            flush(); rows.append(0)
        else:
            if english:
                bad |= {c for c in t if c not in eng.INDEX and c not in eng.SUBST}
                run += len(t)
            else:
                rows[-1] += len(t)
    flush(); pages.append((rows, header))
    return pages, struct_, bad


def page_errors(pages):
    errs = []
    for rows, header in pages:
        body = list(rows)
        while body and body[-1] == 0: body.pop()
        if max(rows, default=0) > MAX_CELLS: errs.append(f'row of {max(rows)} cells > {MAX_CELLS}')
        if len(body) > MAX_ROWS + 1: errs.append(f'{len(body)} rows > {MAX_ROWS + 1} (header row included)')
    return errs


def main():
    ja = insert.load_blocks('ja')
    if '--ja' in sys.argv:
        import collections
        c, r = collections.Counter(), collections.Counter()
        for k, (label, text) in ja.items():
            pages, _, _ = parse(text, False)
            for rows, header in pages:
                c[max(rows)] += 1; r[len([x for x in (rows[1:] if header else rows)])] += 1
        print('JP max cells per row:', sorted(c.items())[-6:]); print('JP rows per page:', sorted(r.items()))
        return 0
    en, n_err = insert.load_blocks('en'), 0
    only = {a for a in sys.argv[1:] if re.fullmatch(r's\d{3}', a)}
    if only: en = {k: v for k, v in en.items() if v[0][:4] in only}
    for k, (label, text) in sorted(en.items(), key=lambda kv: kv[1][0]):
        pages, st, bad = parse(text, True)
        errs = page_errors(pages)
        if bad: errs.append(f'not in the font: {"".join(sorted(bad))}')
        if k not in ja: errs.append('no such Japanese message')
        elif st != parse(ja[k][1], False)[1]: errs.append(f'commands differ: {st} vs {parse(ja[k][1], False)[1]}')
        for e in errs: print(f'{label}: {e}')
        n_err += len(errs)
    print(f'{len(en)} English messages, {n_err} errors')
    return 1 if n_err else 0


if __name__ == '__main__':
    sys.exit(main())
