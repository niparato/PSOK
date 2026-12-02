# Does the RandomizedLST color bound hold?

The question is from Online Graph Coloring for k-Colorable Graphs, arXiv:2511.16100v2, Section 7.

**Result.** Yes: expected colors are at most 1.027 log₂ n + 21.

A binary merge reduction bounds the level tail by a one-variable invariant. The finite rational certificate checks all grid splits and diagonal maxima; monotonicity and interpolation extend the grid inequality to all real splits and induction extends it to all levels. Summing the resulting tail gives the constant 21. Definitions and the interpolation proof are in ../SOLUTION.md.

Run the following in this directory; outputs are in [results/](results/).

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

The independent checker agrees on its finite checks. Two independent reviews found no gap; one also found no earlier result. Optimality of the coefficient and Conjecture 7.4 remain open. This work has not been reviewed by a person. See the [English paper](paper/main.pdf) and [full proof](SOLUTION.md).
