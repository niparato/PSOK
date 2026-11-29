#!/bin/sh
# m = 4..8 chores with costs >= 0 and > 0, and m = 9 with costs > 0 (an instance found there also
# has costs >= 0), one z3 process each, in parallel.
cd "$(dirname "$0")" || exit 1
for m in 4 5 6 7 8; do
  for kind in nonneg pos; do
    python3 tef1_min.py solve $m $kind 7200 > run_m${m}_${kind}.txt 2>&1 &
  done
done
python3 tef1_min.py solve 9 pos 7200 > run_m9_pos.txt 2>&1 &
wait
