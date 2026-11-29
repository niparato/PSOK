#!/bin/sh
set -eu
. "$(dirname "$0")/expect.sh"
# Independent checker: plain (no symmetry) on small cases, then with symmetry codes on B4, B5.
C="$(dirname "$0")/check/target/release/ffcheck"
expect "WIN in 6 rounds" "$C" 2 2
expect "cannot win" "$C" 3 2
expect "WIN in 9 rounds" "$C" 3 3
expect "WIN in 9 rounds" "$C" 3 3 sym
expect "cannot win" "$C" 4 2 sym
expect "WIN in 23 rounds" "$C" 4 3 sym
expect "cannot win (1131 states, sym=true)" "$C" 5 3 sym
