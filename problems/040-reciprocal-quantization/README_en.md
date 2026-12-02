# Optimal quantizers for reciprocal support

## Question

arXiv:2507.07923v2, Section 5.2, Open 5.2.14, asks: “It is still not known whether the sets $\{Av[n+1,\infty], Av[n-1,n], \frac{1}{n-2}, \cdots, \frac{1}{3}, \frac{1}{2}, 1\}$ give the unconstrained optimal sets of $n$-means for all positive integers $n\ge 2001$. If not, then the least upper bound of $n\in\mathbb N$ for which such sets give the unconstrained optimal sets of $n$-means for the probability measure $\mu$ is not known yet. Consequently, constrained optimal sets of $n$-points for all positive integers $n\ge 2001$ are not known yet.”

## Answer

For every n at least 2001, the proposed unconstrained set is uniquely optimal; projection gives the constrained optima.

## Method and verification

See [the complete proof](SOLUTION.md) and [the paper](paper/main.pdf). A checker independently written from the source definitions agrees. Two outside reviews found no gap; one searched for earlier results and found none. Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in [results](results/).

## Limitations

This work has not been reviewed by a person. See the proof for the precise scope.
