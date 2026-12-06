# Rank bounds and a sharp binary fictitious-play case

## Question

Jacob Abernethy, John Lazarsfeld and Andre Wibisono, Arbitrarily Slow Polynomial Convergence of Fictitious Play, arXiv:2610.08768v2, 2026. [Source](https://arxiv.org/abs/2610.08768). The original question is quoted in [SOLUTION.md](SOLUTION.md).

## Answer and method

For binary games of mixed-difference rank at most two and fixed priorities, $t g_t^2\le5$ at all positive times and its limit is at most $9/4$, with both bounds attained. A gain lemma bounds score increases by mixed-difference rank. Exact enumeration and a finite-state tail certificate prove the binary low-rank constants. See the complete proof in [SOLUTION.md](SOLUTION.md) and the paper in [paper/](paper/).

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

The fixed-priority lower-bound construction in unrestricted dimensions remains open. No person has peer reviewed this work.
