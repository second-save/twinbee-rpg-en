-- Log every CdControl(CdlSetloc) seek: frame, LBA, DATA.DAT sector (LBA-502), caller. Needs emu.py --debugger.
local frame = 0
L.on_frame(function(f) frame = f end)
local function bcd(b) return (b >> 4) * 10 + (b & 15) end
L.on_exec(0x80160724, function()
  local r = PCSX.getRegisters().GPR.n
  if r.a0 == 2 and r.a1 ~= 0 then
    local m = PCSX.getMemPtr()
    local p = r.a1 & 0x1fffff
    local lba = (bcd(m[p]) * 60 + bcd(m[p + 1])) * 75 + bcd(m[p + 2]) - 150
    L.log(string.format("seek f=%d lba=%d dat=%d ra=%08x sp_ra=%08x", frame, lba, lba - 502, r.ra,
      0))
  end
  return true
end)
