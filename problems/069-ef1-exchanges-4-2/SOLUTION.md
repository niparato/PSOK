# Reaching EF1 by exchanges with 4 agents and 2 goods each: f(4,2) = 3

**Source.** S. M. Yuen, A. Igarashi, N. Kamiyama, W. Suksompong, "Reforming an Unfair Allocation by Exchanging
Goods", arXiv:2412.19264v2 (2 July 2026; Algorithmica). Section 5.1 (definition of $f(n,s)$, Theorems 5.1 and 5.2)
and Section 6:

> While our worst-case bounds for general utilities are already exactly tight in certain scenarios and almost tight
> generally, an open question is to tighten them for more than two agents when the number of goods in each agent's
> bundle is not divisible by the number of agents.

For $n=4$ agents with $s=2$ goods each, Theorems 5.1 and 5.2 give $2\le f(4,2)\le5$.

**Result.** $f(4,2)=3$. This settles the case $(n,s)=(4,2)$ of the question and raises the lower bound of the
source from 2 to 3.

## Definitions

There are $n$ agents and a set $M$ of goods; agent $i$ has an additive utility $u_i$ with nonnegative real values.
An allocation gives each agent a bundle; the bundles are disjoint and cover $M$. Agent $i$ is EF1 towards $j$ if
$A_j$ is empty or $u_i(A_i)\ge u_i(A_j\setminus\{g\})$ for some $g\in A_j$; the allocation is EF1 if this holds for all
ordered pairs. In an exchange two agents swap one good each. $f(n,s)$ is the least $k$ such that for every instance
with $n$ agents and every initial allocation in which each agent holds $s$ goods, some allocation reachable within
$k$ exchanges is EF1.

## Proof

Relabel goods so that agent $i$ starts with goods $2i$ and $2i+1$ (indices from 0); relabelling utilities at the
same time loses no instance. Breadth-first search over single swaps gives every allocation reachable within $k$
exchanges with its exact distance.

**Lower bound $f(4,2)\ge3$.** In `instance-4-2-2.json` the utilities are
$u_1=(1,2,16,4,32,8,64,128)$, $u_2=(16,1,2,4,32,8,64,128)$, $u_3=(1,2,64,128,4,8,16,32)$,
$u_4=(1,16,64,128,2,32,4,8)$ (goods $0,\dots,7$) and the initial bundles are $\{0,1\},\{2,3\},\{4,5\},\{6,7\}$.
Exactly 239 allocations are reachable within 2 exchanges and none of them is EF1 (`witness_check.py` checks all of
them with exact integers).

**Upper bound $f(4,2)\le3$.** Suppose an instance had no EF1 allocation within 3 exchanges. Then every allocation
$A$ reachable within 3 exchanges has an ordered pair $(i,j)$ with $u_i(A_i)<u_i(A_j\setminus\{g\})$ for every
$g\in A_j$: for $s=2$ these are 2 strict homogeneous linear inequalities in the utilities of agent $i$. Choosing
one failing pair for every reachable allocation therefore yields a system of strict linear inequalities (plus
nonnegativity) that must be feasible. `verifier/verify.py` searches all these choices with a lazy SAT encoding and
decides each candidate system by exact rational linear feasibility (`verifier/engine.py`, with the compiled
`verifier/linear.cpp` as a faster engine whose every answer is checked again in Python: a feasible answer by
substituting the returned rational vector into every row, an infeasible answer by its certificate). Every choice
is infeasible, so no instance needs more than 3 exchanges. The argument covers real utilities: a feasible real
system of rational strict inequalities has a rational solution.

The same program finds a feasible choice, hence a bad instance, for $k=2$, independently of `instance-4-2-2.json`.

## Reproduction

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 witness_check.py
```

The outputs are in `results/`. `order_cover.cpp` and `order_cover_sat.py` are a third, ordinal approach (compile `order_cover.cpp` with clang++; it
writes `masks.txt` for `order_cover_sat.py`, which looks for a cover by orders); the SAT run for $k=3$ did not finish, so it is not used here.

## What stays open

$f(n,s)$ for other $n$ and $s$ with $s$ not divisible by $n$, in particular $f(3,4)$ and $f(5,2)$.
