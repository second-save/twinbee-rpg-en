-- Dump VRAM (+ RAM) at frame VFRAME to VOUT (prefix): VOUT.vram.bin (2 MB, first 1 MB = VRAM), VOUT.ram.bin.
--   emu.py ... --script tools/lua/vdump.lua --var VFRAME=1900 --var 'VOUT="/abs/work/run/x/t"'
L.on_frame(function(f)
  if f == VFRAME then L.dump_ppu(VOUT); L.dump_ram(VOUT .. ".ram.bin") end
end)
