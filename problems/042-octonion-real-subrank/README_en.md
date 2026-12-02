# Real subrank of octonion multiplication

## Question

arXiv:2503.17273v3, Section 4.4, Conjecture 4.15, asks: “The real subrank of the 8 × 8 × 8 multiplication tensor of the octonions equals 3.”

## Answer

The real subrank of the 8 by 8 by 8 octonion multiplication tensor is exactly 3.

## Method and verification

See [the complete proof](SOLUTION.md) and [the paper](paper/main.pdf). A checker independently written from the source definitions agrees. Two outside reviews found no gap; one searched for earlier results and found none. Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in [results](results/).

## Limitations

This work has not been reviewed by a person. See the proof for the precise scope.
