-- Log who writes WLO..WHI (first WMAX hits) after frame WFROM. Needs emu.py --debugger.
--   emu.py ... --debugger --script tools/lua/wbreak.lua --var WLO=0x801a5354 --var WHI=0x801a5359
local n, max = 0, WMAX or 8
L.on_frame(function(f)
  if f == (WFROM or 1) then
    L.on_write(WLO, WHI, function(addr)
      n = n + 1
      if n <= max then
        local r = PCSX.getRegisters().GPR.n
        L.log(string.format("hit %d pc=%08x ra=%08x a0=%08x a1=%08x a2=%08x a3=%08x s0=%08x s1=%08x v0=%08x sp=%08x",
          n, PCSX.getRegisters().pc, r.ra, r.a0, r.a1, r.a2, r.a3, r.s0, r.s1, r.v0, r.sp))
      end
      return n < max
    end)
  end
end)
