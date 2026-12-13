# Status

## 2026-12-13 – phase 1 (recon), text engine cracked
- No existing English patch found (searched 2026-12-13).
- Disc reader/patcher with EDC/ECC (`tools/psxdisc.py`), Ghidra via pyghidra (`tools/gh.py`), headless boot,
  script bytecode/font/window decoded (`docs/re/text.md`).

## 2026-12-14 – character table, English engine spike works, scene format
- User decisions in docs/decisions.md (pre-approved pipeline, headless QA only, official names, no honorifics).
- `tools/twinbee.tbl`: 2030 codes from OCR (tools/ocr/, 42 uncertain in tools/ocr/uncertain.tsv).
- **Engine spike works** (commit 0c44751): `tools/engine.py` (pair-cell writer/renderer, Ex/Fx 13-bit codes),
  `tools/eng.py` (90-symbol alphabet, encoder, font packer), `tools/mips.py` (mini assembler, selftest),
  `tools/build.py --spike` → build/twinbee.bin shows “Do nothing” / “Help her” in the Melora choice.
  Cold boot only (savestates keep old code/VRAM): title state work/run/spike1/title.sstate, choice at +6300.
- Scene/group/message format mapped (docs/re/text.md §Scenes): message tables are per scene file, B-relative.
- Lua probes: tools/lua/{wbreak,cdlog,cdread,loadlog}.lua.

## Next
1. Extractor `tools/extract.py`: enumerate EXE group entries (12-byte [ids][size][LBA]), walk piece chains, find
   scene files (u32 4 + header signature) in raw pieces, read event tables → message tables → messages; walk the
   VM bytecode (operand lengths in docs/re/text.md) splitting text runs from commands. Roundtrip test. Compare
   coverage against the ≈5,481 `D8` quoted lines; find text outside scene files (menus, items, battle, names
   table 0x8017E280).
2. Insert `tools/insert.py`: re-encode messages, rebuild message area + table; grow the raw piece and move the
   group to free disc space (append after the last file, update EXE entry LBA, prev piece s16[4]); buffer check.
3. Debug tool (warp to any scene), marker build, then translation batches.

## Open questions for the user
None (docs/decisions.md).
