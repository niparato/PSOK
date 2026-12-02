# Perpane graphs versus perfect cancellation graphs

## Question

arXiv:2509.10070v1, Section 4, Conjecture 1, asks: “A graph is perpane if and only if it is a perfect cancellation graph.”

## Answer

A 10-vertex counterexample has 21 edges and a perfect 30-gate network, but no perfect cancellation ordering.

## Method and verification

See [the complete proof](SOLUTION.md) and [the paper](paper/main.pdf). A checker independently written from the source definitions agrees. Two outside reviews found no gap; one searched for earlier results and found none. Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in [results](results/).

## Limitations

This work has not been reviewed by a person. See the proof for the precise scope.
