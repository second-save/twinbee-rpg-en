# TwinBee RPG (PS1, SLPM-86077) – English translation

Read `docs/status.md` first (state, next step), then `docs/decisions.md` before asking the user anything.

## Setup (fresh clone)
- Disc: `rom/twinbee.bin` (+ `rom/twinbee.cue`), sha1 in `rom.sha1`. The user's copy lives in
  `TwinBee RPG (Japan, Asia)/` (gitignored); `rom/twinbee.bin` is a symlink to it.
- `python3.14 -m venv .venv && .venv/bin/pip install pyghidra capstone pillow numpy` (not 3.15: jpype breaks).
- Emulator: `ln -s ~/develop/tools/pcsx-redux tools/redux` (shared build, in .git/info/exclude).
- Ghidra: `.venv/bin/python tools/gh.py setup` (Homebrew Ghidra; project in work/ghidra).
- Extract: `.venv/bin/python tools/psxdisc.py x rom/twinbee.bin work/orig/`.
- jPSXdec (ending credits, docs/fmv.md): `ln -s ~/develop/tools/jpsxdec tools/jpsxdec` (shared v2.1-beta, Java).

## Commands
- Boot/smoke: `S=~/.claude/skills/translate-retro-game/scripts; R=$PWD/tools/redux;`
  `.venv/bin/python $S/emu.py rom/twinbee.cue --out work/run/X --emu $R/pcsx-redux --bios $R/openbios.bin --smoke`
  (absolute `--emu` path required; circle confirms; title → story text by ~frame 6000 mashing circle).
- Decompile: `.venv/bin/python tools/gh.py decomp ADDR 2>/dev/null`.
- Disc patch: `tools/psxdisc.py` (in place, EDC/ECC rebuilt; no mkpsxiso/armips on this machine).

## Rules
- Edit source files with the file-edit tool, not sed/heredocs.
- Never touch the user's disc folder; builds go to `build/`.
- Engine/format notes: `docs/re/text.md`.
