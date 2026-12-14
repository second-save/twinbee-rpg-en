# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2026-12-14 playtest - twinbee.cue sha1 901e8c2fafb1
Evidence: `work/playtest/p1/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0001 - text - memory card load screen - top-right tag "ロード" and slot buttons "メモリーカード差込口1/2" still Japanese (graphics)
- [x] (fixed 2026-12-14, en_bytes fills the half cell after colour codes; work/run/hl) step 0020 - text - Digger 2 choice - inserted name gets extra spaces: "I'm looking for  TwinBee ." / "I need to talk to  TwinBee." (double space before, space before period)
- [x] (fixed 2026-12-14, same) step 0022 - text - Digger hint - same name-insert spacing: "lookin' for TwinBee  and pals? / Then head to  Dr. Cinnamon's Lab." (likely every {11xx} insert pads with spaces)
- [x] (not a bug: the Japanese option is the misspelling シイソビー for ツインビー) step 0020 - text - Digger 2 choice (s041 m004) - typo in the script: second option reads "I need to talk to TvvinBee." (script/en/s041.txt has literal "TvvinBee")
- [x] (fixed 2026-12-14: insert_names zeroed the text-speed table 0x8017E278 past the name pool; pool now ends 0x8017E268; cold boot work/run/eb_fix types s138 m004 without input) (same commands as the Japanese: the page starts with {70xxxx}, probably a portrait/voice cue the game waits on; compare with the JP build) step 0007-0010 - wording - every dialogue page - box opens showing only the speaker name ("Digger 1") and stays empty until circle is pressed; each page needs two presses. Verify against the JP build (may be original behaviour or a writer-hook side effect)
- [x] (p3: new saves show "Cinnamon Lab") (work/field.mcd was saved by an early build; re-check with a save made on the current build) step 0002 - text - load screen - save file 1 subtitle shows "rgmyVo" (probably the save's location/name field drawn with the wrong table; save made on an older build?)

## 2026-12-14 playtest - twinbee.cue sha1 901e8c2fafb1
Evidence: `work/playtest/p2/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [x] (fixed: odd names padded to a full pair in insert_names; verified p2 step 31-34 replay) step 0034, 0062 - text - dialogue name tag - TwinBee's speaker tag is cut to "TwinBe" on the first page of some messages (fixed.tsv DATA 0x6dd910 "Bee? What was I...?"; s138 "Bee...! Bee-bee?!"); later pages in the same message show "TwinBee" in full - "TwinBe"
- [x] (stale build; script says Big sis) step 0009-0010 - text - station plaza, Fieren to Morte (s028 m002/m004) - the QA build shows "I'm sure, Morte , sis." and "Morte, sis..." where the script now says "Big sis" (work/qa build 08:41 predates the 08:49/08:58 script edits); re-check on a fresh build - "Mm-hm. I'm sure, Morte , sis."
- [ ] step 0000-0003 - wording - dig site after the Black Fog - the way out is very hard to find: from the start spot, the exit is a narrow canopy-covered path on the right side heading screen-down (south) to the Crab Train station (pad, default camera, cross held, 40 frames each: up+left, down x4, right, down+right x2, right x2); Map Display "On" shows no map here. Two blind playtesters missed it (route: see p2 log steps 0001-0003)

## 2026-12-14 playtest p3 (flashback, from p2/0062.sstate) - twinbee.bin sha1 9ce48ba2d067
Evidence: `work/playtest/p3/0014.*`, presses in `log-p3.tsv` (session work/play/p3).

- [x] (fixed) step 0014 - wording - TwinBee at the lab barrier (flashback return) - "get in the shield" reads oddly; "get through the shield" - "Bee?! I can't get in the shield! Doctor! Dr. Cinnamooon!!"

## 2026-12-14 playtest p3c (cold boot, Continue slot 2 "Cinnamon Lab" of work/play/p3/card.mcd) - twinbee.bin sha1 9ce48ba2d067
Evidence: `work/playtest/p3/NNNN.png|.sheetK.png|.<state>` (all steps except 0014), presses in `log.tsv` (session work/play/p3c).

