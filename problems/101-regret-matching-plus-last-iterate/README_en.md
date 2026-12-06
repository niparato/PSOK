# A last-iterate rate without restarting

## Question

Yang Cai and others, Last-Iterate Convergence Properties of Regret-Matching Algorithms in Games, arXiv:2311.00676v2, 2025. [Source](https://arxiv.org/abs/2311.00676). The original question is quoted in [SOLUTION.md](SOLUTION.md).

## Answer and method

For every finite two-player zero-sum matrix game, non-restarted ExRM+ and SPRM+ with an explicit sufficiently small constant step have geometric last-iterate duality-gap bounds. A polyhedral gap error bound and comparator-dependent metric descent yield a contraction; a geometric path-length bound also yields convergence of iterates. See the complete proof in [SOLUTION.md](SOLUTION.md) and the paper in [paper/](paper/).

## Reproduction

Run from this folder:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

Outputs are in [results/](results/).

## Checks and reviews

The independent checker written from the source definitions agrees. The independent review found no mathematical gap. The outside review found no gap, classified the result as partial, and found no prior matching result within its search.

## Limitations

Alternating PRM+ and rates across the source’s entire permitted stepsize range remain open. No person has peer reviewed this work.
