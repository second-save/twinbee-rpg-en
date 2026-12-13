-- Log every file load request FUN_8010e794(entry*, dest): entry address, size, LBA, dest, caller.
local frame = 0
L.on_frame(function(f) frame = f end)
L.on_exec(0x8010e794, function()
  local r = PCSX.getRegisters().GPR.n
  local m = PCSX.getMemPtr()
  local p = r.a0 & 0x1fffff
  local function u32(o) return m[o] | (m[o+1] << 8) | (m[o+2] << 16) | (m[o+3] << 24) end
  L.log(string.format("load f=%d entry=%08x size=%x lba=%d dat=%d dest=%08x ra=%08x",
    frame, r.a0, u32(p), u32(p + 4), u32(p + 4) - 502, r.a1, r.ra))
  return true
end)
