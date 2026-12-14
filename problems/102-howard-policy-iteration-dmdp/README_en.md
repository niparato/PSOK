# Fixed-discount Howard policy iteration with integer rewards

## Question

Ali Asadi, Krishnendu Chatterjee, Jakob de Raaij, Lower Bound on Howard Policy Iteration for Deterministic Markov Decision Processes, arXiv:2506.12254v1, Section 5, Extensions, Discounted-sum Objectives. See the exact quotation in [SOLUTION.md](SOLUTION.md).

## Answer and method

For fixed $0<g<1$, integer rewards of magnitude at most $W$ give $O_g(n\log^2((2n+2)16W))$ Howard iterations; polynomially bounded rewards give $O_{g,A,k}(n\log^2(2n))$. Hansen gives a fixed-discount quadratic lower bound without the polynomial reward restriction. Scherrer gives a general fixed-discount $O_g(m)$ upper bound. See the detailed argument in [SOLUTION.md](SOLUTION.md) and the short paper in [paper/](paper/).

## Reproduction and checks

Run `py -3.12 check.py` from this folder. The rerun completed: the near-root polynomial test, 456 exhaustive small graph/discount pairs with 1,158 starts, and all starts of the paper's $P_1$ through $P_3$ at $g=1/2$. See [results/check.txt](results/check.txt). The outside review found no gap and searched earlier work. No independent checker was supplied.

## Limitations

This is a partial result, not a resolution of the full source question. It has not been peer reviewed by a person.
