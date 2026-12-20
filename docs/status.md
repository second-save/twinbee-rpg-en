# Status

## 2026-12-13 – phase 1 (recon), text engine cracked
- No existing English patch found (searched 2026-12-13).
- Disc reader/patcher with EDC/ECC (`tools/psxdisc.py`), Ghidra via pyghidra (`tools/gh.py`), headless boot,
  script bytecode/font/window decoded (`docs/re/text.md`).

## 2026-12-14 – engine, extractor, inserter, marker build, scene translation running
- User decisions in docs/decisions.md (pre-approved pipeline, headless QA only, official names, no honorifics).
- `tools/twinbee.tbl` (OCR; look-alike kanji errors possible), `tools/engine.py` (pair cells; button icons
  via opcode 02 → icon cell), `tools/eng.py` (90-symbol alphabet). Cold boot after engine/font changes.
- Scene messages: `tools/scenes.py` (follows the game's relocation), `tools/groups.py` (EXE group entries,
  piece chains; load buffers 0x80042000/0x8005C000, 0x1A000 each = 52-sector cap), `tools/extract.py`
  → `script/ja/sNNN.txt` (2491 messages, roundtrip exact) + `script/ja/names.tsv` (EXE insert strings).
- `tools/insert.py`: per raw piece re-places messages (old spans, then tail) and repoints slots; grows a piece
  by copying its group chain to the end of DATA.DAT (psxdisc grows the file into 2271 blank sectors) and
  updating EXE entries. 3 orphan raw pieces (no EXE entry found) can't grow: insert stops if they overflow.
- `tools/build.py [--marker]`: marker build verified in the intro (work/run/mk2); English pilot s136–s138
  verified in-game (work/run/en1: Warumon/Pastel boxes render cleanly).
- `tools/lint.py [sNNN..]`: 25 cells/row, 4 rows/page incl. header, alphabet, command order (JP passes).
- `glossary.md`, `docs/translation-brief.md`, `script/en/names.tsv`. Batches in work/batches.txt; 19
  translator agents launched on all remaining scene files.
- `tools/textscan.py`: Japanese runs outside scene messages (work/leftover.tsv, ~3600 incl. noise).

- **Scene script fully translated** (19 agent batches + pilot): 2491/2491 messages, lint 0 errors;
  consistency pass done (place names, yen, Cash in, Mint = he, {143c} = "........." silence insert restored).
  Full build: 10 raw pieces grew (+734 DATA sectors of 2271), smoke boot ok, intro + Melora verified (work/run/en2).

- **Single-letter codes + English name entry** (engine.py CAVE at 0x80193F78, unused EXE padding): codes
  8100+c = one letter, filling the half cell a previous single left open; odd runs end with one. Name entry
  overlay (DATA sector 9483) draws them via hook G; grid = A–Z, a–z, punctuation, digits on every page.
  Verified cold boot (work/run/cb1 → nm8 grid, nm9 name accepted, nm10 RAM: name = EF xx codes "Pap0").
  States made before this engine build hang in overlays (old EXE in RAM): re-make states after engine edits.

