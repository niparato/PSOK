# Regret complexity of best-arm retention

Conjecture 17 is false: for $n=s^2$, $m=n-1$, $b\ge s\ge2$ and $r=1/(128nb)$, every $r$-BAR policy has worst-case expected regret at least $sb/128$.

See the complete [proof](SOLUTION.md) and [English paper](paper/main.pdf). Run `py -3.12 check.py` and `py -3.12 indep_check.py` from this directory; outputs are in [results/](results/). The finite checks do not replace the general proof. This result has not been reviewed by a person.
