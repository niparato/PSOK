# The nim-value of the removing game TER on P3 x P3 x P3 is 1

**Source.** B. J. Benesh, D. C. Ernst, M. Meyer, S. K. Salmon, N. Sieben, "Impartial geodetic removing games on grid
graphs", arXiv:2505.08655v2 (14 September 2026), Section 6, the remark right after Proposition 6.3 (p. 12):

> It seems reasonable to expect that nim(TER(Γ)) = 1 for pty(n1 · · · nd) = 1. Unfortunately, even the analysis
> for Γ = P3□P3□P3 seems quite complex.

**Result.** nim(TER(P3□P3□P3)) = 1, as the authors expected. The general expectation for odd lattices stays open.

## Definitions

The lattice graph $P_3\square P_3\square P_3$ has the 27 vertices $\{0,1,2\}^3$; two vertices are adjacent when they
differ by 1 in exactly one coordinate. A vertex set is (geodetically) convex if it contains every shortest path
between two of its vertices; the convex hull $[S]$ is the smallest convex set containing $S$. For a lattice graph,
$[S]=V$ exactly when $S$ meets every face of the box, that is, for each coordinate $j$ it contains a vertex with
$x_j=0$ and one with $x_j=2$ (source, Section 2.1).

In TER (source, Section 2.2) two players alternately select a previously unselected vertex. The game ends as soon
as the convex hull of the unselected vertices is no longer the whole vertex set, that is, as soon as some face of the
box has no unselected vertex left. Under normal play the player who cannot move loses. Write $R$ for the set of
unselected vertices. A position is terminal exactly when some face has no vertex in $R$; its value is 0.

## Proof

Number the vertices and identify $R$ with a 27-bit mask. For a nonterminal $R$ the options are $R\setminus\{v\}$ for
$v\in R$, and $G(R)$ is the mex of the values of the options. Removing a vertex strictly decreases the mask, so
computing $G$ for all $2^{27}$ masks in increasing order evaluates the recurrence exactly. Values are at most 27 and
are stored exactly. The value at the full mask is 1.

This is `verifier/ter_dp.cpp` (driven by `verifier/verify.py`): it uses no symmetry reduction, no stored value and no
conjecture. An independent second program, `ter_sym.cpp`, explores only the positions reachable from the start and
merges the 48 symmetries of the cube (2,818,240 representative positions). It also gives 1, and it shows that every
first move (removing a corner, edge, face or centre vertex) leads to a position of value 0. So the first player wins
and the value of the start is $\operatorname{mex}\{0\}=1$.

**Checks.** `small_check.py` computes TER on smaller lattices from the same definitions and reproduces the
source's parity results (Propositions 5.10, 6.2 and 6.3: the game value is 0 when the number of vertices is even and
nonzero when it is odd) on the cases it covers.

## Reproduction

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 small_check.py
clang++ -O3 -std=c++17 -o ter_sym ter_sym.cpp
./ter_sym
```

`verifier/build.py` compiles `verifier/ter_dp.cpp` with clang++ and `ter_sym.cpp` compiles
with the command above. The outputs are in `results/`. The dynamic programme takes a few seconds.
