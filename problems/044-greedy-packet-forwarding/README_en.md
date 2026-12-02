# Constant competitiveness of greedy packet forwarding

## Question

arXiv:2603.06039v2, Section 5, Open Problem, asks: “We conjecture that Greedy has a constant competitive ratio, possibly 2, for online packet routing even when packet lengths are unbounded.”

## Answer

Greedy has asymptotic competitive ratio at least (n+1)/2 on a line with n(n+1)/2 forwarding routers, regardless of tie breaking.

## Method and verification

See [the complete proof](SOLUTION.md) and [the paper](paper/main.pdf). A checker independently written from the source definitions agrees. Two outside reviews found no gap; one searched for earlier results and found none. Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in [results](results/).

## Limitations

This work has not been reviewed by a person. See the proof for the precise scope.
