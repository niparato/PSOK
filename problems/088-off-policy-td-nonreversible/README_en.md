# Off-policy TD with nonreversible perturbations

The unnumbered question in Section 5, Conclusion and Discussion of arXiv:2510.25514v1 is:

> In Remark 1, we have already shown that our results also hold if the original Markov chain is not reversible, but still satisfies $p_{ij}>0\iff p_{ji}>0$ for any $i,j\in\mathcal S$, i.e., the reverse transition always exists. It is worth investigating to extend our result to the case where the perturbed chain is also not reversible, and instead satisfies the assumption that the reverse transition exists. This extension requires changing our analysis and it seems to lead to a more complex result as we can no longer use the definition of reversibility to rewrite the terms in the sum mentioned above. As a result, we would have to add correction terms to account for this, which may in turn change the bound on $\gamma$.

## Answer and method

The original discount bound can fail on three states. For chains with a common reversible support and transition-ratio distortion bounded by $c$, the cycle-corrected condition $\gamma<2\sqrt{cD}/(1+cD)$ is sufficient, where $D$ is the maximum of 1 and the oriented simple-cycle products of perturbed transition ratios.

The proof bounds stationary ratios by cycle products and constructs an explicit counterexample. The sufficient condition is not claimed optimal and does not characterize convergence outside it. See [SOLUTION.md](SOLUTION.md) for the full proof and [paper/main.pdf](paper/main.pdf) for the paper.

## Verification and reproduction

An independent checker based on the source definitions agrees on finite tests. Two outside reviewers found no gap, and one also searched for earlier results without finding the same result. Finite tests do not establish the universal claims by extrapolation. No human has peer reviewed this work.

From this directory run:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

The recorded outputs are in [results/](results/).