- [x] (fixed: dialogue writer after all, pair codes + “ ” for {fa93}/{fa94}; cold-boot defeat work/run/df3/box.png) step 0080 - text - defeat prompt after losing a battle (DATA 0x135cda0, "...Are you giving up?" / "Don't give up" / "Give up") - all three lines drawn as broken glyph fragments, unreadable; the player has to guess which option continues - "┼┼┼ ˩˩ ˥ ˩ ..."
- [x] (fixed: は/× rows + tails, "TwinBee : 292 EXP, feels stronger." cold-boot checked) step 0023, 0075-0076 - text - battle result messages - a stray "j" (probably the cell of the particle は) after the name, and the EXP amount sits between name and verb: "TwinBee  j305 gained EXP." / "TwinBee  j801 grew up a bit." / "TwinBee  j is now Lv2!" (want e.g. "TwinBee gained 305 EXP.", "TwinBee is now Lv2!")
- [x] (fixed: small.py narrow font + two-letter cells, cold-boot checked work/small/b3, work/play/sm1-sm2) step 0011, 0015-0016 - text - battle command menus (small font) still Japanese: "だれが" / "ツインビーが" / "オート", "どうする" / "たたかう" / "ベルパワー" / "アイテム" / "きょうりょく", target menu "だれに" / enemy name "ラディ"
- [x] (fixed: small.py narrow font + two-letter cells, cold-boot checked work/small/b3, work/play/sm1-sm2) step 0020, 0054 - text - battle skill/item lists (small font) still Japanese: "どれを" / "ピコハンマー" (field menu shows "Piko Hammer"), item "みかんジュース" (field menu shows "Orange Juice"); the description box beside them is English
- [x] (fixed: small.py narrow font + two-letter cells, cold-boot checked work/small/b3, work/play/sm1-sm2) step 0011 - text - battle status panel - character name still Japanese: "ツインビー" (Lv/HP/BP fine)
- [ ] step 0030 - text - field menu (select) - the six command tabs are Japanese: "ベルパワー" / "アイテム" / "ミキサー" / "つよさ" / "せってい" / "ならびかえ" (header "MENU" is English)
- [x] (fixed: the label is おかね in the EXE menu blob, not SLPM 0xa5ee8; glyph-cache "Money", cold-boot work/run/mn3/money.png) step 0030 - text - field menu money panel - label above the yen amount is garbage: "ocwhC" (should be "Money", fixed.tsv SLPM 0xa5ee8)
- [x] (fixed: row added, cold-boot checked) step 0038 - text - Status (つよさ) page - second stat reads "Jumpev": DATA 0xff5794 (fb12 fb13 f410, JP ジャンプ力) is untranslated and its reused cache cells draw stale letters; want "Jump"
- [x] (fixed: small.py narrow font + two-letter cells, cold-boot checked work/small/b3, work/play/sm1-sm2) step 0036 - text - Mixer page - level tag still Japanese: "レベル0"
- [x] (fixed) step 0028 - wording - TwinBee after the name prompt (s024 m?, line 146) - double space where {84ff020007} sits: "so we'll take the Crab Train!  Tickets, bee!"

## 2026-12-14 playtest p4 (cold boot, Continue slot 2 of a copy of work/play/p3/card.mcd) - twinbee.bin sha1 c4477ab59c93
Evidence: `work/playtest/p4/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv` (session work/play/p4).

