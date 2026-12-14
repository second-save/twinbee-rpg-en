-- Room warp: when the room setter FUN_801405cc runs, write ROOM into the saved room index (byte 0x801BEEA6)
-- and, if CLUSTER is set, nothing else yet. Needs emu.py --debugger.  --var ROOM=2
L.on_exec(0x801405cc, function()
  local m = PCSX.getMemPtr()
  local r = PCSX.getRegisters().GPR.n
  L.log(string.format("room setter a0=%d saved=%d ra=%08x", r.a0, m[0x1beea6], r.ra))
  m[0x1beea6] = ROOM
  if r.a0 >= 0 and r.a0 < 0x80000000 then r.a0 = ROOM end
  return true
end)
