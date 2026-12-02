# Quantized inner-product estimation

Source: arXiv:2610.24890v1, Section 7, Conjecture 7.1.1.

The conjectured coefficient $\pi/4$ holds for specified restricted readers; the unrestricted conjecture remains open.

The proof bounds Gaussian information through supersets of the actual reads.

Run `py -3.12 check.py` and `py -3.12 indep_check.py`; outputs are in `results/`. The argument and its scope are in [SOLUTION.md](SOLUTION.md) and [paper/](paper/). An independent checker agrees, and two outside reviews found no gap; one also searched for prior results and found none. The work has not been reviewed by a person.
