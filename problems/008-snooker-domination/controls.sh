#!/bin/sh
# Known results (arXiv 2504.03448): Thm 9: P_n in N iff n odd or n in {2,6,8,10,12};
# Thm 8: C_n in N iff n odd and n != 5; Thm 20: P_k x P_m in N if km odd;
# Thm 21: C_n1 x ... with an even n1 >= 6 in P; Thm 22: Petersen in P.
B="$(dirname "$0")/target/release/snooker"
"$B" path:2 path:3 path:4 path:5 path:6 path:7 path:8 path:9 path:10 path:11 path:12 path:13 path:14 path:15 path:16
"$B" cycle:3 cycle:4 cycle:5 cycle:6 cycle:7 cycle:8 cycle:9 cycle:10 cycle:11 cycle:12
"$B" grid:3:3 grid:3:5 grid:5:5 grid:3:7 petersen torus:6:3 torus:6:4 torus:8:3
