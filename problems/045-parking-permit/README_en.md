# Randomized competitive ratio of parking permits

The exact randomized competitive ratio, uniformly over menus of $K$ permit types and finite weather sequences, is $S_K$, where $S_1=1$ and $S_{h+1}=S_h+S_h/(e^{S_h}-1)$.

See the complete [proof](SOLUTION.md) and [English paper](paper/main.pdf). Run `py -3.12 check.py` and `py -3.12 indep_check.py` from this directory; outputs are in [results/](results/). The finite checks do not replace the general proof. This result has not been reviewed by a person.
