# Reaching EF1 by exchanges with four agents and two goods each: f(4,2) = 3

**Question.** Yuen, Igarashi, Kamiyama and Suksompong (arXiv:2412.19264v2, Sections 5.1 and 6) prove 2 <= f(4,2) <= 5 and ask to tighten such bounds.

**Answer.** f(4,2) = 3, raising the lower bound from 2 to 3.

**Checks.** An explicit instance needing three exchanges is checked with integers; the upper bound is an exact exhaustive linear-feasibility argument. Two separate outside reviews found no gap; one also searched for earlier results and found none. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 witness_check.py
```
