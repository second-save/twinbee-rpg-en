# TwinBee RPG: English translation (PS1, SLPM-86077)

A fan translation of *TwinBee RPG* (ツインビーRPG, Konami / KCET 1998) for the PlayStation.

![TwinBee RPG in English](docs/media/twinbee-rpg-en.gif)

| | | |
|---|---|---|
| ![](docs/media/01_title_options.png) | ![](docs/media/03_melora.png) | ![](docs/media/04_madoka.png) |
| ![](docs/media/05_pastel.png) | ![](docs/media/06_warumon_bomb.png) | ![](docs/media/07_lapis.png) |
| ![](docs/media/09_battle_menu.png) | ![](docs/media/16_shop.png) | ![](docs/media/02_memory_card.png) |
| ![](docs/media/12_cinnamon.png) | ![](docs/media/13_pastel_worst.png) | ![](docs/media/17_profiles.png) |

## Translation status

| Part | Status |
|---|---|
| Story dialogue (all 2,491 scene messages) | English |
| Menus, items, skills, equipment, battle commands and results, shops, inns | English |
| Title and options buttons, memory card screens, name entry (A–Z, a–z), "Loading" / "Press Start" / "The End" graphics | English |
| Character profiles (title demo), tutorials, fortune teller | English |
| Ending staff roll (burned into the ending movie) | English |
| Title logo, the small ロールプレイングゲーム subtitle under the logo in the profile demo | Japanese (graphics) |
| Opening and ending songs | Not subtitled (no spoken dialogue in any movie) |

Names follow Konami's official English spellings where they exist (TwinBee, WinBee, GwinBee, Light, Pastel, Mint,
Dr. Cinnamon, Dr. Warumon). No honorifics.

## Applying the patch
You need your own copy of the game: Redump *TwinBee RPG (Japan, Asia)*, single track, MODE2/2352.

| | Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|---|
| Original `.bin` | 480,729,984 | `e9fe48bf` | `6c654c6beda4dd0d061b027936726245` | `e224137900fda49ada0fc811678482d644874552` |
| Patched `.bin` | 480,729,984 | `e09d7eac` | `62307024bf1ab94b947824863b8e1920` | `2102b39674689569e9cc970220900049ee795540` |

Download `twinbee-rpg-en.xdelta` from the Releases page and apply it with [xdelta3](https://github.com/jmacd/xdelta)
or [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher):

```
xdelta3 -d -B 480729984 -s "TwinBee RPG (Japan, Asia).bin" twinbee-rpg-en.xdelta "TwinBee RPG (English).bin"
```

Then point your `.cue` at the new `.bin` (`TRACK 01 MODE2/2352`). Start a new game or load a memory card save; savestates
made with the Japanese disc will not work with the English one.

Tested in PCSX-Redux. It should run anywhere the original runs (DuckStation, real hardware with a way to run backups).

## Known issues
- Tested by playing the opening chapters and by warping to every story scene that could be reached that way. A few
  events were not seen in the game (some flying-map events and the final scenes); their text is translated and
  passes the line-length checks, but if you find a box that overflows or looks wrong, please open an issue with a
  screenshot.
- Enemy names and a few staff-roll name readings are our best romanizations.

## Building from source
Python 3.14 with `pyghidra capstone pillow numpy`; your own disc as `rom/twinbee.bin` + `rom/twinbee.cue`.

```
python3.14 -m venv .venv && .venv/bin/pip install pyghidra capstone pillow numpy
.venv/bin/python tools/psxdisc.py x rom/twinbee.bin work/orig/
.venv/bin/python tools/build.py            # -> build/twinbee.bin
.venv/bin/python tools/lint.py             # line lengths, alphabet, command order
```

- `script/en/sNNN.txt`: the English scene script (the Japanese, message for message, in `script/ja/`);
  `script/en/fixed.tsv`, `small.tsv`, `names.tsv`: menus, small-font strings and names. `glossary.md`: names and terms.
- `docs/re/text.md`: the text engine, script bytecode and font, reverse engineered with Ghidra.
- `tools/`: extractor, inserter, encoder and engine patches (single-letter codes, glyph cache), graphics and movie
  (staff roll) tools, and the debug warp used for QA (`tools/debug/`).

Unofficial fan work, not affiliated with Konami. No game data is included in this repository; do not ask for ROMs or
pre-patched images. Translated with AI assistance (Claude) and checked in the emulator.

If you enjoy it: [ko-fi.com/second_save](https://ko-fi.com/second_save)
