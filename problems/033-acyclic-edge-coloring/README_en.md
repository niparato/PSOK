# Acyclic edge coloring at maximum average degree 7/2 and maximum degree at least 14

## Question

In an acyclic edge coloring, incident edges have distinct colors and every two color classes form a forest. A vertex of maximum degree $\Delta$ needs $\Delta$ colors. For finite simple graphs of maximum average degree at most $7/2$, how large must $\Delta$ be for this many colors to suffice? Maximum average degree is the largest average degree of a nonempty subgraph.

Theorem 17 and the calculation in Lemma 24 of Basavaraju et al. give the sufficient threshold 80 for maximum average degree *strictly below* $7/2$. Theorem 1.5 of Cohen, Havet and Müller includes equality for sufficiently large maximum degree. [Basavaraju et al.](https://ir.cwi.nl/pub/18580/18580.pdf#page=13) · [Cohen et al.](https://ir.cwi.nl/pub/14754/1-s2.0-S1571065309001115-main.pdf#page=2)

## Answer

**If the maximum average degree is at most $7/2$ and $\Delta\ge14$, exactly $\Delta$ colors suffice.** This includes maximum average degree equal to $7/2$. The case $\Delta=13$ remains open here. This manuscript has not been peer reviewed. [Paper (PDF)](paper/main.pdf) · [Source](paper/main.tex)

## Proof

Fix a palette of $D\ge14$ colors. In a minimal counterexample of maximum degree at most $D$, deleting a vertex and exchanging colors bounds both the sum of the endpoint degrees on a path through a degree-two vertex and the number of degree-two neighbors of an endpoint. Charge transfers to vertices of degree two or three then leave every vertex with at least $7/2$. Equality everywhere forces $D=14$ and a graph obtained by subdividing every edge of a loopless 14-regular multigraph once. Such a subdivision admits an explicit 14-coloring. [Full proof and construction](SOLUTION.md)

## Verification

The independent checker covers 122 degree and ordering cases for unbounded $D$. For the local exchange and extension it checks 91 admissible boundary pairings over 10 representative color pairs. On the illustrative graph of maximum degree 13 it verifies that all 78 pairs of colors induce forests. [Checker](check.py) · [Recorded output](results/run_check.txt)

Run from this directory with Python 3.10 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install z3-solver
.venv/bin/python check.py
```
