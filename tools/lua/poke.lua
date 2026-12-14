-- Write a halfword PVAL at PADDR on every frame from PFROM to PTO (e.g. a warp after a card load).
--   --var PADDR=0x801bef54 --var PVAL=176 --var PFROM=2200 --var PTO=2400
L.on_frame(function(f)
  if f >= PFROM and f <= PTO then
    local m, a = PCSX.getMemPtr(), PADDR & 0x1fffff
    m[a] = PVAL & 0xff; m[a + 1] = (PVAL >> 8) & 0xff
  end
end)
