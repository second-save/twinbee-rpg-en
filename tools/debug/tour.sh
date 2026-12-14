#!/bin/sh
# usage: tools/debug/tour.sh [NAME...]   (default: every row of tools/debug/tour.tsv)
# Scene tour: one cold-boot warp run per tour.tsv row (NAME <tab> FRAMES <tab> warp.sh args), JOBS (5) at once,
# shots before each CIRCLE press (warp.lua) into work/debug/tour/NAME/, then boxsheet.py: the text-box crops,
# one per page of text, in work/debug/tour/NAME.png (+ NAME_2.png..; frame list in NAME.txt).
cd "$(dirname "$0")/../.." || exit 1
mkdir -p work/debug/tour
run() {
  rm -rf "work/debug/tour/$1" "work/debug/tour/$1".png "work/debug/tour/$1"_[0-9]*.png
  eval "tools/debug/warp.sh tour/$1 --frames $2 $3" >/dev/null 2>&1
  .venv/bin/python tools/debug/boxsheet.py "work/debug/tour/$1" "work/debug/tour/$1.png" | sed "s/: /: /" > "work/debug/tour/$1.txt"
  echo "$1 $(grep -c 'talk ' "work/debug/tour/$1/log.txt") talks, $(cut -d' ' -f2-5 "work/debug/tour/$1.txt")"
}
grep -v '^#' tools/debug/tour.tsv | { while IFS='	' read -r n f a; do
  [ -n "$n" ] || continue
  if [ $# -gt 0 ]; then case " $* " in *" $n "*) ;; *) continue ;; esac; fi
  run "$n" "$f" "$a" &
  while [ "$(jobs -r | wc -l)" -ge "${JOBS:-5}" ]; do sleep 1; done
done; wait; }
