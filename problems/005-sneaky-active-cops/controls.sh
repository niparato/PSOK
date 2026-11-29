#!/bin/sh
# Known values (arXiv 2603.13192): P5 = 2 (Ex. 3.2), C4 = 2, odd cycles = 2 (Prop. 4.1),
# even cycles >= 6 = 4 (Prop. 4.2), K_n = 2 (Prop. 4.4), Petersen = 3 (Thm 4.7),
# K_m box K_n = 3 (Thm 6.19), Q3 = K2^3 = 4.
B="$(dirname "$0")/target/release/sacops"
for g in path:5 cycle:4 cycle:5 cycle:7 cycle:6 cycle:8 box:k4 petersen box:k3:k3 box:k3:k4 box:k2:k2:k2; do
  "$B" $g 6
done
