# Is the approximately 2.179 ratio tight for general truncated partition matroids?

The question is from On the Cost of Non-Adaptivity in Matroid Prophet Inequalities, arXiv:2607.02766v1, Section 5.

**Result.** Yes; caps at least three admit the smaller ratio 50/23.

Scale prophet selection probabilities by a constant and set independent item thresholds so each item passes with the required marginal probability. Bounds on global and local shortfalls imply sufficient feasibility; integrating tail probabilities gives the reward guarantee. The two small caps require separate rank-one comparisons; a limiting family matches the reciprocal bound. The analytic inequalities and exhaustive finite checks are detailed in ../SOLUTION.md.

Run the following in this directory; outputs are in [results/](results/).

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

The independent checker agrees on its finite checks. Two independent reviews found no gap; one also found no earlier result. The optimum ratio for general matroids is not addressed. This work has not been reviewed by a person. See the [English paper](paper/main.pdf) and [full proof](SOLUTION.md).
