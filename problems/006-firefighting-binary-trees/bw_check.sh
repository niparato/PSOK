#!/bin/sh
set -eu
cd "$(dirname "$0")"
rust=$(target/release/ffire bwidth 16)
independent=$(python3 check_bw.py 16)
# Keep the depth, tree size, width and displayed maximizing sizes; discard timing and commentary.
printf '%s\n' "$rust" | sed 's/;.*//' | diff -u results/run_check_bw.txt -
printf '%s\n' "$independent" | diff -u results/run_check_bw.txt -
