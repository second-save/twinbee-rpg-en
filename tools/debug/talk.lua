-- QA cheat (Lua only): talk to a field object without reaching it (shop counters are too deep for the talk probe).
-- TALK=obj address (an object whose u32 at +0x70 points to its talk list = event triples; find it in a DUMP),
-- TALKF=frame. Once at/after TALKF, the object is written into the "talked-to" slot 0x801ACE18 just before
-- FUN_800e89d8 checks it (0x800e8d2c) and calls the talk callback FUN_80152530(obj+0x70, obj).
-- Needs emu.py --debugger (warp.sh passes it).
local m = PCSX.getMemPtr()
local frame, done = 0, false
L.on_frame(function(f) frame = f end)
L.on_exec(0x800e8d2c, function()
  if done or frame < TALKF then return true end
  done = true
  for i = 0, 3 do m[0x1ace18 + i] = (TALK >> (8 * i)) & 0xff end
  L.log(string.format("f=%d talk %08x", frame, TALK))
  return true
end)
