# Strict cycles for sufficiently extreme biases

## Question

Soren Riis and Mike Paterson, Coin flipping and waiting times paradoxes: Why fair coins are exceptional, arXiv:2601.16580v2, 2026. [Source](https://arxiv.org/abs/2601.16580). The original question is quoted in [SOLUTION.md](SOLUTION.md).

## Answer and method

For $q=\min(p,1-p)$ and $0<q\le1-(9999/10000)^5$, the least maximum cycle-word length satisfies $M(p)\le12221/(9999q)$; at $q=1/100$, $10\le M(p)\le120$. Border profiles exhaust short-word waiting-time laws; exact sign certificates handle the finite comparisons. Coupling and a finite rational probability certificate establish the endpoint construction.

An addendum certifies three-word cycles on 436 further closed bias intervals. Their union on $p>1/2$ has width 0.076241589 and longest component $[0.965735315,0.985186437]$. For example, $H^{37}$ beats $HTH^{22}$, $HTH^{22}$ beats $H^9TH^{12}$ and $H^9TH^{12}$ beats $H^{37}$ at every bias in $[0.969959755,0.970165452]$. Together with the endpoint construction this gives existence for every $p\in[0.999497565,1)$; reflection gives the same for $p<1/2$. Each interval is certified by integer lower bounds on the waiting-time laws at its ends and a uniform bound on the second derivative of the score. The candidate intervals come from a heuristic floating-point search, so the gaps are not shown to be free of cycles. See the complete proof in [SOLUTION.md](SOLUTION.md) and the paper in [paper/](paper/).

## Reproduction

Run from this folder:

```text
py -3.12 check.py
```

For the added intervals, run from [intervals/](intervals/) (standard library only):

```text
py -3.12 verify_psok099.py
py -3.12 make_results.py --verify certified_intervals.csv --jobs 8
py -3.12 crosscheck.py
py -3.12 merge_results.py certified_intervals.csv
```

`float_crosscheck.py` is a separate floating-point cross-check and needs numpy. Outputs are in [results/](results/).

## Checks and reviews

No separate independent checker file was supplied for the original results (`check.py`). No separate independent review was supplied. The outside review found no gap, classified the result as partial, and found no prior matching result within its search.

All 436 added intervals were re-verified with the included programs in exact rational arithmetic. The separately written floating-point cross-check (`intervals/float_crosscheck.py`) found no disagreement. For the 37-letter witness, the scores at both ends of its interval match the exact determinant values to 12 decimal places, and the boundaries lie inside the $10^{-9}$ brackets stated in SOLUTION.md. At five points of every interval, all scores exceed 1/2 and none is below the certified lower bound. This cross-check is not part of the proof. The nine rows with maximum length at most eight lie inside the Appendix E-C windows of the original paper and are not counted as new. The added intervals have not had an outside review.

## Limitations

Existence for every non-fair bias, and the exact minimum length in general, remain open. The added intervals cover a width of about 0.076 on $p>1/2$, and none lies between 0.5 and 0.6. No person has peer reviewed this work.
