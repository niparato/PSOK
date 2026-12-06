# Uniform convergence of OMWU in higher dimensions

The unnumbered question in Section 5, immediately after Theorem 5.2 of arXiv:2605.13242v1 is:

> While we prove the result only for this low-dimensional regime, we conjecture that the same bound holds in higher dimensions. We expect our techniques will be useful for obtaining such a result, but we leave this for future work.

## Answer and method

At one admissible fixed step size, a family of $4\times4$ games with unique interior equilibria has best-iterate duality gap at least $k^{-2}/1024$ at horizon $T=64k^5$. This disproves a game-independent $\widetilde O(T^{-1/2})$ bound.

Two components with distinct time scales keep the gap large on successive intervals. The result does not give the asymptotic rate of one fixed game or the optimal uniform exponent. See [SOLUTION.md](SOLUTION.md) for the full proof and [paper/main.pdf](paper/main.pdf) for the paper.

## Verification and reproduction

An independent checker based on the source definitions agrees on finite tests. Two outside reviewers found no gap, and one also searched for earlier results without finding the same result. Finite tests do not establish the universal claims by extrapolation. No human has peer reviewed this work.

From this directory run:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

The recorded outputs are in [results/](results/).
