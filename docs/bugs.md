# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2026-12-14 playtest - twinbee.cue sha1 901e8c2fafb1
Evidence: `work/playtest/p1/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0001 - text - memory card load screen - top-right tag "ロード" and slot buttons "メモリーカード差込口1/2" still Japanese (graphics)
- [x] (fixed 2026-12-14, en_bytes fills the half cell after colour codes; work/run/hl) step 0020 - text - Digger 2 choice - inserted name gets extra spaces: "I'm looking for  TwinBee ." / "I need to talk to  TwinBee." (double space before, space before period)
- [x] (fixed 2026-12-14, same) step 0022 - text - Digger hint - same name-insert spacing: "lookin' for TwinBee  and pals? / Then head to  Dr. Cinnamon's Lab." (likely every {11xx} insert pads with spaces)
- [x] (not a bug: the Japanese option is the misspelling シイソビー for ツインビー) step 0020 - text - Digger 2 choice (s041 m004) - typo in the script: second option reads "I need to talk to TvvinBee." (script/en/s041.txt has literal "TvvinBee")
- [ ] (same commands as the Japanese: the page starts with {70xxxx}, probably a portrait/voice cue the game waits on; compare with the JP build) step 0007-0010 - wording - every dialogue page - box opens showing only the speaker name ("Digger 1") and stays empty until circle is pressed; each page needs two presses. Verify against the JP build (may be original behaviour or a writer-hook side effect)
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
