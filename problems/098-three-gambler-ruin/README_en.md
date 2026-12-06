# Trigger equilibria in three-gambler ruin games

## Question

Ath. Kehagias, G. Gkyzis, A. Karakoulakis and A. Kyprianidis, A Game Theoretic Analysis of the Three-Gambler Ruin Game, arXiv:2406.07878v1, 2024. [Source](https://arxiv.org/abs/2406.07878). The original question is quoted in [SOLUTION.md](SOLUTION.md).

## Answer and method

With total capital $K=4$ and odds $(1/2,2/3,1/3)$, the stated trigger is a nonstationary Nash equilibrium in the bankruptcy-penalized game for $0<\gamma<7/216$, and also in the undiscounted winner-only game. Finite-state Bellman inequalities control unilateral deviations, and absorption extends the argument to arbitrary infinite-horizon deviations. See the complete proof in [SOLUTION.md](SOLUTION.md) and the paper in [paper/](paper/).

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

The result does not classify arbitrary odds, capital or discount factors, nor establish subgame perfection. No person has peer reviewed this work.
