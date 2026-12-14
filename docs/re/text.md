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

Operand lengths (handlers FUN_80116a24/bac/d14/fb4/80117184): `20`,`21`,`23` +1; `22` +2; `40`-`43` +1;
`60`,`62`,`63`,`66`,`68`,`69`,`6A` +1, `61`/`67` +1, `6E`/`6F` +0 (may stall); `70` +2 (stall first), `71` +2, `72` +0;
`80` +2, `81`/`82` +6, `83` +5, `84` +4; `50` +1; `51`-`5F` +0; `Bx`,`Cx`,`A0`,`D8`,`D9`,`6F` +0; `D0` +2; `Ex` +1.
**No opcode holds a jump or an offset**: script streams are linear. A scene chunk (e.g. DATA sector 6877 → RAM
0x8005C000) has a u32 chunk-relative entry table in its header (e.g. 0x2F4…0xD4C at +0x3A0); the text VM pointer
0x801A52E8 runs inside the chunk. Sector tables in the EXE at 0x80183C70, 0x80184CC0 (208 entries), 0x80185D04.
Disc reads: CdControl = FUN_80160724 (`tools/lua/cdlog.lua` logs every seek); loaders call it from 0x8010E4A8
and 0x8015EE7C.

## Scenes, groups and messages (Melora scene worked example)
- **Groups**: EXE 12-byte entries `[u16 a, u16 b][size][LBA]` (e.g. 0x80187A4C = [0x1000, LBA 7370]); the group
  loader FUN_800F1FF8 reads a chain of pieces into 0x8005C000 one at a time (FUN_8010E0C8 posts async reads;
  request struct 0x80198C14 = [bytes, LBA]). Piece header: s16[0] = own sectors, u32[1] = bytes,
  s16[4] = next piece sectors (negative = last piece, raw, -n sectors), s16[5] = type. LBA advances by the
  sector counts, so a group's pieces are contiguous on disc. Group 7370: 2 + 7 + 2(raw scene piece) sectors.
  A 7-sector piece is also loaded at 0x8005C000, so that buffer holds ≥ 0x3800 bytes.
- **Scene file** (inside the raw piece, here at +0x170 = base B): `u32 4` then header at B+4 =
  [0, B-rel, 0, B-rel event table, …]. Relocation FUN_8014D84C / FUN_8014D79C adds B to every listed offset.
  Event table: 12-byte entries [script, ?, message table], zero entry ends. Message table: u32 B-relative
  offsets, 0-terminated (Melora: B+0x230, 21 messages, first at B+0x2F4). Messages are 4-byte aligned, end with
  `00`, run to the end of the file. Melora: text B+0x2F4..0xEF7 of the 0x1000 piece; only 265 bytes free.
- **Message start**: FUN_80153B4C → FUN_801166C8(msgtable[idx]) (idx from the event script).
- **Growing text**: in-place won't fit (English ≈ 1.25× bytes). Plan: grow the raw scene piece (more sectors,
  update the previous piece's s16[4]) and move the whole group to free disc space (after the last file),
  updating the EXE group entry's LBA. Check the 0x8005C000 buffer limit per group.

## English plan (pair cells)
`Fx yy` = 12 bits = two 6-bit letters (64-symbol set). Hook FUN_80116164 to store two u,v in the cell and
FUN_8011629c to draw two 8-px sprites per cell (shadow CLUT = face CLUT + 0x100, to verify). Same cell count
(25 per row → 50 letters), no new opcodes; English bytes ≈ letters. Font: 8×12 glyphs replacing a Japanese plane.

## Planned: single-letter codes (name entry, odd runs)
- Codes 8100..8189 (13-bit, lead byte 0xEF) = one letter of the 90-symbol alphabet. Writer: if the cell just
  before the cell pointer was opened by a single letter and its second half is still blank, put the letter in
  its uv2; else open a new cell (uv1 = letter, uv2 = blank) and remember it. Pair codes clear the memory.
- Uses: the name entry grid stores single-letter codes (6 slots), so `{1400}` prints a tight name; the encoder
  can end an odd run with a single letter instead of a padding space, and start the next run (after a
  colour/insert command, same row) with a single letter to fill the half cell.
- Needs ~15 more words of MIPS than the 78-word writer area: find a code cave (dead debug code) or move H.
- Name entry screen: 6 slots, kana grid 15x6 + buttons 英数/カタ/もどる/OK; find the grid code tables in
  its overlay (search the あいうえおかきくけこ code run), replace one page by A-Z a-z 0-9 . - ' ! ? & and make
  it the default page. Input via emu.py routes needs longer holds than "4 down;8 -" (did not move the cursor).
