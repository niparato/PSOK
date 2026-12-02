# A counterexample to Conjecture 6.1

Allin, Barkey and Clemens, *Ramsey-type results for Maker-Breaker games*, §6, “Concluding remarks and open problems”, p. 23 (notation restored from `paper.txt`):

> **Conjecture 6.1.** If $b\in\mathbb N$ and $G,H$ are graphs such that $G\to_{b+1}H$ holds, then $G\xrightarrow{\rm MB}_b H$.

**Result.** The conjecture is false: for $b=2$, $G=4K_{1,4}$ and $H=2P_3$, one has $G\to_3 H$ but $G\not\xrightarrow{\rm MB}_2 H$.

Here $kF$ denotes the disjoint union of $k$ copies of $F$, as in §2 of the paper. Each component of $G$ has a centre joined to four private leaves; there are no other edges. A $P_3$ is a path on three vertices. Copies are subgraphs, not necessarily induced. Two edges of one component of $G$ form a $P_3$, and every $P_3$ in that component uses its centre. Thus an edge set contains $H$ **if and only if** it has at least two edges in each of two distinct components. Neither $G$ nor $H$ is required to be connected in the conjecture.

**Ramsey arrow.** Take any colouring of $E(G)$ from a palette of three colours. In each component choose a colour appearing on at least two of its four edges, possible by the pigeonhole principle. Among the four chosen colours two coincide. Their two components supply vertex-disjoint paths in that colour, proving $G\to_3 H$.

**Game non-arrow.** Maker plays first, claiming one free edge per round; Breaker then claims up to two free edges. Say that Maker *scores* a component when she gets her second edge there. She needs to score two different components. The following guarding rule will be used repeatedly: if Maker has no edge in a component and at most three edges there are free, Breaker may leave it alone until Maker first enters it. On that turn he takes all remaining free edges there (at most two), so she can never score it. This costs nothing on turns when she plays elsewhere.

Call Maker's opening component $A$, and name the others $B,C,D$. Breaker opens by taking one edge in each of $B,C$. He guards $B,C$ by the rule above for the rest of the game. His other instructions, below, are only responses to plays in $A,D$; thus they never compete with the guarding rule for his two claims.

Until Maker plays again in $A$ or $D$, she has one edge in $A$ with three free there, and $D$ is untouched. If she never returns to this pair she cannot win. Otherwise consider her first subsequent move in the pair:

* **In $A$:** She scores $A$. Breaker takes one edge of $D$, leaving three free. He now guards $D$ just like $B,C$ and makes no further reply to moves in $A$. No second component can be scored.
* **In $D$:** Maker now has one edge in each of $A,D$ and there are three free in each. Breaker takes one free edge in each, leaving exactly two in each. He does not touch them again until Maker next plays in the pair. On that move she scores one of them, and he takes **both** remaining free edges in the other. If no such move occurs neither is scored. In either case at most one can be scored, and $B,C$ are still guarded.

All these replies use only free edges and respect the bias, including when fewer than two edges need to be claimed. Hence Breaker wins. This disproves the implication as stated, without asserting anything against its restriction to connected targets. $\square$

**Scope and checks.** The conjecture matches `problem.md`; Proposition 1.4 in the paper proves the bias-one case. Sections 3–5 address minimal winnable graphs and graph parameters. Checking §6 from the conjecture through the references shows that the subsequent questions, bounds and target equivalence result do not settle this implication. The previous proof covered single stars at every bias. The counterexample uses the disjoint union of just two two-edge stars: pigeonholing their colours forces two copies, whereas Maker's spending a second turn in one component lets Breaker protect another.

`tools/check.py` first searches small hosts and nonstar targets by relabelling six vertices, testing copy containment, edge-colourings and, for Ramsey candidates, exact minimax. For the counterexample it constructs the 20-vertex, 16-edge host and enumerates copies directly: choose two adjacent edges and another such pair on disjoint vertices. This gives $\binom42\binom42^2=216$ distinct edge sets (choose the components and the pairs within them). The script tests partial three-colourings against containment of these edge sets, rejecting precisely the branches already containing a monochromatic copy, up to permutation of unused colours. It also plays every possible Maker move against the specified Breaker policy, checking legality and testing Maker's edges against the same copy table after every claim. The proof above does not rely on a solver or on the small search.

Source: Ramsey-type results for Maker-Breaker games, arXiv:2609.02588v2, Section 6.
