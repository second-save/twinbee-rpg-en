# TwinBee RPG (SLPM-86077) – text engine recon

Disc: one MODE2/2352 track. Files: `SLPM_860.77` (EXE, loads at 0x800E1200, entry 0x8015EF28, main 0x80118BAC),
`DATA.DAT` (25 MB headerless blob: overlays + data + script), `SOUND/*.STR`, `STR/*.STR` (FMV), `OMAKE/DUNNY.`.
`DATA.DAT` ends at LBA ~12729; next file at 15001, so ~2270 free sectors follow it on the disc.
No mkpsxiso: `tools/psxdisc.py` patches files in place and rebuilds EDC/ECC (selftest matches the disc).

## Script bytecode (interpreter FUN_8011736c, EXE)
Stored **uncompressed** in DATA.DAT (≈5,500 `D8 … D9` quoted lines, ≈110k chars). Shift-JIS is not used.

| bytes | meaning |
|---|---|
| `Fx yy` | character: font glyph (see below) |
| `02 xx` | 1-byte glyph from a 16-glyph row (u = xx*16, v = 32, CLUT 0x39BA) – FUN_80116238 |
| `D8` / `D9` | 「 / 」 (draws glyph `FA 93` / `FA 94`) |
| `00` | end of block |
| `01` | mark (saves pointer to 0x801A52C8[] slot) |
| `10` | wait for button, then next page |
| `11 xx`, `14 xx` | insert string #xx (table 0x8017E280; 0 = player name via FUN_80119b44) |
| `12`, `13` | colour switch (name line / body: CLUT pair from 0x8017E274 / 0x8017E268) |
| `A0` | newline (next of 4 rows) |
| `Bx` | blank cell |
| `30 xx` | text speed; `31 xx` delay |
| `18`,`19`,`1A xx`,`1B xx xx xx`,`2x`,`4x`,`5x`,`6x`,`7x`,`8x`,`Cx`,`D0 xx xx`,`Ex xx` | commands (choices, portraits, flags, sub-calls): to map |

## Font
4bpp texture page at VRAM (960, 256); each of the 4 bit planes holds a 1-bpp font, the CLUT picks the plane.
Glyph `Fx yy`: plane = x&3, u = (yy&15)*16 + (x&8)*16, v = 8 + (yy>>4)*12 + (x&4)*32. Cell 16×12, glyph 15×11.
Order is game-specific (common kanji, then digits/Latin, kana interleaved by row): needs a code→char table
(`tools/font.py VRAM sheet` renders all codes). An 8-px ASCII set sits in plane 0, top-left (rows v=8..44).

## Window (FUN_8011629c draws, FUN_80116164 writes cells)
Grid at 0x801A5354: 4 rows × 25 cells × 6 bytes (u, v, CLUT, CLUT2); each cell drawn as two SPRT (shadow at +1 px),
fixed 16-px pitch, 15-px line pitch. English needs a renderer change (8-px cells or 2 letters per cell).

## Tools
- `tools/gh.py` pyghidra: `setup`, `decomp ADDR..`, `xrefs ADDR` (project in work/ghidra; stderr is jpype noise).
- `tools/re.py imm VALUE` / `dis ADDR N` (capstone).
- `tools/vram.py`, `tools/font.py`: VRAM dumps → PNG, glyph render.
- Breakpoint recipe: emu.py `--debugger --script` with `L.on_write(lo, hi, fn)` (see work/wbp*.lua history in status).
