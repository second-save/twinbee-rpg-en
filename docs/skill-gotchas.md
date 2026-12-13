references/platform-ps1.md: PCSX-Redux L.dump_ppu writes 2 MB; the first 1 MB (1024x512 16-bit) is VRAM.
references/emulator-qa.md: sheet.py --crop past the image edge crashes in write_png (struct.error) instead of clamping.
references/emulator-qa.md: emu.py --emu needs an absolute path (relative tools/redux/pcsx-redux -> FileNotFoundError).
references/setup.md: pyghidra under Python 3.15 fails (jpype); use 3.14. A helper named ghidra.py shadows the ghidra package.
references/emulator-qa.md: pcsx_lib on_write: returning false from the hook did not remove the breakpoint; cap logging in the hook.
references/emulator-qa.md: PS1 savestate + patched overlay/EXE cave = hang: the state keeps the old EXE in RAM while overlays load new code from disc that jumps into the (empty in RAM) cave. Re-make states with each engine build.
references/emulator-qa.md: emu.py without --sav uses the memory card beside the (shared, -portable) PCSX-Redux exe: a game that auto-prompts saves (TwinBee RPG after the intro) wrote to the shared card. Always pass --sav work/blank.mcd (a formatted empty card) for PS1 runs.
references/emulator-qa.md: play.py finds PCSX-Redux only as tools/**/pcsx-redux.exe; with a symlinked shared build (tools/redux/pcsx-redux) export PCSX_REDUX=<abs path> first, else 'emu.py exit 1; session unchanged'.
references/emulator-qa.md: a savestate made on an older build carries that build's font VRAM: text using glyph-cache cells shows as random kanji until a cold boot (TwinBee name pop-up looked broken, was fine cold).
