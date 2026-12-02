# Bounded-occurrence unsatisfiable CNFs

Source: arXiv:2405.16149v3, Section 6, unnumbered conjecture.

At width four the common minima are 77, 81, 85, 89 at $q=13,12,11,10$; other cases remain open.

Weighted clause dependencies give lower bounds, which are compared with constructions and finite checks.

Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in `results/`. The argument and its scope are in [SOLUTION.md](SOLUTION.md) and [paper/](paper/). An independent checker agrees, and two outside reviews found no gap; one also searched for prior results and found none. The work has not been reviewed by a person.
