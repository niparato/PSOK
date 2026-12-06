# Finite-state upper bounds for generalized backgammon

Backgammon is Hard (arXiv:2106.16172v2) asks the question quoted in `SOLUTION.md`. With explicit boards or piece lists, sure-win USUR is in EXPTIME. With polynomial-bit circuit controllers KSKR is PSPACE-complete; computable known data can make KSKR and USKR halting-hard even with a periodic roll stream on a fixed board.

Run `py -3.12 check.py` from this directory. `py -3.12 check.py` passes all checks in a few seconds; its output is in `results/check.txt`. The conclusions depend on the specified encodings and sure-winning quantifiers; they do not classify every interpretation of the original question. The outside review found no mathematical gap and no prior matching classification in its search. It did not certify that the original hardness theorem automatically transfers to the sure-win language. The work has not been peer reviewed. The full proof is in `SOLUTION.md`; the paper is in `paper/`.
