-- TwinBee RPG debug warp (QA only, Lua; the disc is not changed). See tools/debug/README.md.
-- Loads card slot SLOT (default 2 = work/play/p3/card.mcd's field save) from a cold boot, then, when the field
-- init runs (FUN_8014c35c, state 1 of the field task FUN_8014be08), rewrites the save struct before the map loads:
--   MAP   location id (u16 0x801BEF54; the game's own debug list: tools/debug/scenes.tsv)
--   X, Z  hero position (s16 0x801BEF4C / 0x801BEF50; Y = 0x801BEF4E, default 0); default: the debug-list or chapter-table spot for MAP
--   CHAPTER n (1..11): set flag 0xF and the chapter flags 0x1FF..0x200-(n-1) (FUN_80153058 counts them), clear
--         the later ones; MAP/X/Z default to the chapter start (EXE table 0x80186A98)
--   FLAGS "a,b,c-d" story flags to set (bit array 0x801BEF60, FUN_8015327c), CLEAR same syntax to clear
--   WAIT  frames to idle after the load (default 1500); AFTER "60 up;6 circle" = route steps after that
-- Needs emu.py --debugger (exec hook). The run ends when the route ends (or at --frames).
local SLOT_ = SLOT or 2
local LIST = { -- loc = {x, z} from the EXE debug warp menu (0x80187320.., FUN_801588b8)
  [30]={17453,11201},[80]={7886,5712},[90]={9345,16035},[100]={13621,6674},[120]={109,12560},[140]={16990,8752},
  [150]={10606,2478},[160]={9639,12196},[170]={7851,2157},[180]={6949,6725},[210]={9061,6842},[220]={12143,14572},
  [230]={8917,13314},[240]={17869,6292},[270]={11554,12936},[300]={10856,14489},[305]={10856,3737},
  [306]={10856,2201},[307]={10856,14489},[308]={677,1654},[1130]={869,6842},[1155]={5919,7911},[1270]={4123,2787},
  [1000]={4123,2787},[1080]={946,912},[1350]={1332,2218},[1450]={4334,1834},[1160]={2589,3221},[1070]={492,1325},
  [1100]={1359,1763},[1280]={11099,2316},[1040]={3355,1603},[1050]={9275,2371},[1090]={2589,6512},
  [1250]={3357,1603},[1060]={3357,1603},[1490]={3357,1603},[3350]={1534,591},[3480]={673,791},[320]={11433,8707},
  [330]={16133,14206},[370]={863,548},[380]={16298,21606},[301]={29750,7328},[303]={21739,16530},
}
local CH = { -- chapter start: flag, loc, x, z (0x80186A98: flag, loc, x, y, z; y dropped)
  {15,30,19133,10887},{511,30,19133,10887},{510,150,10800,3328},{509,3630,19133,10887},{508,340,6848,21295},
  {507,303,28136,12416},{506,305,6444,8455},{505,30,19133,10887},{504,240,17103,2523},{503,30,19133,10887},
  {502,30,19133,10887},
}

local function parse(s, fn)
  for part in tostring(s or ""):gmatch("[^,%s]+") do
    local a, b = part:match("^(%w+)%-(%w+)$")
    if a then for i = tonumber(a), tonumber(b) do fn(i) end else fn(tonumber(part)) end
  end
end

local map, x, z = MAP, X, Z
if CHAPTER and not map then map, x, z = CH[CHAPTER][2], x or CH[CHAPTER][3], z or CH[CHAPTER][4] end
if map and LIST[map] then x, z = x or LIST[map][1], z or LIST[map][2] end

local m = PCSX.getMemPtr()
local function w16(a, v) a = a & 0x1fffff; m[a] = v & 0xff; m[a + 1] = (v >> 8) & 0xff end
local function r16(a) a = a & 0x1fffff; return m[a] | (m[a + 1] << 8) end
local function flag(i, on)
  local a = (0x801bef60 + (i >> 3)) & 0x1fffff
  if on then m[a] = m[a] | (1 << (i & 7)) else m[a] = m[a] & ~(1 << (i & 7)) end
end

local warped
L.on_exec(0x8014c35c, function()
  if warped then return true end
  L.log(string.format("save loc=%d x=%d z=%d", r16(0x801bef54), r16(0x801bef4c), r16(0x801bef50)))
  if CHAPTER then
    flag(15, true)
    for c = 2, #CH do flag(CH[c][1], c <= CHAPTER) end
  end
  parse(FLAGS, function(i) flag(i, true) end)
  parse(CLEAR, function(i) flag(i, false) end)
  if map then w16(0x801bef54, map) end
  if x then w16(0x801bef4c, x) end
  if z then w16(0x801bef50, z); w16(0x801bef4e, Y or 0) end
  warped = true
  L.log(string.format("warp loc=%d x=%d z=%d", r16(0x801bef54), r16(0x801bef4c), r16(0x801bef50)))
  return true
end)

-- POS=n: log loc and hero x/z (the event-condition coordinates, hero obj +0xC/+0x10) every n frames
local function r32(a) a = a & 0x1fffff; return m[a] + m[a + 1] * 0x100 + m[a + 2] * 0x10000 + m[a + 3] * 0x1000000 end
local function s16(v) return v >= 0x8000 and v - 0x10000 or v end
local function hero()
  local cc = r32(0x801966cc)
  if cc < 0x80000000 then return end
  local o = r32(cc + 0xc14)
  if o >= 0x80000000 then return o end
end
if POS then L.on_frame(function(f)
  local o = f % POS == 0 and hero()
  if not o then return end
  L.log(string.format("f=%d loc=%d x=%d z=%d", f, r16(r32(o + 0x5c) + 0x6c), s16(r16(o + 0xc)), s16(r16(o + 0x10))))
end) end

-- DUMP=n: n frames after the warp write main RAM to <out>/ram.bin (tools/debug/ramscenes.py lists the scenes in it)
if DUMP then
  local t0
  L.on_frame(function(f)
    if not warped then return end
    t0 = t0 or f
    if f == t0 + DUMP then L.dump_ram("ram.bin"); L.log(string.format("f=%d ram.bin", f)) end
  end)
end

-- cold boot -> title Continue -> card 1 -> slot SLOT_ -> field
local route = { {900, "-"}, {1150, "-"}, {6, "down"}, {30, "-"}, {6, "circle"}, {120, "-"}, {6, "circle"}, {150, "-"} }
for _ = 2, SLOT_ do route[#route + 1] = {6, "down"}; route[#route + 1] = {30, "-"} end
for _, s in ipairs({ {6, "circle"}, {120, "-"}, {6, "circle"}, {WAIT or 1500, "-"} }) do route[#route + 1] = s end
for f, k in tostring(AFTER or ""):gmatch("(%d+)%s+([%w+%-]+)") do route[#route + 1] = {tonumber(f), k} end
-- CIRCLE=n: after the route, press circle every n frames until FRAMES (scene tours: mash through dialogue)
-- and shoot f<frame>.png 25 and 55 frames after each press (voiced pages clear themselves before the next press).
if CIRCLE then
  local t0 = 0
  for _, s in ipairs(route) do t0 = t0 + s[1] end
  -- DOWN=n: press down n times before each circle (menus: take option n+1; harmless on plain text pages)
  local d = tonumber(DOWN or 0)
  for _ = 1, math.floor((FRAMES or 6000) / CIRCLE) do
    for _ = 1, d do route[#route + 1] = {4, "down"}; route[#route + 1] = {6, "-"} end
    route[#route + 1] = {6, "circle"}; route[#route + 1] = {CIRCLE - 6 - 10 * d, "-"}
  end
  L.on_frame(function(f) local k = (f - t0) % CIRCLE - 10 * d
    if f > t0 and (k == 25 or k == 55) then L.shot(string.format("f%06d.png", f)) end end)
end
if not NOROUTE then for _, s in ipairs(route) do L.press(s[2], s[1]) end end
