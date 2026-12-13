# Translator brief (TwinBee RPG, PS1)

You translate `script/ja/sNNN.txt` into `script/en/sNNN.txt` (same name). Read `glossary.md` first.
Do not edit anything under `tools/`, `script/ja/` or other translators' files.

## File format
- Copy every `### sNNN mMMM @...` header line exactly, in the same order, one block per header; the text of
  the block follows on the next lines. Leave one blank line between blocks.
- `{hex}` items are engine commands. **Keep every command, in the same order**, except the replacements below.
  `tools/lint.py` compares them with the Japanese.
- A real line break in the block = a new row in the box.

## What you replace
- Japanese text → English. Characters written as hex (`{f000}`, `{fc73}`, `{e123}`, any `{e…}`/`{f…}` of 4 hex
  digits) are Japanese characters the table could not name: translate them with the text around them
  (`{f000}{f000}{f000}` ≈ "...", `{fc73}` ≈ a long "ー", `{fc81}` ≈ a sentence-final mark, `{fa93}`/`{fa94}` =
  「 」 brackets, `{fc40}` = a full-width indent space: drop it).
- 「 」 and `{fa93}`/`{fa94}` → “ ” (curly quotes). In choice menus (`{3000}` … `{50xx}`) keep one option per
  row, as “Option”.
- `{14xx=Name}` inserts → write the English text itself, from `glossary.md` (ids are in the glossary; e.g.
  `{140c=ライト}` → `Light`). **Exception: keep `{1400=…}` and `{1100=…}` (the player's name) as they are.**
- `{12}label{13}` speaker labels → `{12}English label{13}`.
- `{11xx=…}` speaker headers: keep the command; you may change the text after `=` to the English name.
- The Japanese script was read by OCR: a few kanji are look-alikes (貞様ら = 貴様ら, 例し = 倒し). Use context.

## Fitting
- A row holds **50 letters** (25 cells of 2). Every stretch of text between two commands is rounded up to an
  even number of letters. Player name counts as 8 letters.
- A page holds **4 rows including the speaker header row**, so 3 rows of text after a header. A page ends at
  `{10}{01}` (wait for the button, new page).
- Need more room? Add a page: end the row, write `{10}{01}`, repeat the header (`{110f=Warumon}` or
  `{12}Label{13}`) on its own, then continue. Never drop meaning to fit; never abbreviate names.
- Only these characters exist: `A-Z a-z 0-9`, space and `. , ! ? ' - : ; ( ) … & / % + “ ” ‘ é ~ ♥ ★ ♪ * = # >`.
  No `[ ] _ " @ $`; use “ ” for quotes, ' for apostrophes.

## Style
- Natural, lively English for a light-hearted Konami comedy RPG. Keep jokes and puns punchy, even if the
  literal meaning shifts. No honorifics (-san, -chan, -sama, -kun). Names exactly as in the glossary.
- TwinBee ends lines with 〜ビ: give him a light "-bee" flavour sometimes ("Leave it to me, bee!"), not every
  line. Warumon is a pompous mad scientist ("I, the great Dr. Warumon!"). Zakobee are dim minions.
- The player is a kid from our world piloting a Bee; `{1400}` is their name.

## Fixed strings (menus, items, skills, battle, overlays): work/fx/bN.tsv
Columns: id, copies, **max** (byte room), Japanese, English (fill this column only; edit with the file-edit
tool). English costs 1 byte per letter, rounded up to even per text run, plus every `{xxxx}` command kept
as-is (`{0201}` = 2 bytes, a button icon); `\n` = new line (1 byte), keep the Japanese line count.
So a line of up to `max` letters (or `max - 1` when `max` is odd) fits. Item/skill names: up to `max`.
Descriptions are 3 lines of ~16 letters: keep each line ≤ 16 letters. Leave English **empty** for garbage
rows (random kanji like 労カ, アア, 認タ) and for debug-only text you can't make sense of.
Tokens: `{02xx}` (button icon) and `{fa93}` / `{fa94}` (message brackets) stay exactly where they are; any
other `{fxxx}` / `{exxx}` is just a kanji the table didn't name: translate it with the rest. A leading `　`
(indent) can become two spaces. Runs of `　` in the middle of a sentence are gaps where the game draws a
picture (a gauge or button): a `　` is 16 px and an English letter 8 px, so put **two spaces per `　`** there.
Same Japanese string = one row: consistent with glossary.md (items/skills/places use official names).
Alphabet (nothing else renders): ` A–Z a–z 0–9 .,!?'-:;()…&/%+“”‘é~♥★♪*=#>`.
Check: `.venv/bin/python -X utf8 tools/fixed.py fxcheck work/fx/bN.tsv` must report 0 problems.

## Embedded messages (rows whose Japanese starts with `{19}`): work/fx/vN.tsv
Same columns as above. These are dialogue boxes (battle, item use, minigames) written in the dialogue
format of the scene script: follow "What you replace", "Fitting" and "Style" above (keep every command
token in order, `{01}` new page, `\n` new line, ≤ 25 cells = 50 letters per line, ≤ 3 lines per page under
the speaker header). Here `\n` may change freely (wrap as you need), but the total must also fit `max` bytes
(about 1 byte per letter). If a message doesn't fit, shorten it. Leave garbage rows (random kanji) empty.
Check: `.venv/bin/python -X utf8 tools/fixed.py fxcheck work/fx/vN.tsv` (box rules included) → 0 problems.

## Check before you finish
`.venv/bin/python -X utf8 tools/lint.py sNNN sNNN ...` (your files) must end with `0 errors`. Fix and re-run.
Report: files done, any line you were unsure of (with its `mMMM` id) and any new name you had to invent.
