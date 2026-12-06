# Strict cycles for sufficiently extreme biases

## Question

Soren Riis and Mike Paterson, Coin flipping and waiting times paradoxes: Why fair coins are exceptional, arXiv:2601.16580v2, 2026. [Source](https://arxiv.org/abs/2601.16580). The original question is quoted in [SOLUTION.md](SOLUTION.md).

## Answer and method

For $q=\min(p,1-p)$ and $0<q\le1-(9999/10000)^5$, the least maximum cycle-word length satisfies $M(p)\le12221/(9999q)$; at $q=1/100$, $10\le M(p)\le120$. Border profiles exhaust short-word waiting-time laws; exact sign certificates handle the finite comparisons. Coupling and a finite rational probability certificate establish the endpoint construction. See the complete proof in [SOLUTION.md](SOLUTION.md) and the paper in [paper/](paper/).

## Reproduction

Run from this folder:

```text
py -3.12 check.py
```

Outputs are in [results/](results/).

## Checks and reviews

No separate independent checker file was supplied. No separate independent review was supplied. The outside review found no gap, classified the result as partial, and found no prior matching result within its search.

## Limitations

Existence for every non-fair bias, and the exact minimum length in general, remain open. No person has peer reviewed this work.
