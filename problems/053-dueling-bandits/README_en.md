# Can the conjectured gap-weighted strong-regret bound be attained?

The question is from Tree-Guided Identify-Then-Exploit: A Unified Framework of Best Arm Identification and Regret Minimization for Dueling Bandits, arXiv:2606.01799v2, Section 7.

**Result.** Yes, for a known horizon and the stated Condorcet assumptions.

Geometric gap guesses drive budgeted tree capture and a one-sided qualification screen. Incorrect candidates pass with summable small probability; direct verification uses retained counts and a horizon-uniform confidence event. Summing phase costs and challenger-specific verification costs gives the claimed bound. Exact finite tests check the accounting, not the concentration inequalities; see ../SOLUTION.md for the proof.

Run the following in this directory; outputs are in [results/](results/).

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

The independent checker agrees on its finite checks. Two independent reviews found no gap; one also found no earlier result. The unknown-horizon setting is not addressed. This work has not been reviewed by a person. See the [English paper](paper/main.pdf) and [full proof](SOLUTION.md).
