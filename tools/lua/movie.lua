-- QA: play STR/END_WS.STR (ending + staff roll) in place of the boot Konami logo movie (STR/WALK15XA.STR):
-- every CdControl(CdlSetloc) into WALK15XA is moved by the same offset into END_WS. Needs emu.py --debugger.
--   emu.py build/twinbee.cue ... --debugger --script tools/lua/movie.lua --route-str "1 -" --frames 4000
-- shortcut: the player stops after WALK15XA's 168 frames, so only the ending's first 11 s show (title, Cast, first
-- cast card); enough to see re-encoded frames decode in the engine. The full roll needs the real ending trigger.
local function bcd(b) return (b >> 4) * 10 + (b & 15) end
local function tobcd(n) return (math.floor(n / 10) << 4) | (n % 10) end
local WALK0, WALK1, END0 = 185084, 186763, 137384
L.on_exec(0x80160724, function()
  local r = PCSX.getRegisters().GPR.n
  if r.a0 == 2 and r.a1 ~= 0 then
    local m = PCSX.getMemPtr(); local p = r.a1 & 0x1fffff
    local lba = (bcd(m[p]) * 60 + bcd(m[p + 1])) * 75 + bcd(m[p + 2]) - 150
    if lba >= WALK0 and lba <= WALK1 then
      local a = lba - WALK0 + END0 + 150
      m[p], m[p + 1], m[p + 2] = tobcd(math.floor(a / 4500)), tobcd(math.floor(a / 75) % 60), tobcd(a % 75)
      L.log(string.format("movie: seek %d -> %d", lba, a - 150))
    end
  end
  return true
end)
