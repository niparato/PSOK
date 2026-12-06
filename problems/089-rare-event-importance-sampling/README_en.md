# Rare-event importance sampling and consistency

The unnumbered question in Section 3.2, immediately after Lemma 8 of arXiv:2611.10094v1 is:

> This result therefore shows that, as far as consistency is concerned, $g_A$ considerably improves the situation compared to the standard Monte Carlo estimator where the consistency condition is $n\gg1/p$. Whether such an improvement holds for general sets $A$ represents in our view an interesting open question.

## Answer and method

There is no general improvement: for four rare sectors of a standard Gaussian plane, the KL-optimal Gaussian is the original law, and the estimator is consistent exactly when $n\gg1/p$.

Rotational symmetry fixes the conditional mean and covariance; a no-hit probability proves necessity. Other sets may still admit an improvement. See [SOLUTION.md](SOLUTION.md) for the full proof and [paper/main.pdf](paper/main.pdf) for the paper.

## Verification and reproduction

An independent checker based on the source definitions agrees on finite tests. Two outside reviewers found no gap, and one also searched for earlier results without finding the same result. Finite tests do not establish the universal claims by extrapolation. No human has peer reviewed this work.

From this directory run:

```text
py -3.12 check.py
py -3.12 indep_check.py
```

The recorded outputs are in [results/](results/).
