# Debug warp (QA only)

Lua only; the release build is not touched. Cold boot → title Continue → card slot → the field, then the field
init hook (FUN_8014c35c) rewrites the save struct before the map loads.

```
S=~/.claude/skills/translate-retro-game/scripts; R=$PWD/tools/redux; cp work/play/p3/card.mcd work/debug/card.mcd
.venv/bin/python $S/emu.py build/twinbee.cue --out work/debug/X --emu $R/pcsx-redux --bios $R/openbios.bin \
  --sav work/debug/card.mcd --debugger --route-str "1 -" --script tools/debug/warp.lua \
  --var MAP=230 --var X=20000 --var Z=6900 --var "FLAGS='0-0x18,0x1e,0x1f,0x2c,0x34,0x1e8,0x1e9,0x2de'" \
  --var POS=300 --var WAIT=900 --shots 3000,3400
```
(`--route-str "1 -"` only satisfies emu.py; warp.lua queues the load route itself. ~25 s per run.)
Short form: `tools/debug/warp.sh NAME [emu.py args]` (same command, out dir work/debug/NAME, fresh card copy;
`CARD=path` env for another card). Runs can go in parallel (4-7 at once worked). From a savestate made by a warp
run: `tools/debug/warp.sh NAME --state-in work/debug/X/end.sstate --var NOROUTE=1 --route-str "20 left;6 circle"`.
Battles: `--script tools/debug/hpin.lua --var ONEHIT=1 --mash 60 --mash-key circle` (party HP pinned, enemies at
1 HP; circle mashing wins).

| var | meaning |
|---|---|
| `MAP` | location id (u16 0x801BEF54). Labels: the game's debug warp list (EXE 0x80187320, `LIST` in warp.lua) |
| `X`,`Z`,`Y` | spawn (0x801BEF4C/50/4E). Default: debug-list spot. A spot outside the map's floor = black screen, frozen hero |
| `CHAPTER` | 1..11: chapter flags 0x1FF.. (FUN_80153058), spawn at the chapter start (table 0x80186A98) |
| `FLAGS`,`CLEAR` | story flags `a,b,c-d` (bit array 0x801BEF60) |
| `POS` | log `loc x z` (event coordinates) every n frames; works with `--state-in ... --var NOROUTE=1` too |
| `SLOT`, `WAIT`, `AFTER` | card slot (2), idle frames after the load (1500), extra route `"60 up;6 circle"` |
| `DUMP` | n frames after the warp, write RAM to `<out>/ram.bin`; `tools/debug/ramscenes.py <ram.bin>` lists the scene files in RAM (current map's group + leftovers of the card's map, e.g. s075 s108) |

Event coordinates = hero world position (s32 obj+0x30/+0x38, also 0x80199EEC/F4) + a per-room origin (L-1 hall:
+2265, +1950). Writing the hero position from Lua does not teleport (the collision step FUN_800e9fa4 restores it). Rooms of a map are separate location ids: L-1 = 1100 hall, 1110, 1121, 1122, 1123 (stage room with
Puppeton, floor at x 896 z 4864 = s092's box), 1124 (ON AIR control room); 1101-1109, 1111-1119 do not load. A void
spawn usually means the box is in another room id of the same map: scan ids (`--var MAP=$id --var POS=300`, valid
= POS lines in log.txt) at the box's coordinates.

## scenes.tsv (`.venv/bin/python tools/debug/scenes.py`)
One row per event of each scene file: the map that loads it (`?` = map not found yet) and its trigger, decoded
from the scene's event table: `F24` flag set, `!F24` clear, `x/z` ranges or `box` = walk-in area (hero x/z as
`POS` prints), `talk` = button, `partyN`, `lv(..)`. "sets flags" = what the event's script sets, so the next
event's `F..` requirement tells which scene came before. To fire an event: `MAP` = its location, `FLAGS` = its
`F` flags plus the story flags so far (and none of its `!F`), `X/Z` = a point inside its area on the floor.

Story flags at known points (savestates): p3c outside lab `0-0xf,0x12,0x13,0x2c,0x34,0x1e9`;
p5b plaza `0-0x18,0x1e,0x1f,0x2c,0x34,0x1e8,0x1e9,0x2de`; p6 studio hall: p5b + `0x37,0x38`.

## Exits and interiors (`tools/debug/exits.py work/debug/X/ram.bin [3000-3999]`)
A map's exits sit in its loaded data as 16-byte records `[0, ?, 0, 0, x, ?, z, loc]`; x/z = the spawn in the
destination, so `MAP=loc X=x Z=z` lands on the floor inside. Interiors are locs 3000-3630 (scan:
work/debug/scan/<loc>, scenes per loc now in scenes.py LOCS). 80 = Dandelion Town: 3030 (house, s054 s055),
3060 (s052 s053), 3070 (inn, two doors 817,495 / 3202,495). 230 = Tulip Village (not Dandelion; `22` is only the
debug label): 3260 3280 3290 3300 3310 3320 3330 (inn) 3350. 270: 3110 3120 3150 3160. 1100 hall: 1110, 1120, 1124.

## Proven (cold boot)
- `MAP=1100` (L-1, Wreath Castle Studio hall): work/debug/w0/final.png.
- `MAP=230` Tulip Village + p5b flags at x20000 z6900: Neptune event of s027 fires (work/debug/s027/sheet.png).
- s092 (Puppeton, battle, WinBee): `MAP=1123 X=1280 Z=4600 FLAGS=<p6>` + hpin ONEHIT + mash circle; then from
  work/debug/s092s/end.sstate `--route-str "20 left;10 -;8 up;10 -;6 circle..."` talks to WinBee (work/debug/s092t).
- Tulip Village inn (innkeeper, Stay/Don't stay/Cash in, Save/Don't save choices, card save screens): `MAP=3330 X=484 Z=1755` +
  `AFTER='40 up;10 -;60 right;10 -;20 up;10 -;6 circle;120 -...'` (work/debug/inn). It saved into slot 1:
  **work/debug/tulip-inn.mcd** (slot 1 = Tulip Village inn, slot 2 = the p3 field save). Continue from it:
  `CARD=work/debug/tulip-inn.mcd tools/debug/warp.sh X --var SLOT=1` (no MAP) -> loc 3330.
- s105 (NAK000 3350, Pastel caught): `MAP=3350 FLAGS=<p5b>,0x145`, ev0 at X=2300 Z=250, ev1 at X=2800 Z=500
  (work/debug/s105, s105b).
- CHAPTER=n starts (loc, scenes in RAM): 1,2,8,10,11 -> 30; 3 -> 150 (s013 s025); 4 -> 3630 (s042 s044);
  5 -> 340 (s114-s117); 6 -> 303; 7 -> 305 (loc reads 0: loading); 9 -> 240 (s028).
- CHAPTER=6 spawns over the sea (303 is a flying map): s131's box needs flying north, not done.
- Shops: not found. No counter/shopkeeper in the interiors above reacted to circle; s032 (Old Guy "Welcome!" /
  "Just looking, huh") is the shop text, in 3120/3140/3160 (parent 270), NPC not located.
