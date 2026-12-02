# Alternation of stable cycles

## Question

arXiv:2602.11315v1, Section 5, Structural properties of stable cycles, asks: “We conjecture the following: in a two-player game, every stable cycle alternates players. This seems plausible, yet we do not know of the tools to prove it.”

## Answer

A rational 4 by 3 game has a stable simple 7-cycle with two consecutive row switches.

## Method and verification

See [the complete proof](SOLUTION.md) and [the paper](paper/main.pdf). A checker independently written from the source definitions agrees. Two outside reviews found no gap; one searched for earlier results and found none. Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in [results](results/).

## Limitations

This work has not been reviewed by a person. See the proof for the precise scope.
