# Exponent bounds for two-choice linear probing

## Question

Amir Azarmehr, Michael A. Bender, William Kuszmaul, Rose Silver, The Power of Two-Choice Linear Probing, arXiv:2610.00688v1, Section 1, the unnumbered question following Theorem 1.1. See the exact quotation in [SOLUTION.md](SOLUTION.md).

## Answer and method

In the regime $\epsilon^{-1}=n^{o(1)}$, the infimum of exponents admissible in the source theorem lies in $[1/10,2/3]$. Expected insertion cost is between $\epsilon^{-11/10}/2048$ and $32\epsilon^{-5/3}$; fixed absent-key queries cost at least $\epsilon^{-1/10}/32768$, while fixed queries cost at most $4+36\epsilon^{-2/3}$. The source theorem proves non-explicit polynomial improvements. Its exponent is not stated as a unique exact power law. See the detailed argument in [SOLUTION.md](SOLUTION.md) and the short paper in [paper/](paper/).

## Reproduction and checks

Run `py -3.12 check.py` from this folder. The rerun completed: both fractional-moment drift inequalities on all 131328 grid cells, the merger laws for tables with $n=2$ through $9$, and the ordered-table checks for $n=2$ through $5$. See [results/check.txt](results/check.txt). The ordered-table checks fix the chosen hashes and do not test the effective-hash correction. The outside review identified a fixable gap in the ambiguous-hash implementation and searched earlier work; the solution adds the effective-hash ordering and comparison. The separately written independent checker [check/](check/) shares no code with check.py. It rigorously covers (L) with 2833 adaptive cells and (1) with 426 cells, checks the merger law for $n=2$ through $8$ on 466 history-weighted tables and 247 cyclic orders, and checks the effective-hash implementation for $n=2$ through $6$ on 563623 paired tables, 3363197 query starts, and 2725366 present-key queries. It also recomputes the numerical constants, reproduces the $n=8$ incorrect-implementation example, and detects four deliberate mutations. Run `py -3.12 check/independent_check.py` from this folder; see [results/independent_check.txt](results/independent_check.txt).

## Limitations

This is a partial result, not a resolution of the full source question. It has not been peer reviewed by a person.