- [x] (fixed: the field minimap (Map Display On) is drawn into u<128 v48..127 of every font plane, over our letters; letters moved to plane 3 u128.. v184..; train checked from a poked 0088 state, work/run/trpoke2) step 0091-0101, 0111 - text - Crab Train ride (Mt. Niko Niko Stn. -> Dandelion Town Stn.) and everything after it - the dialogue font is corrupted from the first train page on: speaker tags (Morte, Fieren, TwinBee, the hero) and every line, including the hero's choice box, are drawn as broken glyph fragments; it persists after arriving in Dandelion Town (0100-0101) and in the defeat prompt (0111, cold-boot-fixed earlier). Reproduced in one continuous emu.py run from 0088.sstate (circle, ~1600 frames), so not a savestate artefact. Field menu (glyph cache) and the ticket window just before boarding (0088) are fine: the train scene probably reloads an unpatched font into VRAM - "E']]" / "-┼┼┼┼┼┼|"
- [ ] step 0012 - wording - battle result line, random tail - verb missing - "TwinBee : 262 EXP more mature."
- [ ] step 0033 - wording - Settings, Message speed - 一気に (whole page at once) shown as "Turbo", which reads as just faster than Fast; "Instant" says what it does - "Fast  Normal  Slow  Turbo"
- [ ] step 0086-0088 - text - Mt. Niko Niko station hall - the fare/route board on the wall and the ticket-machine labels are Japanese textures (ニコニコ山駅 ... タンポポタウン) - (graphic)
- [ ] step 0051-0086 - wording - Cinnamon Lab area - the station (hexagonal building on the cliff, east of the lab) is hard to reach: its ramp starts from the sand below the canyon, south-east side; no sign or NPC points to it after TwinBee says "we'll take the Crab Train" (route: p4 log 0085-0086)

## 2026-12-14 playtest p5 (cold boot, Continue slot 2 of a copy of work/play/p3/card.mcd, Map Display On) - twinbee.bin sha1 f8fdd4e47ecc
Evidence: `work/playtest/p5/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv` (session work/play/p5).
Font move re-check: dialogue readable with the minimap on through the whole Crab Train scene (0012-0020), Dandelion
Town Stn. arrival (0021-0026) and the defeat prompt after the 3-Heavy battle (`defeat-0045.png|.sheet1.png`; that
step was undone, so the shot is kept under this name).

- [x] (fixed: text after {c1}/{1400} starts with single letters up to the first space (insert.en_bytes); "I'm Pap0." checked) step 0014-0015, 0025 - text - hero name inserted in dialogue (s088 m001/m002 Crab Train; town arrival) - a space follows the 4-letter hero name "Pap0" before punctuation (even length, so not the odd-pair pad); also p5b step 0017 "Pap0 , let's go together." - "That's right. I'm Pap0 ." / "......Pap0 ...?" / "Let's go, Pap0 , bee!"
- [x] (fixed: "Dandelion Town, let's visit...") step 0018 - text - Crab Train, TwinBee (s088, line ending "Madoka's shop!") - the full third line runs into the page-advance icon: the "!" sits under it - "Dandelion Town station, let's visit Madoka's shop!"

## 2026-12-14 playtest p5b (from p5/0044.sstate, card = p5's, HP-pin cheat work/play/hpin.lua) - twinbee.bin sha1 f8fdd4e47ecc
Evidence: `work/playtest/p5b/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv` (session work/play/p5b).
Text through Wreath Castle Studio (s090) readable with the minimap on.

