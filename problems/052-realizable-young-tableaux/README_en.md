# Does every non-realizable tableau have the conjectured obstruction?

The question is from Realizable Standard Young Tableaux, arXiv:2302.09194v2, Section 4.

**Result.** No: an 8 by 10 tableau is a counterexample.

An additive score is nondecreasing in rank. Any balanced obstruction has zero total score difference, forcing all comparisons to lie in the ten equal-score pairs. Exhausting their 1024 subsets shows that only the empty selection balances both marginals. A positive weighted sum of the ten strict inequalities cancels identically, proving non-realizability. The complete tableau and exact identity are in ../SOLUTION.md.

Run the following in this directory; outputs are in [results/](results/).

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

An independent checker written from the paper's definitions (`indep_check.py`, output in `results/indep_check.txt`) confirms the result. Two independent reviews found no gap; one also found no earlier result. The smallest counterexample size is not determined. This work has not been reviewed by a person. See the [English paper](paper/main.pdf) and [full proof](SOLUTION.md).
