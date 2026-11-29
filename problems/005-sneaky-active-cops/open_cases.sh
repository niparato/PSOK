#!/bin/sh
# Open cases from arXiv 2603.13192 Section 7 (small instances):
#  - box products of cycles with an odd cycle: test the suggested value k+1;
#  - box products of even cycles: c_SA in {2k, 2k+2};
#  - box products of three complete graphs: open.
B="$(dirname "$0")/target/release/sacops"
for g in box:c3:c3 box:c3:c4 box:c3:c5 box:c4:c5 box:c3:c6 box:c3:c7 box:c5:c5 box:c4:c4 box:c4:c6; do
  "$B" $g 6
done
for g in box:c3:c3:c3 box:k3:k3:k3; do
  "$B" $g 4
done
