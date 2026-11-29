# Sneaky-active cops on a product of two cycles

## Question

Every piece must move every turn. The cops place first and move first; only a cop moving onto the robber captures. [Chih and Scull, Section 7](https://arxiv.org/abs/2603.13192v1) suggest that a Cartesian product of $k$ cycles with an odd side may require $k+1$ cops. What happens for two cycles?

## Answer

**Two cops suffice on $C_3\square C_4$.** In fact, for side lengths $m,n\ge3$ the exact number depends on parity and $g=\gcd(m,n)$:

| Sides | Greatest common divisor | Cops |
|---|---|---:|
| At least one odd | 1 | 2 |
| At least one odd | greater than 1 | 3 |
| Both even | 2 or 4 | 4 |
| Both even | at least 6 | 6 |

For coprime sides, two lifts of the same cop starting position can bracket the robber in one diagonal coordinate while matching the other. For large common divisors the robber instead maintains safe differences on a square quotient. The classification is proved, not extrapolated from the computed boards. It does not classify products with three or more factors.

[English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Detailed strategies](SOLUTION.md). This result has not been peer reviewed.

## Verification

A least-fixed-point search tries all joint cop moves and all robber replies, including moves onto cops. The [Python checker](check.py) gives 3, 2, 2 and 4 cops for side pairs (3,3), (3,4), (3,5) and (4,4). [Recorded output](results/run_check.txt). Run from this directory:

```sh
python3 check.py
cargo build --release
sh controls.sh
sh open_cases.sh
sh gcd_table.sh
```
