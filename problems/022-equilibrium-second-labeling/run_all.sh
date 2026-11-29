#!/bin/sh
set -eu
# Exhaustive runs for even d <= n (output: results/run_<d>_<n>.txt and classes in results/classes.txt).
cd "$(dirname "$0")"
mkdir -p results
: > results/classes.txt
for dn in "4 4" "4 6" "4 8" "4 10" "4 12" "6 6" "6 8" "6 10" "6 12" "8 8" "8 10" "8 12" "10 10" "10 12" "12 12"; do
  set -- $dn
  start=$(date +%s)
  ./bin/eqnum $1 $2 > results/run_$1_$2.txt
  end=$(date +%s)
  echo "== d=$1 n=$2 seconds=$((end - start))" >> results/classes.txt
  python3 classify.py results/run_$1_$2.txt >> results/classes.txt
done
