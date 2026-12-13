-- Replace byte patterns in PS1 RAM wherever they appear (overlays loaded before a savestate keep old text):
--   emu.py ... --script tools/lua/swap.lua --var 'SWAP_FILE="/abs/path/swap.txt"' [--var SWAP_EVERY=30]
--   (emu.py pastes --var values verbatim into Lua: strings need their own quotes)
-- swap.txt: one "orighex newhex" pair per line (same length), made by tools/fixed.py swapfile.
local ffi = require("ffi")
local pairs_ = {}
for line in io.lines(SWAP_FILE) do
  local a, b = line:match("^(%x+)%s+(%x+)")
  if a then
    local function unhex(h) return (h:gsub("..", function(x) return string.char(tonumber(x, 16)) end)) end
    pairs_[#pairs_ + 1] = {unhex(a), unhex(b)}
  end
end
local every = SWAP_EVERY or 30
L.on_frame(function(f)
  if f % every ~= 1 then return end
  local mem = ffi.cast("uint8_t*", PCSX.getMemPtr())
  local ram = ffi.string(mem, 0x200000)
  for _, p in ipairs(pairs_) do
    local i = 1
    while true do
      local s = ram:find(p[1], i, true)
      if not s then break end
      for k = 1, #p[2] do mem[s - 2 + k] = p[2]:byte(k) end
      i = s + #p[1]
    end
  end
end)
