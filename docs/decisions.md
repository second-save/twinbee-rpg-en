# Decisions

## Made
- 2026-12-13: Tools. Building mkpsxiso/armips from source was refused by the permission check, so files are
  patched in place on the disc (`tools/psxdisc.py`, EDC/ECC rebuilt). DATA.DAT has ~2,270 free sectors after it.
- 2026-12-13: Reverse engineering with Ghidra through pyghidra (user request).

- 2026-12-14 (user): no honorifics; Konami's official English names; credits in English.
- 2026-12-14 (user): graphics text translated where it matters for story or understanding gameplay
  (status names, "Miss", etc.); purely decorative logos may stay.
- 2026-12-14 (user): whole pipeline pre-approved: keep going through checkpoints, report at the end.
- 2026-12-14 (user): no memory card; all QA by headless runs (debug tool / savestates we make ourselves).
