# Compact encodings of 2-cnf formulas

## Question

arXiv:2603.27774v3, Section 4.3, Conjecture 1, asks: “Every 2-CNF formula $\varphi$ on $n$ variables has a 2-CNF encoding $\varphi'$ such that $|\varphi'|\le (\frac14+o(1))\frac{n^2}{\lg n}$.”

## Answer

Every 2-CNF has an encoding with at most (1/4+o(1)) n^2/log_2 n clauses.

## Method and verification

See [the complete proof](SOLUTION.md) and [the paper](paper/main.pdf). A checker independently written from the source definitions agrees. Two outside reviews found no gap; one searched for earlier results and found none. Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in [results](results/).

## Limitations

This work has not been reviewed by a person. See the proof for the precise scope.
