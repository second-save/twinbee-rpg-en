# Status

## 2026-12-13 – phase 1 (recon), text engine cracked
- No existing English patch found (searched 2026-12-13).
- Done: disc reader/patcher with EDC/ECC (`tools/psxdisc.py`, selftest ok); Ghidra via pyghidra (`tools/gh.py`);
  headless boot to the first story scene; script bytecode, font layout and dialogue window decoded
  (`docs/re/text.md`). Script is uncompressed in DATA.DAT; ≈5,500 quoted lines.
- Savestates (regenerate if lost, see AGENTS.md boot): work/run/boot1/s003000 (title), work/run/boot2/s006000
  (Melora scene, choice 「何もしない」/「手を貸す」 at +40 frames).

## Next
1. Character table: render all codes (`tools/font.py VRAM sheet`) and OCR into `tools/twinbee.tbl`
   (≈2,500 cells; split among read-only subagents by x value).
2. Map DATA.DAT: the EXE's file/offset table for DATA.DAT, where script blocks start, pointer form.
   Ghidra: callers of the CD read (CdRead) and of the interpreter FUN_8011736c (pointer set at 0x801A52E8).
3. Map remaining opcodes (2x, 4x, 6x, 7x, 8x: choices/portraits/flags) so the extractor walks them.
4. Menus/items/battle text: find other users of the font (FUN_80116164/80116238 callers) and tables.
5. Engine spike: 8-px cells (or 2 letters per cell) in FUN_8011629c / FUN_80116164.

## Open questions for the user
See docs/decisions.md (pending section).
