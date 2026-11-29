#!/bin/sh
# Conjecture 24: P_k x P_m in P when km even (k, m > 1). Problem 25: C_n1 x ... x C_nd with every
# even n_i = 4. Problem 29: Kneser K(m,2), m >= 6.
B="$(dirname "$0")/target/release/snooker"
echo "== Conjecture 24"
"$B" grid:2:2 grid:2:3 grid:2:4 grid:2:5 grid:2:6 grid:2:7 grid:2:8 grid:2:9 grid:2:10 grid:2:11 grid:2:12 grid:2:13
"$B" grid:3:4 grid:3:6 grid:3:8 grid:4:4 grid:4:5 grid:4:6 grid:4:7 grid:5:6
echo "== Problem 25"
"$B" torus:3:3 torus:3:4 torus:3:5 torus:4:4 torus:3:7 torus:4:5 torus:5:5 torus:3:9 torus:4:7 torus:3:3:3
echo "== Problem 29"
"$B" kneser:6:2 kneser:7:2 kneser:8:2
