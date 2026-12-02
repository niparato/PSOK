# Random Chomp

For every board with more than one row and column, the first player wins with probability strictly less than one half. For a board of $n$ cells the gap is between $1/[n(n-1)]$ and $1/(2n)$, and the lower bound is attained. This settles Conjectures 1 and 2 of arXiv:2401.16670v1.

The proof pairs the first two entries in a random ordering of the cells. See [SOLUTION.md](SOLUTION.md) and the [paper](paper/main.pdf). To reproduce the finite checks, run `py -3.12 check.py` and `py -3.12 indep_check.py`. The results are in [results/](results/). The general probability is not given in closed form, and the result has not been reviewed by a person.
