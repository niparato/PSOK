# Beating one half on weighted growing trees

**Question.** Jiang and Zhang, arXiv:2410.21727v1, §6.2, “Upper Bound for Ordinal Algorithms,” p. 21 (unnumbered conjecture, immediately before the proof of Theorem 5):

> Algorithm 5 is very simple, and we conjecture that better algorithms exist when making full use of the values of edge weights. Nevertheless, we are able to show that it is optimal among ordinal algorithms.

**Result.** There is a randomized $9917/19800$-competitive online algorithm on all weighted growing trees, strictly improving on $1/2$ without a weight promise.

The conjecture is about improving Theorem 4, not about computing the optimal ratio. `problem.md` identifies the question correctly; the paper's Table 1 does give growing-tree hardness $2/3$ from the unweighted case. I checked the theorem statements, §§3–4 on rounding and cardinality, §5 on forests, and §6 through the end of `paper.txt`: §6.1 proves the $1/2$ guarantee, §6.2 uses ordinal indistinguishability, and only references follow. The earlier `PROOF.md` beat half only for narrow, widely separated weight bands. The algorithm below uses local weight comparisons **by factors**, not a partition of the weight domain.

## Model and algorithm

Root the tree at one endpoint of the first edge; write each arriving edge as $uv$, from its old parent endpoint $u$ to a fresh child $v$. A fractional matching has nonnegative edge masses summing to at most one at each vertex. On arrival we may set the new edge's mass and decrease old masses, never increasing them. Its value is the sum of mass times weight. OPT is the maximum weight of a set of edges with disjoint endpoints. All analysis is on an arbitrary fixed finite prefix. Ignore nonpositive edges in the matching decisions (their vertices are still available for later arrivals); OPT may omit them too.

Here are the parameters:
\[
 f=99/200,\quad h=1/100,\quad 2f+h=1,\quad r=3/2,\quad
 q=f+h/r=301/600,\quad t=(q-f)/f=4/297.
\]
The idea is to reserve $f$ on the heaviest child edge of every parent. This always fits, even if the parent is itself receiving $f+h$. Usually there is room for an extra $h$: use it on a comparable second choice if possible, and double up on the heaviest choice otherwise. In the latter case the child may need the extra capacity back, but must show a sufficiently valuable edge to take it.

At a vertex $u$, let $W_u$ be the maximum positive weight to a child yet seen (zero if none), and call the **first** edge of that weight its champion when $W_u>0$. There is no champion for $W_u=0$. A nonchampion positive-mass child edge will be called a backup. Perform the following steps on a positive arrival $uv$ of weight $w$, using $W=W_u$ from just before the arrival.

1. If $u$ has an incoming (parent) edge of weight $p$ and mass greater than $f$, and $w\ge tp$, trim that mass to $f$. Call this arrival *constrained* if the incoming mass is still greater than $f$, and *free* otherwise (no incoming edge counts as mass zero).
2. If $w>W$, clear the old outgoing masses, **except** that if the arrival is free, $W>0$ and $w\le rW$, retain $h$ on the old champion. Give the new champion mass $f$, plus $h$ if the arrival is free and $w>rW$.
3. If $w\le W$, then on a free arrival with $w\ge W/r$, trim the champion to $f$, clear any old backup, and give the new edge $h$. In every other case keep the old outgoing masses unchanged and give the new edge zero.

In particular, retaining $h$ in step 2 is a decrease on the old edge, not a new assignment. A nonpositive arrival changes nothing.

**Feasibility.** By induction each champion holds $f$ or $f+h$; there is at most one backup, of mass $h$, and it can coexist only with a champion of mass $f$. Indeed these are exactly the outgoing configurations produced at the parent endpoint, and the only change made from the child endpoint is a trim from $f+h$ to $f$. A champion is thus never too small to be trimmed to $f$ or $h$ ($0<h<f$). The largest incoming mass is $f+h$. On a free update the outgoing total is at most $f+h$, which fits with incoming at most $f$; on a constrained update either we keep the old allocation or replace it by total $f$. Nothing increases on an old edge; the new child was unused. This proves feasibility and legality from the empty initial state.

## Endpoint credit and the cost of constrained arrivals

At the end of the prefix, give $u$ credit $C_u$ equal to the weighted mass on its child edges. Thus $\sum_u C_u=\mathrm{ALG}$, and $C_u\ge fW_u$ by the champion invariant. Call $u$ *exceptional* if its incoming edge of weight $p$ **ever** held more than $f$ and $W_u\le rt p$. This is a classification for analysis, not an online test. The root is never exceptional.

**Coverage lemma.** For every positive edge $uv$ of weight $w$ with nonexceptional parent $u$,
\[
 C_u+C_v\ge q w.
\]

