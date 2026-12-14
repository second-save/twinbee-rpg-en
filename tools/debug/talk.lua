-- QA cheat (Lua only): talk to a field object without reaching it (shop counters are too deep for the talk probe).
-- TALK=obj address (an object whose u32 at +0x70 points to its talk list = event triples; find it in a DUMP),
-- TALKF=frame. Once at/after TALKF, the object is written into the "talked-to" slot 0x801ACE18 just before
-- FUN_800e89d8 checks it (0x800e8d2c) and calls the talk callback FUN_80152530(obj+0x70, obj).
-- TALKS="0x801a87f8,0x801a8900" talks to each in turn, TALKD frames apart (default 900; scene tours).
-- Needs emu.py --debugger (warp.sh passes it).
local m = PCSX.getMemPtr()
local list = {}
for a in tostring(TALKS or TALK):gmatch("[^,%s]+") do list[#list + 1] = tonumber(a) end
local frame, i, at = 0, 1, TALKF
L.on_frame(function(f) frame = f end)
L.on_exec(0x800e8d2c, function()
  if i > #list or frame < at then return true end
  local t = list[i]
  for k = 0, 3 do m[0x1ace18 + k] = (t >> (8 * k)) & 0xff end
  L.log(string.format("f=%d talk %08x", frame, t))
  i, at = i + 1, frame + (TALKD or 900)
  return true
end)