- Found (2026-12-14): name entry overlay runs at 0x801C0000 (state work/run/nm2/s001100.sstate = name screen,
  English build). Entry buffer 0x801C246B (2-byte codes, written at 0x801C0858/0x801C087C, index 0x801C2453,
  base ptr *(0x801C247C)); lead byte = table 0x801C1FEC[page] = fe (hiragana), ff (katakana), fc (英数), fa;
  second byte from a per-position table read at 0x801C1F3C/0x801C1F3D (lbu, index ~ cursor*2). The final name
  ends up at 0x801BEFF8 (insert {1400}; FUN_80115FF0 returns FUN_80119B44(0)+1), copied later.
  Overlay on disc: DATA sector 9483 (file 0x1285800 = RAM 0x801C0000). Per-position yy table ~0x801C1F52
  (00..07,10..17,… ; ff = empty cell). It does NOT use the dialogue writer: EXE calls go through stubs
  (0x801C1C48.. → jump table 0x800E02BC.., e.g. 0x8010F56C alloc, 0x80114F24 CLUT) and the screen is drawn by
  its own routines 0x801C1568, 0x801C11D4, 0x801C145C, 0x801C1338 (called from 0x801C1764/0x801C17FC).
  One of them turns codes into glyph UVs: patch it to understand single-letter codes (or English page codes).
  0x801C11D4 draws the name line: per 2-byte code calls 0x801C02C4(lead, yy, x = i*26 - 64, y = -72);
  0x801C1568 draws the grid (lead table 0x801C1FEC, yy table 0x801C1F3C). 0x801C02C4 = the original font
  formula (u = (x>>3)*128 + (yy&15)*16, v = 8 + (x&4)*32 + (yy>>4)*12, 16x12, plane x&3, + shadow sprite).
- **Code cave**: EXE 0x80193F74..0x80194176 (514 zero bytes, unreferenced, still zero in RAM in two runs) —
  room for ~127 words (single-letter writer logic, overlay glyph hook).
- Plan: (1) writer: codes 8100+c = single letter (half-cell fill); (2) overlay 0x801C02C4: lead 0xEF →
  u = 128 + (c&15)*8, v = 184 + (c>>4)*12 (was 0 / 56, see §Field minimap), w 8, plane 3; (3) overlay page 0: lead 0xEF, yy 0xA4+i for the 90
  positions (English grid = the alphabet), tighter x step for the name line; (4) encoder: odd runs end with a
  single letter.

## Font
4bpp texture page at VRAM (960, 256); each of the 4 bit planes holds a 1-bpp font, the CLUT picks the plane.
Glyph `Fx yy`: plane = x&3, u = (yy&15)*16 + (x&8)*16, v = 8 + (yy>>4)*12 + (x&4)*32. Cell 16×12, glyph 15×11.
Order is game-specific (common kanji, then digits/Latin, kana interleaved by row): needs a code→char table
(`tools/font.py VRAM sheet` renders all codes). An 8-px ASCII set sits in plane 0, top-left (rows v=8..44).

## Other text renderers (menus, items, overlays)
- FUN_801153BC: menu strings, one 16×12 SPRT + shadow per `Fx yy` (same cell formula, u is a byte so `Fx yy`
  and `F(x^8) yy^8` alias), `02 xx` icon, `Bx` = x+1 px space, `A0` newline. Used by the options menu.
- FUN_80114B9C: StoreImage/LoadImage blit of font cells into a texture (`F` 16×12, `E` small 12×8 font at
  VRAM (0x1C0,0x180) 2bpp, `9x` digits). No EXE caller: overlays call it via the runtime jump table at
  0x800E0000 (built at boot, below the EXE; overlays use `lui at,0x800e; lw at,X(at); jr at` stubs).
