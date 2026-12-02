# Hazard-free formula size

Source: arXiv:2411.09026v3, Section 7, Question 7.1.1.

Every function has a hazard-free formula of size $o(3^n)$; the $2^{n+o(n)}$ question remains open.

The proof counts prime implicants as an antichain and factors their common prefixes.

Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in `results/`. The argument and its scope are in [SOLUTION.md](SOLUTION.md) and [paper/](paper/). An independent checker agrees, and two outside reviews found no gap; one also searched for prior results and found none. The work has not been reviewed by a person.