*Proof.* Set $M=W_u>0$ at the prefix and let $e$ be its champion. The arrival of $e$ was free, as was every later child arrival of weight at least $M/r$ at $u$. In fact either the incoming mass never exceeded $f$, or $M>rt p$, in which case all the stated arrivals had weight at least $M/r>tp$ and step 1 ensures freedom.

If there is a backup then it has weight at least $M/r$: at the birth of $e$ only a comparable old champion can be retained, and any subsequent backup also has to pass that weight test. It cannot be trimmed by its child endpoint since $h<f$. Hence $C_u\ge fM+hM/r=qM$. If there is no backup, then $e$ had weight strictly greater than $r$ times the preceding maximum when it arrived (including the first positive arrival). Otherwise the free arrival would have kept a backup. No later child of weight at least $M/r$ can have arrived either: it would have made a backup, which while $e$ is champion can only be replaced by another backup. Thus all child edges other than $e$ have weight at most $M/r$. For these, $C_u\ge fM\ge q w$ since $rf\ge q$.

It remains to cover $e=uv$ when there is no backup. It received $f+h$ initially. If it still has that mass, $C_u\ge(f+h)M\ge qM$. Otherwise it was trimmed at $v$: there was no replacement of the champion or creation of a backup at $u$ since its birth. Step 1 at $v$ requires a child edge of weight at least $tM$, so $C_v\ge fW_v\ge ftM$. Together with $C_u\ge fM$ this gives $(f+ft)M=qM$. This exhausts the cases. $\square$

For an exceptional parent the simpler $C_u+C_v\ge fW_u$ leaves a deficit to $qw$ of at most $(q-f)W_u$. We now bound the **sum** of the $W_u$ on which this deficit might be incurred, including vertices whose parent edges have since been discarded.

For each parent $a$, list in birth order all its child edges that ever exceeded mass $f$. Each did so at birth, and only by being a new record of weight strictly greater than $r$ times *every* previous child weight. Thus if the last listed weight is $L$, the list sums to at most $L\sum_{k\ge0}r^{-k}=3L\le3W_a$ (empty lists cost zero). Each exceptional $u$ corresponds to one such entry at its parent, of weight at least $W_u/(rt)$. Summation gives
\[
 \sum_{u\text{ exceptional}} W_u\le 3rt\sum_a W_a.
\]
For the latter sum select the champion edge of each $a$ with $W_a>0$. These edges, regardless of their masses, have at most one outgoing and one incoming per vertex. They form disjoint paths since the underlying graph is a tree. Alternating edges on each path partition their union into two matchings, whose weights are each at most OPT. Hence $\sum_a W_a\le 2\,\mathrm{OPT}$.

Sum the coverage inequalities, with the stated deficit at exceptional parents, over an optimal matching of positive edges. Its endpoints are disjoint, so no credit or exceptional-parent charge is needed twice. Nonnegative credits on unused vertices only help. Consequently
\[
 \mathrm{ALG}\ge \bigl(q-6rt(q-f)\bigr)\,\mathrm{OPT}
 =\frac{9917}{19800}\,\mathrm{OPT}
 =\left(\frac12+\frac{17}{19800}\right)\mathrm{OPT}.
\]
This includes OPT zero. The small trimming threshold matters twice: an exceptional vertex has a small maximum relative to its historical incoming weight, and only the *gap* $q-f$ in its coverage is lost.

## Online integral realization

Masses are multiples of $1/200$. Maintain 200 colors, each a matching, with an edge of mass $k/200$ present in $k$ colors. For any decreases remove the requisite number of its current colors (e.g. largest labels first). At the parent of the new edge, incident old colors are now disjoint, and the capacity inequality leaves enough unused colors for its entire allocation. Insert it in that many free colors (e.g. smallest labels first); the fresh child has none occupied. Induction proves the representation, with no color gaining an old edge. Choose one uniform color before the input and output its matching throughout. On every fixed input its expected value is the fractional value by linearity. This proves the claimed improvement in the paper's randomized model as well.

**Role of computation.** The preliminary shared-prefix exhaustive search in `tools/search_small.py`, also run by `tools/check.py`, looks for a finite obstruction with up to four arrivals and weights $1,2,3$; these weights need not obey the earlier band promise. It finds a policy on a sixths grid guaranteeing $7/12$ on this finite game, not an upper bound or the general algorithm. Each adversary move uses the growing-tree definition, subset matching OPT, endpoint capacities and decreasing old masses. The general proof above is analytic. The checker separately exhausts small histories for the stated rule, tests threshold and record boundary cases and histories with lost surpluses, checks the credit, geometric and path bounds and the exact colors, and verifies the rational constants. It retains the earlier promised-weight regression tests.


Source: Edge Arrival Online Matching: The Power of Free Disposal on Acyclic Graphs, arXiv:2410.21727v1, Section 6.2.
