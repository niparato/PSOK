#!/bin/sh
# Independent checks of run_all.sh: the formula written as SMT-LIB 2 and solved by cvc5, and the
# formula compared with the exact DFS at concrete costs (selftest).
cd "$(dirname "$0")" || exit 1
python3 tef1_min.py solve 7 nonneg 0 m7_nonneg.smt2
python3 tef1_min.py solve 8 nonneg 0 m8_nonneg.smt2
python3 tef1_min.py solve 8 pos 0 m8_pos.smt2
for f in m7_nonneg m8_nonneg m8_pos; do
  python3 cvc5_check.py $f.smt2 > cvc5_$f.txt 2>&1 &
done
python3 tef1_min.py selftest 7 300 > selftest_m7.txt 2>&1 &
python3 tef1_min.py selftest 8 300 > selftest_m8.txt 2>&1 &
python3 tef1_min.py selftest 9 40 table3.txt m9_z3.txt > selftest_m9.txt 2>&1 &
wait