- FUN_80114FA0 / FUN_801150E8: `E` small-font sprites (12×8; advance 10 / 12 px). Cell: u = (lead&1)*128 +
  (lo&15)*12, v = 192 + (hi-8)*8 in tpage 0x17 (VRAM (448,448)); lead&2 picks the plane (bits 0-1 / 2-3) via
  the CLUT. Font image on disc: DATA 0x11BE868 (E0/E2 half) and 0x11BF868 (E1/E3), 64 bytes/row, 64 rows.
  Code table = `tools/small.py` PAGES (E0: 0-9, space, 「」『』(), A-Z, -!?♡★, hiragana; E1: rest of hiragana,
  №; E2: small kana + katakana; E3: small katakana, ー, symbols, bold digits, FUL!!).
  Strings: `[count][Ex yy]..00`, count byte at a word-aligned slot = width in 12-px units (menus centre with
  x = (W - count*12)/2, FUN_8011da9c / 8011db64; FUN_8010f1f8 right-aligns with count*10). EXE: battle menus
  0x9e289.., item records (ptr0 E name, ptr1 F name, ptr2 description) 0x9f0a5.., party names 0x9d9b9..
  (table 0x8017e8ac); DATA overlays: enemy names, skills, field item menu, Mixer "レベル" (00-preceded).
  **English** (`tools/small.py`, script/*/small.tsv, 246 rows): E0 90–C5 redrawn as a narrow 5×7 font (one
  letter, 6 px), unused kana cells redrawn as two-letter cells; a cave (0x801940D4, right after engine.py's cave code; 0 bytes spare) makes both renderers advance
  6 px after a narrow letter, 12 px after kana/two-letter cells, as before after digits/B spaces. The field-menu
  tabs (ベルパワー..ならびかえ, Mixer tag) are sprites pointing straight at kana cells: those kana are never reused.
- **English for these = glyph cache** (`tools/cache.py`): each two-letter pair used by a fixed string is drawn
  at build time into a font cell that only held Japanese (849 cells; left strip rows 0–47/128–143 are
  rewritten at runtime and avoided). Rows of `script/en/fixed.tsv` encode with the cache unless column 7 = `d`
  (dialogue writer: pair codes).
- Font page on disc: u < 128 → DATA 0x11BA868, u ≥ 128 → DATA 0x11B6868 (64 bytes/row, 256 rows).
- **Field minimap** (Map Display On) is drawn at runtime into u < 128, v ≈ 48..127 of all 4 planes (not empty space,
  as first assumed): the dialogue letters first lived there (plane 3, v 56) and broke in maps that load one (Crab
  Train, Dandelion Town). They now sit in plane 3 at u = 128 + (c&15)*8, v = 184 + (c>>4)*12 (kanji cells, excluded
  from the glyph cache); the right strip was unchanged at runtime in the train VRAM dumps.

## Compressed overlays (LZ, FUN_8010E9B0)
Some overlays live LZ-compressed inside a VRAM rect: e.g. the field options menu, DATA 0xC75800 (sector 6379),
uploaded with the field to VRAM (848,224) 48×32; on START FUN_800FC8AC StoreImages it to 0x801C0004, copies it to
0x801C6000 and unpacks to 0x801C0004. Blob = [8 zero bytes][u32 unpacked][u32 packed] + stream (format in
`tools/lz.py`). 5450 blobs in DATA (mostly textures), ~600 with Japanese text (many duplicates); raw copies of
the same strings elsewhere (e.g. 0xC767FC) may be unused. `tools/blobs.py` finds them and their room.
The EXE holds ~20 more LZ overlays (`fixed.exe_blobs`), most with a raw copy in DATA that is never loaded: field
menu EXE 0x53F4C (DATA 0x1009000, menu_gfx.py owns it), shop EXE 0x55768 (DATA 0x11B3000, RAM 0x801C0000),
"Please wait" EXE 0x5E394 (DATA 0x1150800)... fixed.tsv/small.tsv rows translate the raw copies; the build
(`fixed.mirror`) then re-packs each changed copy into its EXE blob. The 5 EXE blobs without a copy hold no text.

## Window (FUN_8011629c draws, FUN_80116164 writes cells)
Grid at 0x801A5354: 4 rows × 25 cells × 6 bytes (u, v, CLUT, CLUT2); each cell drawn as two SPRT (shadow at +1 px),
fixed 16-px pitch, 15-px line pitch. English needs a renderer change (8-px cells or 2 letters per cell).
- **Typewriter** FUN_80116954 (before every glyph/icon): nibble counter 0x801A55D0 reloaded from the text-speed
  table u16 0x8017E278[FUN_8011B0DC()] (5, 3, 1; option 3 = instant), per-char delay 0x801A5331/5332. Right
  before it, 0x8017E268..0x8017E277 hold the window CLUT pairs (name/body). Both sit just past the insert strings
  (last one, {143c}, ends 0x8017E266): `insert_names` used to clear up to 0x8017E280, zeroing the speed table, so
  the counter reloaded 0 forever and the body stayed blank until circle (skip path) – the "empty box" bug.
  The pool now ends at 0x8017E268.

## Tools
- `tools/gh.py` pyghidra: `setup`, `decomp ADDR..`, `xrefs ADDR` (project in work/ghidra; stderr is jpype noise).
- `tools/re.py imm VALUE` / `dis ADDR N` (capstone).
- `tools/vram.py`, `tools/font.py`: VRAM dumps → PNG, glyph render.
- Breakpoint recipe: emu.py `--debugger --script` with `L.on_write(lo, hi, fn)` (see work/wbp*.lua history in status).
