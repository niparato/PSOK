#!/bin/sh
set -eu
. "$(dirname "$0")/expect.sh"
# Brute-force check of the boundary-width certificates found by the DP (bwidth), with positive
# controls (sizes the DP says are reachable with a small boundary).
C="$(dirname "$0")/check/target/release/ffcheck"
expect "size 19 has some W with |N(W)| <= 2: false" "$C" cert 5 3 19 8
expect "size 20 has some W with |N(W)| <= 2: true" "$C" cert 5 3 20 8
expect "size 19 has some W with |N(W)| <= 2: false" "$C" cert 6 3 19 8
expect "size 19 has some W with |N(W)| <= 3: true" "$C" cert 7 4 19 8
expect "size 165 has some W with |N(W)| <= 3: true" "$C" cert 8 4 165 8
expect "size 166 has some W with |N(W)| <= 3: false" "$C" cert 8 4 166 8
