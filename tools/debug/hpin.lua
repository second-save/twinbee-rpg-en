-- QA cheat (Lua only): keep the party's battle HP full (actor structs 0x801C2D1C + k*0xC4: max u16, cur u16, k=0..2).
-- ONEHIT=1: also drop the other actor slots (k=3..9, enemies) to 1 HP, so one hit wins.
local m = PCSX.getMemPtr()
L.on_frame(function()
  for k = 0, ONEHIT and 9 or 2 do
    local a = 0x1c2d1c + k * 0xC4
    local mx, hp = m[a] + m[a + 1] * 256, m[a + 2] + m[a + 3] * 256
    if mx >= 1 and mx <= 9999 and hp > 0 then
      if k < 3 and hp < mx then m[a + 2] = m[a]; m[a + 3] = m[a + 1] end
      if k >= 3 and hp > 1 then m[a + 2] = 1; m[a + 3] = 0 end
    end
  end
end)
