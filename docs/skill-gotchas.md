references/platform-ps1.md: PCSX-Redux L.dump_ppu writes 2 MB; the first 1 MB (1024x512 16-bit) is VRAM.
references/emulator-qa.md: sheet.py --crop past the image edge crashes in write_png (struct.error) instead of clamping.
references/emulator-qa.md: emu.py --emu needs an absolute path (relative tools/redux/pcsx-redux -> FileNotFoundError).
references/setup.md: pyghidra under Python 3.15 fails (jpype); use 3.14. A helper named ghidra.py shadows the ghidra package.
references/emulator-qa.md: pcsx_lib on_write: returning false from the hook did not remove the breakpoint; cap logging in the hook.
references/emulator-qa.md: PS1 savestate + patched overlay/EXE cave = hang: the state keeps the old EXE in RAM while overlays load new code from disc that jumps into the (empty in RAM) cave. Re-make states with each engine build.
