# A shorter backgammon finishing sequence

Charmoy's *Backgammon Ends with Probability One* (2010), Section 8, asks for an improvement to Proposition 7.1. We reduce the bound for a run of (3,6) rolls from 6008 to 2640. For reachable positions, we also give a position-dependent finishing word of length at most 2640 and a universal word of length 51697. Optimality remains open.

Run `py -3.12 check.py` and `py -3.12 indep_check.py`; the outputs are in `results/`. The proof is in `SOLUTION.md` and the paper is in `paper/`. An independent checker agrees on the local and small cases. A separate independent review found no gap; an outside review also found no gap and found no matching numerical improvement in its literature search. The work has not been peer reviewed.