- [x] (fixed: stale PEND - S now also requires the pending cell's 2nd half blank (engine.py); cold-boot regression ok, s090 itself not re-seen) step 0025 - text - Wreath Castle Studio, Morte after Fieren faints (s090 m003, 2nd page) - last letter dropped: the script has "no different." but the box shows - "That's all. Otherwise we're no differen."
- [x] (waived: odd names are padded to a full cell (needed by the writer); minor) step 0028 - text - battle result lines - spacing before the colon depends on the name length - "Morte : 194 EXP earned." / "Fieren: 299 EXP, grew up!"
- [x] (waived: "X lay here." is grammatical and the slot is 16 bytes) step 0004 - wording - item found after a battle (fixed.tsv SLPM 0x9eca4 が落ちていた) - reads oddly; e.g. "Found Orange Juice." / "Orange Juice was lying here." - "Orange Juice lay here."
- [ ] step 0005-0020 - wording - Dandelion Town Stn. -> Wreath Castle Studio - the route is hard to find: road east from the station junction (3-Heavy fixed encounter, ~unwinnable solo at Lv2: p4 and p5 lost it), long road south, east to the sisters (they join), north to a white plaza; the studio entrance is a stone arch left of the road just below the plaza (from p5b 0019: down 40, left 60, up+left 120); the stairs/terrace and palms around the plaza are dead ends, and the stairs down from the first plaza junction end at boulders

## 2026-12-14 playtest p6 (from p5b/0019.sstate, old engine in RAM; card = copy of p5b's; hpin.lua) - twinbee.bin sha1 887bc20c27df
Evidence: `work/playtest/p6/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv` (session work/play/p6).
Route: after s090 the station road is closed by a forced scene (Morte: "...we're heading to Dandelion Town's...
Wreath Castle Studio...", `station-junction.sstate`): the story continues inside the studio (s092), so Dandelion
Town shop/inn/guest book were not reachable; no card save made. Hero x/y/z logger: `work/playtest/p6/pos.lua`.

- [x] (fixed 2026-12-14: insert_names zeroed the text-speed table 0x8017E278 past the name pool; pool now ends 0x8017E268; cold boot work/run/eb_fix types s138 m004 without input) step 0002-0004 - text - dialogue boxes (Wreath Castle Studio s090 first page; same at the station fork, work/playtest/p6/emptybox-junction.sheet1.png, and the unconscious man in the studio's ON AIR room) - the box opens with only the speaker tag and stays empty (0002-0003: 420 frames) until circle is pressed; then the whole page appears at once (p5b/0022 shows the same). Seen only from a savestate with the old engine in RAM: check from a cold boot before fixing - (empty box, "Morte")
- [ ] step 0032 - text - battle result, level-up line (evidence work/playtest/p6/levelup-0032.sheet1.png; the session step itself was undone and replaced) - two spaces after "Level" and after the colon - "TwinBee :  Level  4 now!"

## 2026-12-15 playtest p7 (from p6/0033.sstate + current build's insert pool poked into RAM; card = copy of p6's; hpin3.lua) - twinbee.bin sha1 4bec8c04574a
Evidence/route: `work/playtest/p7/report.md`, states 0055 (hall west ramp), 0057 (pink corridor), 0063 (Radio
Studio room), 0075 (marble dead end, tan floor plate). No new text issues; s092 trigger still not found, no save
point reached, no card save. The p6 "Level  4" double spaces still show from this savestate only because the EXE
string in RAM is the old build's (fixed.tsv already has "Level"); recheck from a cold boot.

## 2026-12-15 debug warp (cold boot, build 4bec8c04574a)
- [ ] s092 Puppeton battle result (work/debug/s092/text2.png, f006000) - text - item found line has two spaces before "found" - "Hammer Chip A  found!"

## 2026-12-15 warp QA (cold boot, build fbedf60e0317; routes in tools/debug/README.md; JP references from rom/twinbee.cue with the same warp)
- [x] shop 3120 (s032), menu after "Welcome!" (work/debug/shop2A/z1.png f003660; JP work/debug/shop2Ajp/z1.png) - text - the 4-option menu かう/うる/フルーツ換金/やめる is garbage; fixed.tsv only has the 2-option variants (DATA 0x11b60d8, 0x11b60f4) - "h%"m%" / "h%m%n," / "h%qUqxixqCf Ru" / "h%nynwn," - FIXED: the shop overlay the game loads is the LZ blob at EXE 0x55768 (RAM 0x801C0000); DATA 0x11b3000 is an unused raw copy that fixed/small rows patched. build.py now re-packs changed raw copies into their EXE blobs (fixed.mirror); verified work/debug/qa_menu, qa_buy, qa_sell
- [x] shop 3120 buy/sell screens (work/debug/shop1/z1.png f003890 f004090; JP work/debug/shop1jp/z1.png; sell work/debug/shop2D/z1.png) - text - labels garbled although fixed.tsv/small.tsv translate them (DATA 0x11b6164 おかね Money, 0x11b616c ごうけい Total, small 0x11b615d いくつ AMOUNT): the shop renderer draws other cells - "blocC" (Money), "Fusnfu" (Total), "QLIGS"-like (AMOUNT) - FIXED: the shop overlay the game loads is the LZ blob at EXE 0x55768 (RAM 0x801C0000); DATA 0x11b3000 is an unused raw copy that fixed/small rows patched. build.py now re-packs changed raw copies into their EXE blobs (fixed.mirror); verified work/debug/qa_menu, qa_buy, qa_sell
- [x] shop 3120 fruit cash-in list (work/debug/shop2A/z1.png f004020; JP -ぜんぶ-) - text - last row (sell all) shows Japanese + garbage - "c ぜw!ぶc" - FIXED: the shop overlay the game loads is the LZ blob at EXE 0x55768 (RAM 0x801C0000); DATA 0x11b3000 is an unused raw copy that fixed/small rows patched. build.py now re-packs changed raw copies into their EXE blobs (fixed.mirror); verified work/debug/qa_menu, qa_buy, qa_sell
- checked, no bug: shop buy list names/prices/descriptions (shop1), sell (shop2D), "Thank you very much." / "...Just looking, huh..." (shop1/z2.png, shop2B/z1.png); Dandelion inn choices + card screens (work/debug/inn80s/z1.png, z2.png); s093 Man + choice (work/debug/s093b/z1.png, z2.png)

## 2026-12-15 scene tour (cold boot, build ce4ef461191b; tools/debug/tour.sh rows in tools/debug/tour.tsv; sheets work/debug/tour/NAME.png = text-box crops, frame numbers on the left)
- [x] (fixed: {62}/{63}/{70}/{84} commands no longer break the cell run (insert.QUIET)) s104 Madoka on the Ferris wheel (work/debug/tour/s104.png f003251) - text - gap after the opening quote: `“{6202}...Sorry` draws as "“ ...Sorry" (the {62xx} expression code after “ takes a cell); same order elsewhere? - "“ ...Sorry for dragging you along today."
- [x] (fixed: inner quotes now ‘…’ in 22 scene files) s097 Melora (work/debug/tour/s097a.png f004511) - wording - nested quote uses double marks: "“Bee... “this time,” you said..." (use 'this time')
- checked, no bug: s097a (Melora talk + question menu; circle loops on the first question), s108 (Warumon bomb), s114a sheets 1-2 (Lapis), s116 sheet 1 (TwinBee/Pastel, Renge Island), s121 sheet 1 (Warumon rowing)
- shot, sheets not read yet: s097b s099b s100b s104_2 s110 s111 s112 s113 s114a_3/_4 s114b s114c s114d s115 s116_2 s117c s118_2 s119 s121_2 s122a-d s122f-j s122m s124 s125 s126 s127 s129 s130 s135
- fired nothing (0 text pages; flags/room/spawn wrong): s098 s099a s100a s101 s102 s103 s106(b) s107(b) s109 s117a/b s123 s128 s131 s134a-d s136 s122e/k/l/n s097c

## 2026-12-15 scene tour 2 (cold boot, build a27922a2b04b; same tour, all rows re-run; sheets work/debug/tour/NAME.png)
- [x] (fixed 2026-12-15: glyph block clears all planes; single letters after name/dot inserts to row end; dots inserts as singles; tour re-run ok) s122 Cinnamon (work/debug/tour/s122c.png f003521; also s122c_2.png f005741 "WinBee", "Pastel"; s122g_2.png f004781 and s122h_3.png f005771 "Melora") - text - every word in red (`{2301}…{2300}`) gets black junk glyphs drawn over it, unreadable - "Good heavens... So [Light] isn't with you right now?"
- [x] (fixed 2026-12-15: glyph block clears all planes; single letters after name/dot inserts to row end; dots inserts as singles; tour re-run ok) s122 Cinnamon (work/debug/tour/s122d_2.png f005231; also s122g_2.png f005771, s122h_3.png f006761) - text - extra blank cell after the player name `{1400}` before a comma (not before "." / "...") - "Pap0,  is it?", "Pap0,  r-really, bee?"
- [x] (fixed 2026-12-15: glyph block clears all planes; single letters after name/dot inserts to row end; dots inserts as singles; tour re-run ok) s110/s111/s112/s124/s126 hero "..." (work/debug/tour/s110.png f003431, s124.png f003431) - text - `“{143c=?}...”` draws as "“ ......... ...”": gap after the opening quote and between the engine dots and "..." (the {143c} insert after “ still breaks the cell run)
- [ ] s100 Gabriel (work/debug/tour/s100b.png f003851) - text - gap after the opening quote: `“{03}You should...` draws "“ You should have stayed quiet..." ({03} takes a cell; add it to insert.QUIET or move it before “)
- [ ] s097 chapter end (work/debug/tour/s097b.png f005681, full frame work/debug/tour/s097b/f005681.png) - text - after the Melora eyecatch, before the card "Checking the Memory Card" screen, a 3-line box shows garbage ("nAnAnloInfK…LXK:n-LNLbnCnlnDm"im / ngm/ / m/m/m+"); probably the save prompt drawn with stale glyph cells after the eyecatch picture; compare JP
- [ ] s097 Melora/TwinBee (work/debug/tour/s097a.png f004511) - wording - TwinBee quotes "‘this time,’ you said" but Melora's English line says "This disaster on Donburi Island" (JP 今回の災難); make Melora say "this time" or change TwinBee's line
- [x] (fixed 2026-12-15: glyph block clears all planes; single letters after name/dot inserts to row end; dots inserts as singles; tour re-run ok) {1400} name gap, more cases (after "!", "..." and before a word too, not only ","): s114 (work/debug/tour/s114ab_3.png f008391) "Honestly, Pap0  can be"; s117 (s117b.png f003611) "Hey... Pap0...  are you awake?"; s118/s119 (s118b_2.png f006231) "Pap0!  What's the idea,"; s118 (s118c_2.png f006421) "Pap0...  what are you saying, bee..." - all written `{1400=主人公}`
- [ ] gap after “ before dots in non-hero lines: s114 Lapis (work/debug/tour/s114ab.png f004251) "“ ......" (script/en/s114.txt:251); s133 (s133b.png f002981) "“ ...”" (script/en/s133.txt:120)
- [ ] s123/s128 travel help (work/debug/tour/s123b.png f003071) - text - extra blank before the `{0200}` circle icon ("Then press  [circle] to travel there."), the `{0203}` icon in the line above has none
- wording nits (not fixed): "Look! They're about to come." (s114c/s117b, Salute) reads awkwardly; item messages mix "Got Orange Juice." and "Got the ‘Love Potion’."
- checked, no bug (tour 2 new rows): s097c s098 s098b-d s099a s101 s104b s106 s107 s107b/c s109b s114cb/cc s115b/c s117a s130b s132 s132b s133 s134g s135b s136 s136b
- note: s117c save screen (work/debug/tour/s117c/f004691) slot 1 label "smlsVo" = a save written into the shared work/debug/card.mcd by an older build, not a build bug (the slot reads "Renge Is" after saving); same in s100c f005111.
- still no text (tour 2): s100a (`F12c` event of s100 runs silently), s102 (1320 shooting gallery, `F12c !F31 !F280` does not fire, hero frozen on the stand), s103 (scene not in 1330; room unknown), s109 (1090 X=9400: void spawn, needs a floor point in x9216..9728), s123/s128 (`F98 F9c` event does not fire on 301/302; s123b `F9d` works), s131 (303 flying map, box needs flying), s134a-f (talk.lua on s134 object #0 talks but shows nothing; its talk events are action ops), s122e/k/l/n (`F3c`/`F9d`/`F1f9`/entry `F201` do not fire even with all lower flags set), s094 s120 (not located; scan dumps searched with rooms.py). s096 found: room 3633 (rows s096, s096b), sheets ok
- checked, no bug: s104 (gap fixed), s108, s113, s114a 1-4, s114b, s114c, s114d 1-2, s115, s116 1-2, s117c, s118 1-2, s119, s121 2-3, s097a_2, s097b (except above), s099b, s125, s127, s129, s130, s135, s122a, s122b 1-3, s122d 1/3, s122f 1-3, s122g 1/3/4, s122h 1/2/4/5, s122i 1-2, s122j, s122m
