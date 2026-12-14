# Bugs

Tick `- [x] (fixed in <build>)` once re-checked from the cited state.

## 2026-12-14 playtest - twinbee.cue sha1 901e8c2fafb1
Evidence: `work/playtest/p1/NNNN.png|.sheetK.png|.<state>`, presses in `log.tsv`.

- [ ] step 0001 - text - memory card load screen - top-right tag "ロード" and slot buttons "メモリーカード差込口1/2" still Japanese (graphics)
- [x] (fixed 2026-12-14, en_bytes fills the half cell after colour codes; work/run/hl) step 0020 - text - Digger 2 choice - inserted name gets extra spaces: "I'm looking for  TwinBee ." / "I need to talk to  TwinBee." (double space before, space before period)
- [x] (fixed 2026-12-14, same) step 0022 - text - Digger hint - same name-insert spacing: "lookin' for TwinBee  and pals? / Then head to  Dr. Cinnamon's Lab." (likely every {11xx} insert pads with spaces)
- [x] (not a bug: the Japanese option is the misspelling シイソビー for ツインビー) step 0020 - text - Digger 2 choice (s041 m004) - typo in the script: second option reads "I need to talk to TvvinBee." (script/en/s041.txt has literal "TvvinBee")
- [ ] (same commands as the Japanese: the page starts with {70xxxx}, probably a portrait/voice cue the game waits on; compare with the JP build) step 0007-0010 - wording - every dialogue page - box opens showing only the speaker name ("Digger 1") and stays empty until circle is pressed; each page needs two presses. Verify against the JP build (may be original behaviour or a writer-hook side effect)
- [ ] (work/field.mcd was saved by an early build; re-check with a save made on the current build) step 0002 - text - load screen - save file 1 subtitle shows "rgmyVo" (probably the save's location/name field drawn with the wrong table; save made on an older build?)
