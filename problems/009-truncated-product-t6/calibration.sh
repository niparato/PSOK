#!/bin/sh
# Calibration runs behind verdict.md: known ranks reproduced, the lemma checked at n = 5, and the
# 12-term decomposition of T6'. Output: calibration.txt (run from this folder, relative names only)
cd "$(dirname "$0")" || exit 1
out=calibration.txt
: > "$out"
run() { echo "\$ $*" >> "$out"; python3 "$@" >> "$out" 2>&1; }
run rank_sat.py trunc 4 8                 # SAT: R(T4) <= 8
run rank_sat.py trunc 4 7 0 B             # UNSAT: R(T4) = 8
run rank_cms.py trunc 5 11 0 B            # SAT: R(T5) <= 11
run rank_cms.py trunc 5 10 0 B            # UNSAT: R(T5) = 11 (Covanov)
run rank_cms.py trunccut 5 9 0 -          # SAT: R(T5') <= 9
run drat_check.py trunccut 5 8 t5cut_r8   # UNSAT with a DRAT proof: R(T5') = 9, so R(T5) >= 11 by the lemma
rm -f t5cut_r8.cnf t5cut_r8.drat
run rank_cms.py trunccut 6 12 0 -         # SAT: R(T6') <= 12
