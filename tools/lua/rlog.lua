-- Log unique (pc, addr, width) reads of RLO..RHI between frames RFROM and RTO. Needs emu.py --debugger.
--   --var RLO=0x801bed50 --var RHI=0x801bf100 --var RFROM=2400 --var RTO=2800
local seen, armed = {}, false
L.on_frame(function(f)
  if f == RFROM and not armed then
    armed = true
    L.on_read(RLO, RHI, function(addr, width)
      local pc = PCSX.getRegisters().pc
      local k = string.format("%08x %08x %d", pc, addr, width)
      if not seen[k] then
        seen[k] = true
        local v = PCSX.getMemPtr()[addr & 0x1fffff]
        L.log(string.format("f=%d pc=%08x addr=%08x w=%d v=%02x", f, pc, addr, width, v))
      end
      return true
    end)
  end
end)
