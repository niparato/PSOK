# Decreasing step sizes for OFTRL

The unnumbered question in Section 5, Dynamic Step Sizes of arXiv:2406.10631v2 is:

> Dynamic Step Sizes Our negative results hold for OFTRL with fixed step sizes. We conjecture that the slow last-iterate convergence of OFTRL persists even with dynamic step sizes. In particular, we believe our counterexamples still work for OFTRL with decreasing step sizes. This is because decreasing the step size makes the players move even slower, and they may be trapped in the wrong direction for a longer time due to the lack of forgetfulness. In Appendix E, we include numerical results for OMWU with adaptive stepsize akin to Adagrad [Duchi et al., 2011], which supports our intuition. We observe the same cycling behavior as for fixed step size. While the cycle is smaller than that of fixed step sizes, the dynamics take more steps to finish each cycle. Investigating the effect of dynamic step sizes on last-iterate convergence rates is an interesting future direction.

## Answer and method

For $H_t=\sum_{i=1}^t1/i$, the strictly decreasing schedule $\eta_t=H_t/(4t)$ gives game-independent convergence of the last-iterate gap in fixed dimensions. A separate horizon-tuned schedule gives $53(m+n)T^{-1/8}$.

The proof transfers an average-iterate bound to the current regularized leader. It does not analyze the particular adaptive rule in the source or claim a polynomial rate for the anytime schedule. See [SOLUTION.md](SOLUTION.md) for the full proof and [paper/main.pdf](paper/main.pdf) for the paper.

## Verification and reproduction

An independent checker based on the source definitions agrees on finite tests. Two outside reviewers found no gap, and one also searched for earlier results without finding the same result. Finite tests do not establish the universal claims by extrapolation. No human has peer reviewed this work.

From this directory run:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

The recorded outputs are in [results/](results/).
