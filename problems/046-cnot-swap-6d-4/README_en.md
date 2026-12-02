# Minimum CNOT count for a remote transposition

For a single transposition at distance $d>1$, the minimum number of CNOT gates on any coupling graph is exactly $6d-4$.

See the complete [proof](SOLUTION.md) and [English paper](paper/main.pdf). Run `py -3.12 check.py` and `py -3.12 indep_check.py` from this directory; outputs are in [results/](results/). Both checkers require `python-sat`: install it with `py -3.12 -m pip install python-sat`. The finite checks do not replace the general proof. This result has not been reviewed by a person.
