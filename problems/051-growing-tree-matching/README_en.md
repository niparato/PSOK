# Can weighted growing-tree matching beat one half?

The question is from Edge Arrival Online Matching: The Power of Free Disposal on Acyclic Graphs, arXiv:2410.21727v1, Section 6.2.

**Result.** A randomized algorithm achieves 9917/19800.

The matching rule maintains fractional edge masses; endpoint credits cover optimum edges, while a geometric record argument bounds exceptional charges. Online rounding realizes the fractional matching. The proof in ../SOLUTION.md gives all constants and cases. Finite prefix enumeration checks the implementation but does not establish the universal guarantee.

Run the following in this directory; outputs are in [results/](results/).

```sh
py -3.12 check.py
py -3.12 indep_check.py
py -3.12 search_small.py
```

The independent checker agrees on its finite checks. Two independent reviews found no gap; one also found no earlier result. The optimum competitive ratio remains open. This work has not been reviewed by a person. See the [English paper](paper/main.pdf) and [full proof](SOLUTION.md).
