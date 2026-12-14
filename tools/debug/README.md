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
`POS` prints), `entry` = runs once when the room loads (op 0xD; was mislabelled `talk`), `partyN`, `lv(..)`. "sets flags" = what the event's script sets, so the next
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
- Shop (3120, parent 270, s032): the talk object is an invisible spot behind the counter (896,1792) that the
  hero cannot reach; with flag 0x30 clear it only runs op 4 (no shop). Shot with
  `--script tools/debug/talk.lua --var TALK=0x801a87f8 --var TALKF=3400 --var FLAGS=0x30 --var MAP=3120 --var X=1305
  --var Z=450 --var WAIT=600` + `AFTER` from work/debug/shop_route.txt: buy list (work/debug/shop1), Buy/Sell/Cash
  in fruit/Quit menu + fruit list (shop2A), Sell (shop2D), "Just looking" (shop2B); JP references shop1jp, shop2Ajp
  (same command on rom/twinbee.cue). Buying above your money gives no message.
- Dandelion Town inn (3070): `MAP=3070 X=817 Z=495 AFTER='30 right;10 -;180 up;10 -;16 right;10 -;80 up;10 -'` +
  circle every 90 frames (work/debug/inn80s: Stay/Don't stay/Save, card screens; the green "Save Slot" NPC on the
  way says "Insert a memory card.", work/debug/inn80_30). `TALK=0x801a87f8` (talk.lua) opens it from the door.
- s093 (control room 1124, Man): `MAP=1124 X=1964 Z=405 FLAGS=<p6>,0x26` + talk.lua `TALK=0x801a87f8 TALKF=3200`
  (work/debug/s093b). Without 0x26 the same object starts a battle (work/debug/s093).

## Talk objects (`tools/debug/objects.py work/debug/X/ram.bin`, `tools/debug/talk.lua`)
A scene's NPCs/objects are its header+4 table; objects.py prints each with the live object (address, x/z) whose
+0x70 holds its talk list and the conditions of each talk event (`op:arg`, 1 = flag set, 2 = clear). talk.lua
`TALK=<obj> TALKF=<frame>` makes the game talk to it once (slot 0x801ACE18, checked at 0x800e8d2c), wherever the
hero stands. Object addresses repeat between runs of the same warp (first object of a room = 0x801a87f8).
`TALKS="0x801a87f8,0x801a88d8"` talks to each object in turn, `TALKD` (900) frames apart.

## Scene tour (`tools/debug/tour.sh [NAME..]`, rows in `tools/debug/tour.tsv`)
One cold-boot warp run per row (`NAME <tab> FRAMES <tab> warp.sh args`), 5 at once (`JOBS=n`), into
work/debug/tour/NAME/. `CIRCLE=90` (warp.lua) mashes circle after the route and shoots 25 and 55 frames after each
press; `tools/debug/boxsheet.py DIR OUT.png` crops the magenta-bordered text box of each shot and keeps one crop per
page of text (12 per sheet: NAME.png, NAME_2.png..; frame list in NAME.txt). Re-run the whole tour on a new build.
- Flag-only events (no box/entry, e.g. s108 `Ff3`) run as soon as the room loads with those flags.
- `DOWN=n` (warp.lua): press down n times before each circle, so menus take option n+1 (choice-branch rows
  `NAMEb`/`NAMEc` = DOWN=1/2).
- **The scene runs per room, not per location group** (FUN_800e8788): the hero object (*0x801ACE04) word 0x17
  = current room object, whose +0x34 = the scene base handed to the scene loader on entering. A map's rooms are
  sub-ids chained by +0x48/+0x4C (3350 NAK000 = 3350 s105, 3351 s106, 3354 s107, others no events) and each
  sub-id works as `MAP`. `tools/debug/rooms.py work/debug/X/ram.bin` (warp DUMP) lists them with their scene
  (matched by the first event's cond+script bytes of the original DATA; twins print `s132/s135/s136`).
  Found: 1040 s097 (1050 has no events), 1280 s098, 1290 s099, 1300 s100, 1310 s101, 1320 s102, 1330 none
  (s103 elsewhere), 1090 s109, 1060 s122, 3560 s117 (3510/3520 none), 301 s123, 302 s128, 303 s131 + 3420
  s132(/s135/s136 twin) + 3470 s133, 304 s134 + 3370/3450 (s135/s136 twins), 3390 none, 3410 s125/s129,
  3430 s124/s130, 3460 s127.
- Event text lives in few events: many scenes (s123-s136) are mostly NPC talk (objects.py + talk.lua TALKS);
  s098 ev0 (`F2f`) runs without text.
- A location loads a scene group (several sNNN in RAM); the room's own scene is the one objects.py finds live
  objects for. Rooms found 2026-12-15 (scan: warp DUMP + ramscenes/objects): M-1 sub-rooms 1290 s099, 1300 s100,
  1310 s101, 1320 s102, 1330 s103, 1340 s104; 1260 (R-1 room 2) s118 s119; 310 s110-s112 group; 3490 s110,
  3530 s115, 3540 s111, 3550 s112, 3560 s117; 3370 s135, 3380 s124, 3400 s125, 3410 s129, 3430 s130, 3440 s126,
  3450 s136, 3460 s127; 302/304 (T18/T24 rooms) s123-s136 groups, 304 = s134's objects.
  Interior spawns (exits.py on 340/301/302): 3490 1125,315; 3510 1035,315; 3540 1170,450; 3550 1170,360;
  3560 484,1755; 3380 495,405; 3390 495,450; 3400 1856,450; 3370 506,315.
- Not located yet: s094 (WinBee after the fog), s096 (Pastel's bath, flags 135-139 of s084/s042), s120 (Dragon
  Heads), s103 (not 1330; check rooms.py on more maps); scanned without a hit: 30-410 step 10, 1000-1600 step 10, 3000-3720 step 10, 1161-1169,
  1181-1189, 1351-1359, 3631-3639.
