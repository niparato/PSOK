Source: arXiv:2509.10070v1, Section 4, Conjecture 1.

# A counterexample to Conjecture 1

**Question (Cao et al., Section 4, “Concluding remarks”).**

> Conjecture 1. A graph is perpane if and only if it is a perfect cancellation graph.

**Result.** The conjecture is false: the graph below on 10 vertices has a perfect 30-gate graphic parity network but no perfect cancellation ordering.

**Source check.** In the supplied `paper.txt` (arXiv:2509.10070v1), Section 1 states the conjecture in prose; the *numbered* statement is in Section 4, not Section 1 as `problem.md` says. Theorem 1.4 gives the direction from perfect cancellation to perpane. The chordal-graph inclusion is explained in Section 2.2, not Theorem 1.3 (which is a synthesis size bound). Checking the subsequent sections and appendix topics: Section 3 treats recognition, Section 4 still calls the converse open (its Figure 5 concerns individual networks, not graphs lacking an ordering), and Appendices A–F provide background and proofs on inversion, a girth construction, block decomposition, randomized synthesis, and recognition. None settles the converse.

## Definitions

The graphs are finite and simple. For a graph with $n$ vertices, $m$ edges and $c$ connected components, use one wire per vertex $v$, initially carrying the term $\{v\}$ (the bit $x_v$). A set denotes the XOR of its members' input bits. A CNOT with control $u$ and target $v\ne u$ replaces the target term by its symmetric difference with the control term and changes nothing else. A graphic parity network must exhibit $\{u,v\}$ on a wire at some time for every edge $uv$, and restore all initial terms to their original wires. It is perfect if its size is $m+n-c$; a graph admitting one is *perpane*.

For a linear ordering $\sigma$, let $N^+_\sigma(v)$ be the neighbors of $v$ later than $v$. A subset is $\sigma$-linked if vertices consecutive in its restricted order are adjacent (vacuously so for at most one vertex). A perfect cancellation ordering requires $N^+_\sigma(v)\cap C$ to be $\sigma$-linked for every $v$ and every component $C$ of $G-v$. A perfect cancellation graph is one with such an ordering.

## The graph and its circuit

Use a hub $h$, three vertices $1,2,3$, and, for each $1\le i<j\le3$, two distinct vertices of type $ij$. Write $H=G-h$. In $H$, each vertex of type $ij$ is adjacent to exactly $i$ and $j$, and there are no other edges. In $G$, $h$ is adjacent to every vertex of $H$. Thus $G$ is connected, $n=1+3+6=10$, and $m=9+2\cdot6=21$.

Use the following gate list, taking vertices of each type in either fixed order and types in lexicographic order within each loop:

1. For each vertex $t$ of type $ij$, apply $i\to t$.
2. For $k=1,2,3$ in increasing order, apply $k\to h$, then $h\to t$ for each $t$ whose type contains $k$, then $k\to h$ again.
3. For each $t$ of type $ij$, apply $j\to t$.

Wires $1,2,3$ are never targeted. During iteration $k$ the first gate on $h$ produces $\{h,k\}$, covering edge $hk$, and the second gate targeting $h$ returns it to $\{h\}$. In particular the stated control term is available for the whole inner loop. For each $t$ of type $ij$, the successive terms on its wire are exactly

$$\{t\},\quad\{t,i\},\quad\{t,h\},\quad\{t,j\},\quad\{t\}.$$

Indeed the two controls from the middle stage carry $\{h,i\}$ and $\{h,j\}$ in that order since $i<j$. This accounts for all three edges incident with $t$ and restores its wire. These and the hub-to-number edges exhaust $E(G)$. There are four gates targeting each of the six type vertices and two gates targeting the hub in each of three iterations, hence $4\cdot6+2\cdot3=30=21+10-1$ gates. This proves perfection directly.

## Why no ordering works

Suppose $\sigma$ is a perfect cancellation ordering. Partition $H$ into the set $A$ before $h$ and the set $B$ after $h$. Deleting any non-hub vertex leaves the universal hub, hence a connected graph. Deleting the hub also leaves a connected graph: in $H$ every pair of numbered vertices has a common type vertex, and each type vertex touches a numbered vertex. Thus the ordering test uses the full later-neighbor set at every vertex. In particular the test at $h$ says that $B$ is linked, so $H[B]$ is connected if $B$ is nonempty.

The crucial restriction is that **both $H[A]$ and $H[B]$ are forests, and each vertex of $A$ has at most one neighbor in $B$**. Indeed $H$ is bipartite (numbered vertices versus type vertices), so the $H$-neighbors of any one vertex are independent. For $v\in A$, its later-neighbor list consists of later $H$-neighbors in $A$, then $h$, then its neighbors in $B$. Neither group on one side of $h$ can have length two or more: its first two entries would be consecutive nonadjacent neighbors. For $v\in B$ the entire list consists of later $H$-neighbors in $B$, again of length at most one. In either part the earliest vertex on a cycle within that part would have two distinct later neighbors there, proving the forest assertion.

For each pair $i,j$ of numbered vertices, they and their two type vertices form a four-cycle in $H$. If $i,j$ are both in $B$, neither type vertex can lie in $A$ (it would have two neighbors in $B$). This puts the whole cycle in $B$, impossible. So at most one numbered vertex is in $B$, and some pair $i,j$ is in $A$. At least one of its type vertices $t$ must lie in $B$, since $A$ too is acyclic. But $t$ is isolated in $H[B]$: its only $H$-neighbors are $i,j$. By the nonempty connectedness condition at the hub, $B=\{t\}$. Now all three numbered vertices are in $A$, and choosing a different pair puts its whole four-cycle in $A$ (neither of its type vertices is $t$). This final contradiction excludes every ordering, including placements of the hub at either end. Together with the circuit it disproves the converse of Theorem 1.4.

**Exact check.** `check.py` constructs the edge set, computes components, counts vertices, edges and gates, replays the CNOTs on bit masks of formal variables, and tests edge coverage and wire restoration. Independently of the forest argument, it tests every vertex permutation against the componentwise linked-set definition. It also does these tests on the smaller cases obtained by using just one copy of some types, up to permutations of the numbered vertices. No computation is needed for the proof above.