- **Fixed strings** (menus, items, skills, battle, overlays; `tools/fixed.py`, docs/re/text.md §Other text
  renderers / §Compressed overlays): 903 rows (raw EXE/DATA + 70 inside LZ blobs), 692 unique →
  `script/en/fixed_unique.tsv` → `fixed.py merge` → `script/en/fixed.tsv` → build (in place; LZ blobs
  re-packed with an optimal parse, smaller than Konami's). Font-cell renderers get a **glyph cache**
  (`tools/cache.py`, 849 cells). Options menu verified in English via a cold boot (work/run/m12 f000460).
  2026-12-14: 4 translator agents on work/fx/b0..b3.tsv (unique rows) — merge into fixed_unique.tsv
  (`cat`-free: copy col 5 by id), `fixed.py merge`, `fixed.py check`, build, glossary additions from reports.
- **QA route**: `work/field.mcd` (saved after the intro; copy, never the shared card) +
  `tools/routes/load_field.txt` = cold boot → field in ~2800 frames. Always `--sav work/blank.mcd` or
  `work/field.mcd` (emu.py otherwise writes the shared PCSX-Redux card). `tools/lua/swap.lua` patches RAM
  strings for quick tests (not for glyph-cache text: the font is in VRAM; cold boot).

- Fixed strings merged (732 unique translated, glossary §Menus); memory card screens verified English
  (work/run/f2: “○ OK  × Cancel”). `fixed.py hazards` lists untranslated text using reused cache cells
  (71 left, all noise). Kind `v` rows = VM messages embedded in overlays (`{19}`…, 243 rows, 167 unique,
  dialogue encoding + box rules): translated and merged (166 unique; u0024 garbage left empty); build
  packs 1027 strings in place, boots and loads the field (work/run/f3). Not yet seen in-game: battle,
  item-use and minigame boxes need a route to a battle (walking near the start gave none, work/run/w1).
- 2026-12-15 FMV (docs/fmv.md): 4 STR movies surveyed; only END_WS.STR has Japanese (burned-in staff roll, 23
  cards) → English staff roll via tools/fmv.py (jPSXdec whole-frame replace, cached, build.py patches it; psxdisc
  now skips unchanged Form 2 XA sectors). Songs (OP/ED themes) not subtitled; no spoken dialogue in any movie.
  Seen in engine via tools/lua/movie.lua (first 11 s only); the full roll still needs the real ending.

## 2026-12-15 – v1.0 released
- Title options: サウンド / メッセージスピード buttons were still Japanese (blob 0x11E1EA4) → Sound / Message Speed
  (tools/title.py). Build 991564807bc2, patch release/twinbee-rpg-en.xdelta (sha1 cf2462878705…), round-trip ok.
- Published: github.com/second-save/twinbee-rpg-en, release v1.0 (xdelta + GIF). README media in docs/media.
- Trailer: tools/trailer.py → dist/twinbee-rpg-en-trailer.mp4 (76 s, silent); YouTube text in dist/youtube.txt.
- Still unseen in-game: the scenes listed under "0000." below. Left Japanese: logo subtitle in the profile demo.
- v1.1 (same day): title-blob graphics おしまい (0x129B000), ロード中・・・ / スタートをおしてね (0x129F770) →
  "The End" / "Loading . . ." / "Press Start" (title.py SIGNS). Not referenced directly by the EXE; likely the
  post-ending title, so not seen on screen; boot/title smoke ok (work/media/t2). Build 2102b3967468.

- v1.2 (2026-12-20, player report: field menu/Status numbers blank or garbled): eng.pack_font cleared all 4
  planes of the dialogue-letter block (6dec2e0, red-word fix), wiping plane 0 there = menu Latin, Lv/HP/BP and
  small digits. Now planes 1-2 cleared, plane 0 kept; the red-word junk was the shadow sprite (face CLUT + 0x100
  past palette 15 = no plane-3 CLUT): engine.loop_src uses palette 3 plane 3 (0x3bfc) there. Checked: work/debug/st9
  (menu + Status), tour s122c/s122g/s108/s097b. Menu warp: WAIT>=900 before select (field still loading at 300).
  Build 1782d8c1fd4b.

## Next
0000. 2026-12-15 end (build 9c76334ce550, smoke ok, lint/fixed check 0): shops fixed (EXE LZ overlay copies
   mirrored: fixed.mirror), END_WS.STR staff roll in English (tools/fmv.py, docs/fmv.md; 9 name readings marked ?),
   scene tour (tools/debug/tour.sh, 89+ rows; `tools/debug/tour.sh` re-runs it) read: all found bugs fixed
   (red-word junk, name/dot gaps, quote gaps, icon gaps, nested quotes, s097 save prompt). Header/body colours now
   match JP (green/blue). Unreached: s094, s120, s131 (flying), s100a, s102, s103, s109, s123/s128 events,
   s122e/k/l/n, fortune-teller EXE messages (translated, unseen), the real ending (credits only checked decoded).
   Release (xdelta + README) only on the user's go-ahead.
000. 2026-12-15 debug warp (tools/debug/README.md): warp.lua = cold boot + card slot 2 + MAP/X/Z/CHAPTER/FLAGS
   written at the field init (loc 0x801BEF54, pos 0x801BEF4C, flags 0x801BEF60); scenes.tsv = scene file -> map loc +
   event triggers (flags, walk-in box). Proven: L-1 hall, Tulip Village (loc 230, not Dandelion) s027 Neptune event.
   Later 2026-12-15: rooms are separate loc ids (s092 = MAP=1123, shot whole incl. battle + WinBee); exits.py reads a
   map's door records (interiors 3000-3630); ramscenes.py maps scenes per loc (scenes.tsv '?' rows 181 -> 116);
   Tulip inn shot + saved: work/debug/tulip-inn.mcd slot 1; s105 shot. Open: shops (s032 NPC not found), s093/s094,
   s096-s104, s120, flying-map events (s131), ending/credits (not text: no credits strings in the script; likely
   graphics or a movie).
00. 2026-12-14 late (build 887bc20c27df): small-font menus, field tabs, money label, defeat prompt, minimap
   font clash (letters now plane 3 u128 v184), hero-name spacing, stale PEND all fixed. Playtests p4/p5
   (work/playtest/p4, p5, p5b): Crab Train → Dandelion Town Stn. → Wreath Castle Studio (p5b/0028.sstate,
   party of 3; p5b/0019 plaza). The 3-Heavy road encounter is unwinnable solo (p5b used work/play/hpin.lua).
   Not reached yet: Dandelion Town shop/inn, later chapters. No card save past the lab yet (savestates only).
   Later: empty dialogue boxes fixed (insert_names zeroed the CLUT pairs + text-speed table at 0x8017E268;
   d047e5e). Level-up line spacing fixed. p6 (work/play/p6/0033.sstate, inside Wreath Castle Studio after the
   2nd robot fight): the story sends the party back into the studio (s092 robot in the fog, Puppeton) — next
   scene not found yet. Cosmetic: body text dark grey vs JP dark blue (plane-3 CLUT).
0. DONE 2026-12-14: story pass ch01-07 (verdicts work/qa/story/verdicts, all Important fixed) and polish
   pass (docs/polish.md all ticked). p2 got out of the dig site (exit: south along the right side; route in
   work/play/p2-report.md) to Cinnamon's Lab flashback (p2/0062.sstate); "TwinBe" first-page tag fixed
   (odd names padded). p3 (work/play/p3-report.md): battles + field menu reached from a cold boot
   (p3c: card work/play/p3/card.mcd slot 2; route `play.py work/play/p3c --route`, battles are real-time so
   replays drift after battle 1). Fixed + cold-boot checked: battle result line ("TwinBee : 292 EXP, feels
   stronger.": は/× one-cell rows at SLPM 0x9ebc4/c8, built by FUN_80130e68 + random tails FUN_80131568),
   Jump stat row (cache-cell JP strings like {fb12}{fb13}力 are dropped by the extract filter; scan found
   no other real one). Open (docs/bugs.md): small-font battle menus/lists/status name/Mixer "レベル0";
   field-menu tab texture (ベルパワー..ならびかえ, bold blue graphic like MENU). Fixed + cold-boot checked
   2026-12-14: money label = F-code おかね inside the EXE menu blob (overlay 0x356C, RAM 0x801C556C; its kana
   cells are glyph-cache cells), written by menu_gfx.money with the cache's "Money" codes (work/run/mn3; SLPM
   0xa5ee8 所持金 is the train-ticket window's, FUN_8014fb5c); defeat prompt = dialogue writer, pair codes
   (the `c` flag is gone), {fa93}/{fa94} → “ ” (work/run/df3: cold boot, p3c route 0-11 then idle ~7000
   frames in battle 1 until defeat at ~10800).
1. Decide renderer per non-v row: column 7 `d` = shown by the dialogue writer (pair codes) — battle
   messages (EXE 0x8017F5CC..) are suspects; check in-game.
2. DONE 2026-12-14: small-font (`E` lead) strings: `tools/small.py extract` → script/ja/small.tsv (246:
   battle menus, items, skills, party/enemy names, field item menu, Mixer LEVEL, card slots, sound-test
   titles) → script/en/small.tsv (capitals) → build (narrow 5×7 letters + two-letter cells in unused kana
   cells, renderer advance cave). Cold-boot checked: battle menus/target/lists/status name, field item menu,
   Mixer "LEVEL 0", card slots (work/small/b3, work/play/sm1, sm2). Left: field-menu tabs (ベルパワー..
   ならびかえ, Mixer/Item side tags) are UV sprites into the kana cells, not strings (find their UV table);
   "LOADING、、、" keeps its wide 、. Enemy names are my romanizations (Radi/Caro from the quiz script).
3. Battles and field menu: unreached. Playtest p1 (work/play/p1, 170 steps from work/field.mcd) found no
   exit from the dig site after the Black Fog cutscene (exits/triggers listed in its report, docs/bugs.md);
   no menu button early (start = options, triangle zoom, L1/R1/R2 camera, cross dash). Build a debug warp:
   AREA_ID enum = reversed name list in DATA sector 9374 (btest01..09 = 176..184); find the area variable.
   Save game state = RAM 0x801BED50.. (card 0x2150 = RAM 0x801BED5C; name 0x801BEFF8; SJIS title at card
   0x2004, place たまご); plan: find the area byte (diff two saves / trace the field loader), write 176 into a
   copy of work/field.mcd (mind any checksum), load it -> battle test map. RAM dump: tools/lua/vdump.lua.
   play.py needs `export PCSX_REDUX=$PWD/tools/redux/pcsx-redux`.
4. Still Japanese: the small scaled logo subtitle in the title-idle profile demo (6 px tall, left as is);
   memory card screens now English (CARD SLOT n via tools/small.py: the small font has 0-9 A-Z; Load/Save/
   Delete tags in title.py). Small-font item names: encode in capitals with small.SMALL_MAP once extracted. DONE 2026-12-14 (tools/title.py, cold-boot checked): title buttons, logo
   subtitle, name-entry buttons (ABC/ABC/Del), name pop-up (fixed.tsv rows), intro line.
   Intro route: cold boot, play.py circle steps; the Melora choices need down+circle three times
   (s137: 何もしない first), then "All right" is the FIRST option (down there = refuse = loop).
5. Reviewer pass of the scene script; `{12}` header colour (green in JP) lost — writer uses plane-3 CLUT.

## Open questions for the user
None (docs/decisions.md).
