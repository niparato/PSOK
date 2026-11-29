#!/bin/sh
# All C_m box C_n with 3 <= m <= n <= 12, m <= 9, at least one side odd (Theorem 6.15 range).
B="$(dirname "$0")/target/release/sacops"
for m in 3 4 5 6 7 8 9; do
  for n in $(seq $m 12); do
    if [ $((m % 2)) -eq 1 ] || [ $((n % 2)) -eq 1 ]; then
      "$B" box:c$m:c$n 4
    fi
  done
done
