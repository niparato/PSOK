# KL-regularized bandits

Source: arXiv:2603.02155v2, Section 5, after Remark 5.4.4 の後.

Expected regret is at most $\eta K(19+26\log_2 T)$ in the stated range; the exact minimax regret remains open.

An index policy switches off its optimism bonus at high counts; a stopped-noise second-moment bound controls the remaining regret.

Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in `results/`. The argument and its scope are in [SOLUTION.md](SOLUTION.md) and [paper/](paper/). An independent checker agrees, and two outside reviews found no gap; one also searched for prior results and found none. The work has not been reviewed by a person.
