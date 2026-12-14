#!/bin/sh
# usage: tools/debug/warp.sh NAME [emu.py args, e.g. --var MAP=1100 --shots 3400,3600]
# Cold-boot warp run into work/debug/NAME with a fresh copy of the p3 card (tools/debug/README.md).
cd "$(dirname "$0")/../.." || exit 1
N=$1; shift
S=~/.claude/skills/translate-retro-game/scripts; R=$PWD/tools/redux
mkdir -p work/debug; [ -f work/debug/card.mcd ] || cp work/play/p3/card.mcd work/debug/card.mcd
exec .venv/bin/python $S/emu.py build/twinbee.cue --out work/debug/$N --emu $R/pcsx-redux --bios $R/openbios.bin \
  --sav "${CARD:-work/debug/card.mcd}" --debugger --route-str "1 -" --script tools/debug/warp.lua "$@"
