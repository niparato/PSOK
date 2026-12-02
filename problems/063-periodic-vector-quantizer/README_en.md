# Entropy lower bounds for shift-periodic quantizers with uniform ball error

**Question.** Ling and Li (arXiv:2305.06788v4, Section VI) conjecture that the hexagonal lattice (plane) and the face-centred cubic lattice (space) give the optimal normalized entropy of shift-periodic quantizers whose error is uniform on the unit ball.

**Answer.** Partial. The normalized entropy is greater than -1.533 bits in the plane and -2.060 bits in space at every covolume, improving the paper's Theorem 14 bounds (-1.65142 and -2.06641). At planar covolume m*pi the sharp maximum mass of the k largest outputs is found for every 1 <= k <= m. The conjectures stay open.

**Checks.** An independent checker written from the source's definitions agrees, and two separate outside reviews found no gap; one of them also searched for earlier results and found none. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 check.py
py -3.12 indep_check.py
```
