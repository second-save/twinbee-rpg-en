-- Log CdRead(n, buf, mode) = FUN_80162a18 and CdControl Setloc seeks, with the caller.
local frame = 0
L.on_frame(function(f) frame = f end)
local function bcd(b) return (b >> 4) * 10 + (b & 15) end
L.on_exec(0x80160724, function()
  local r = PCSX.getRegisters().GPR.n
  if r.a0 == 2 and r.a1 ~= 0 then
    local m = PCSX.getMemPtr(); local p = r.a1 & 0x1fffff
    local lba = (bcd(m[p]) * 60 + bcd(m[p + 1])) * 75 + bcd(m[p + 2]) - 150
    L.log(string.format("seek f=%d dat=%d ra=%08x", frame, lba - 502, r.ra))
  end
  return true
end)
L.on_exec(0x80162a18, function()
  local r = PCSX.getRegisters().GPR.n
  L.log(string.format("read f=%d n=%d buf=%08x ra=%08x", frame, r.a0, r.a1, r.ra))
  return true
end)
