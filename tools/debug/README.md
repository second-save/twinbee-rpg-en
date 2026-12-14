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

| var | meaning |
|---|---|
| `MAP` | location id (u16 0x801BEF54). Labels: the game's debug warp list (EXE 0x80187320, `LIST` in warp.lua) |
| `X`,`Z`,`Y` | spawn (0x801BEF4C/50/4E). Default: debug-list spot. A spot outside the map's floor = black screen, frozen hero |
| `CHAPTER` | 1..11: chapter flags 0x1FF.. (FUN_80153058), spawn at the chapter start (table 0x80186A98) |
| `FLAGS`,`CLEAR` | story flags `a,b,c-d` (bit array 0x801BEF60) |
| `POS` | log `loc x z` (event coordinates) every n frames; works with `--state-in ... --var NOROUTE=1` too |
| `SLOT`, `WAIT`, `AFTER` | card slot (2), idle frames after the load (1500), extra route `"60 up;6 circle"` |

## scenes.tsv (`.venv/bin/python tools/debug/scenes.py`)
One row per event of each scene file: the map that loads it (`?` = map not found yet) and its trigger, decoded
from the scene's event table: `F24` flag set, `!F24` clear, `x/z` ranges or `box` = walk-in area (hero x/z as
`POS` prints), `talk` = button, `partyN`, `lv(..)`. "sets flags" = what the event's script sets, so the next
event's `F..` requirement tells which scene came before. To fire an event: `MAP` = its location, `FLAGS` = its
`F` flags plus the story flags so far (and none of its `!F`), `X/Z` = a point inside its area on the floor.

Story flags at known points (savestates): p3c outside lab `0-0xf,0x12,0x13,0x2c,0x34,0x1e9`;
p5b plaza `0-0x18,0x1e,0x1f,0x2c,0x34,0x1e8,0x1e9,0x2de`; p6 studio hall: p5b + `0x37,0x38`.

## Proven (cold boot)
- `MAP=1100` (L-1, Wreath Castle Studio hall): work/debug/w0/final.png.
- `MAP=230` Dandelion Town (`22`) + p5b flags at x20000 z6900: Neptune event of s027 fires
  (work/debug/s027/sheet.png).
- Not yet: s092 (L-1 ev0 = `!F24`, box x256..2304 z4096..5120): every spawn tried in that box is off the floor
  (black, frozen); the area is probably reached by walking from the hall's door, or is another zone's coordinates.
