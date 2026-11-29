# How many firefighters clear a complete binary tree?

## Question

Every vertex starts on fire. In each round, extinguish at most $m$ vertices; the remaining fire then spreads to all neighbors. Extinguished vertices can burn again. What is the smallest winning budget on the complete binary tree of depth $d$? [Source, Theorem 1](https://arxiv.org/abs/2505.11082v1)

## Answer

| Depth | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Firefighters | 4 | 4 | 4 | 5 | 5 | 6 | 6 | 7 | 7 | 7–8 | 8 | 8–9 |

The values at depths 14 and 16 remain open, but cannot be 7 and 9 respectively: increasing the depth by two costs at most one extra firefighter. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Full solution in Japanese](SOLUTION.md). This result has not been peer reviewed.

## Proof

In the depth-five tree every set of 19 vertices has at least three neighbors outside it. Starting a round with at least 22 burning vertices, three firefighters must leave at least 19; after spread at least 22 burn again. The corresponding set sizes at depths 8, 10, 12 and 15 are 166, 677, 2725 and 43689. Lower bounds pass to larger trees. For the upper bound at depth seven, the union of consecutive pairs of treatment sets from a known two-vertex treatment schedule gives a four-firefighter schedule.

## Verification

From this directory, run the following with Python 3. The first check excludes small boundaries at all five sizes; the second directly tests all 2017 possible separators of size at most two at depth five. [Size certificates and counts](results/sums.txt)

```sh
python3 check_sums.py
python3 check_cert.py 5 3 19
```

With Cargo, NumPy and a POSIX shell, `cargo build --release` followed by `sh bw_check.sh` also checks the boundary-widths through depth 16 by two tree recursions. [Recorded widths](results/run_check_bw.txt)
