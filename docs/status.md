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

## Next
1. Reviewer pass (fresh agents, read-only, per ~5 files: meaning vs Japanese, tone, glossary) — optional
   before release; QA moved groups in-game once the debug tool exists.
1b. Route: cold boot mashing circle 8000 frames (work/run/cb1/s8000.sstate, Melora choice) then alternate
   "4 down;10 -;4 circle;30 -" → name entry (~+1100, nm8/s001300) → "start;circle" confirms (nm9) → story
   → memory card select screen (Japanese UI). Name entry buttons 英数/カタ/もどる/OK are still JP graphics
   (page buttons now all show the same English grid). {1400} lines not seen in-game yet (first: s004).
2. Non-scene text (textscan clusters): EXE battle messages 0x8017F200, items/skills 0x8017FA00–0x80182200,
   stations 0x80186200, fortune teller 0x80187A00–0x80188200; DATA sectors 3475–3525 (dialogue not reached by
   message tables: find the pointer form), 6375/6500 shops/places, 9000–9050 skills, 9250 dance contest,
   9400 intro + profiles (sector 9417: "たすけて・・・"), 9425 fishing, 9475 name entry, 9900–10000
   items/endings, 12200 save messages. Check each renderer draws pair codes (menus may have their own code).
3. Debug tool (warp to scene / menus) for QA; graphics text (status, "Miss", titles, name entry buttons).
4. Polish: `{12}` header colour (green in JP) lost — writer always takes plane-3 face CLUT.

## Open questions for the user
None (docs/decisions.md).
