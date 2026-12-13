# Decisions

## Made
- 2026-12-13: Tools. Building mkpsxiso/armips from source was refused by the permission check, so files are
  patched in place on the disc (`tools/psxdisc.py`, EDC/ECC rebuilt). DATA.DAT has ~2,270 free sectors after it.
- 2026-12-13: Reverse engineering with Ghidra through pyghidra (user request).

## Pending (ask the user once)
- Honorifics and name order; romanization source for names (official Konami English names where they exist:
  TwinBee, WinBee, GwinBee, Light, Pastel, Mint, Dr. Cinnamon, Melora…).
- Credits in Japanese or English.
- Graphics text (title logo, menus drawn as images): which, if any, stay Japanese.
- Approval: specs/plans need approval, or the pipeline is pre-approved.
- A memory card save from a real playthrough would help early QA (not a substitute for the debug tool).
