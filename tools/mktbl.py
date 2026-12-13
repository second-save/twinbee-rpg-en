"""Build tools/twinbee.tbl from the OCR sheets in work/font/ocr_*.tsv (kept in tools/ocr/ once reviewed).
Codes Fx yy with x and x^8 address the same glyph with columns rotated by 8 (u wraps in a byte), so
F0-F3 mirror F8-FB and FC-FF mirror F4-F7 with yy ^ 0x08. Uncertain reads ('?') go to tools/ocr/uncertain.tsv."""
import glob, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = sorted(glob.glob(f'{ROOT}/tools/ocr/ocr_*.tsv'))
tbl, unsure = {}, []
for f in src:
    for line in open(f, encoding='utf-8'):
        parts = line.rstrip('\n').split('\t')
        if len(parts) < 2 or not parts[1]: continue
        code = int(parts[0], 16); tbl[code] = parts[1]
        if len(parts) > 2 and parts[2].strip() == '?': unsure.append((code, parts[1]))
for code, ch in list(tbl.items()):
    x, yy = code >> 8, code & 0xFF
    tbl.setdefault(((x ^ 8) << 8) | (yy ^ 8), ch)
with open(f'{ROOT}/tools/twinbee.tbl', 'w', encoding='utf-8') as o:
    o.write('# code=char; Fx yy glyphs (see docs/re/text.md). D8/D9 are the quote control codes.\n')
    for code in sorted(tbl): o.write(f'{code:04X}={tbl[code]}\n')
with open(f'{ROOT}/tools/ocr/uncertain.tsv', 'w', encoding='utf-8') as o:
    for code, ch in unsure: o.write(f'{code:04X}\t{ch}\n')
print(len(tbl), 'codes,', len(unsure), 'uncertain')
