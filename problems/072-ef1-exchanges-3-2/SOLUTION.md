# Reaching EF1 by exchanges with 3 agents and 2 goods each: f(3,2) = 2

**Source.** S. M. Yuen, A. Igarashi, N. Kamiyama, W. Suksompong, "Reforming an Unfair Allocation by Exchanging
Goods", arXiv:2412.19264v2 (2 July 2026; Algorithmica). Section 5.1 (definition of $f(n,s)$, Theorems 5.1 and 5.2)
and Section 6:

> While our worst-case bounds for general utilities are already exactly tight in certain scenarios and almost tight
> generally, an open question is to tighten them for more than two agents when the number of goods in each agent's
> bundle is not divisible by the number of agents.

For $n=3$ agents with $s=2$ goods each, Theorems 5.1 and 5.2 give $2\le f(3,2)\le3$.

**Result.** $f(3,2)=2$: from any allocation in which each of three agents holds two goods, some EF1 allocation is
reachable within two exchanges. With the source's lower bound this settles the case $(n,s)=(3,2)$.

## Definitions

Agents have additive utilities with nonnegative real values. Agent $i$ is EF1 towards $j$ in $A$ if $A_j$ is empty or
$u_i(A_i)\ge u_i(A_j\setminus\{g\})$ for some $g\in A_j$; an allocation is EF1 if this holds for every ordered pair.
An exchange swaps one good of one agent with one good of another. $f(n,s)$ is the least $k$ such that for every
instance and every initial allocation with $s$ goods per agent, some allocation within $k$ exchanges is EF1.

## Proof

Relabelling goods maps any initial allocation to $A_i=\{2i,2i+1\}$ ($i=0,1,2$) and preserves utility sums, EF1 and
exchanges, so it suffices to start there. Breadth-first search over single swaps gives exactly the 56 allocations
reachable within two exchanges.

Suppose an instance had no EF1 allocation among them. For each of the 56 allocations $B$ pick a pair $(i,j)$ that
fails EF1: for every $g\in B_j$, $u_i(B_j\setminus\{g\})>u_i(B_i)$. Since $|B_j|=2$, each of these inequalities has the
form $x_b>x_{a_1}+x_{a_2}$, where $x$ is agent $i$'s utility vector, $\{a_1,a_2\}=B_i$ and $b\in B_j$. A set of such
inequalities has a solution with $x\ge0$ if and only if the directed graph with the edges $a\to b$ ($a\in B_i$,
$b\in B_j$) is acyclic: if there is a cycle, the inequalities give $x_a<x_b$ along it, which is impossible; if there is
none, $x=2^{\mathrm{rank}}$ along a topological order satisfies every inequality because each good is worth more than
all goods before it together. Hence a bad instance exists if and only if some choice of one strict order of the six
goods per agent, with utilities $2^{\mathrm{rank}}$, makes all 56 allocations fail EF1.

Two programs written separately check that no such instance exists:

1. `verify.py` (the verifier) encodes the choice of failing pairs as a SAT problem with exact arithmetic and finds it
   unsatisfiable; it also rejects any claimed witness that admits an EF1 allocation within $k$ exchanges.
2. `order_check.py` goes through the 720 strict orders of the six goods for each agent (utilities
   $2^{\mathrm{rank}}$), records for each order the set of the 56 allocations in which that agent fails EF1 towards
   some other agent, keeps the maximal sets (60 per agent), and checks that no choice of one set per agent covers all
   56 allocations.

`control_check.py` checks the definitions on known cases: the binary instances of the source's Theorem 5.2 need more
than $k$ exchanges, as the theorem says, and a near miss does reach EF1 within $k$.

**Remark on rational witnesses.** For a fixed choice of failing pairs, the set of utility vectors satisfying the strict
inequalities is relatively open in the nonnegative orthant. So whenever a bad instance exists, one with rational
utilities exists as well; here none exists.

## Reproduction

```text
py -3.12 verify.py --params params.json --artifacts artifacts
py -3.12 order_check.py 3 2 2
py -3.12 control_check.py
```

The outputs are in `results/`. Run the verifier on a clean copy of `artifacts/` (it rejects unknown files).

## What stays open

$f(n,s)$ for other $n$ and $s$ with $s$ not divisible by $n$; see also problem 069 for $f(4,2)=3$.
