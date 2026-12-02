# Does the Ramsey arrow imply a Maker win?

The question is from Ramsey-type results for Maker-Breaker games, arXiv:2609.02588v2, Section 6.

**Result.** No: b=2, G=4K₁,₄ and H=2P₃ give a counterexample.

In each four-edge star some color appears twice, and among four stars two such colors agree, giving two disjoint paths. Breaker guards two stars after the opening. If Maker scores the opening star, Breaker reduces the remaining untouched star to three free edges and guards it. If she enters that star first, Breaker reduces both active stars to two free edges and, when Maker scores one, takes both remaining edges in the other. Thus Maker scores at most one star. The independent checker exhausts all colorings and game continuations.

Run the following in this directory; outputs are in [results/](results/).

```sh
py -3.12 check.py
py -3.12 indep_check.py
```

The independent checker agrees on its finite checks. Two independent reviews found no gap; one also found no earlier result. The connected-target restriction is not resolved. This work has not been reviewed by a person. See the [English paper](paper/main.pdf) and [full proof](SOLUTION.md).
