# A last-iterate rate without restarting

Source: Yang Cai and others, Last-Iterate Convergence Properties of Regret-Matching Algorithms in Games, arXiv:2311.00676v2, 2025. https://arxiv.org/abs/2311.00676

**Question.** Section 7 (Conclusions), p. 10, unnumbered, of Cai et al., *Last-Iterate Convergence Properties of Regret-Matching Algorithms in Games* (the supplied arXiv:2311.00676v2):

> Several questions remain open, including giving concrete rates for (non-restarted) ExRM+, SPRM+, and alternating PRM+.

**Result.** For every finite two-player zero-sum matrix game, both non-restarted ExRM+ and non-restarted SPRM+ with a sufficiently small explicit constant step have a geometric last-iterate duality-gap bound from every initialization of the paper; this does not address alternating PRM+.

**Source check.** The projection in the supplied question summary is misstated: Algorithms 3 and 4 in §2 project onto the product of *clipped* orthants, not onto the orthant. The distinction is used below. I checked the theorem statements in §§3–5, §6 (experiments), and the appendix contents and corresponding results: A–E concern alternating updates, properties of the operator, examples, and Theorem 1 for ordinary RM+; F and G prove the main ExRM+/SPRM+ results; H gives experimental details. Theorems 2 and 5 are asymptotic, 3 and 6 bound the best iterate, and the linear rates in 4 and 7 require restarts. None gives the estimate below.

## Setting and constants

The row player minimizes and the column player maximizes $x^TAy$, where $A$ is a real $d_1$ by $d_2$ matrix, both dimensions positive. Write $Z=\Delta_{d_1}\times\Delta_{d_2}$, where each simplex consists of nonnegative vectors of sum one. Write $C=Z_{\ge}$ for the product with each equality of sums replaced by $\ge1$. Use the usual Euclidean norm unless indicated. For $w\in C$, $g(w)=(x,y)$ divides each block by its own sum. Set
\[
 G(x,y)=\max_j (A^Tx)_j-\min_i(Ay)_i,\qquad
 F(w)=(Ay-(x^TAy){\bf1},\ (x^TAy){\bf1}-A^Tx).
\]
Here $G$ is the duality gap: it is nonnegative since the payoff lies between the displayed extrema. Its zero set $S$ consists of the saddle points (Nash equilibria): neither player can improve against the other. Write $P$ for Euclidean projection onto $C$.

Use the following common notation for the paper's precise updates. Start at $w^0=u^0\in Z$. At iteration $t$, omit superscripts and compute
\[
 h=P(w-\eta F(u)),\qquad w^+=P(w-\eta F(h)).
\]
For ExRM+ take $u^+=w^+$: then $w=z^t$ and $h=z^{t+1/2}$. For SPRM+ take $u^+=h$: then $w=w^t$, $u=z^{t-1}$, $h=z^t$. Superscript $+$ means the value at $t+1$. No iterate is rescaled except inside evaluations of strategies. The third algorithm mentioned in the quotation, not used here, is Appendix A, Algorithm 8: starting with zero regret vectors and a strategy in $Z$, each player in row-then-column order adds its instantaneous regret vector to its regret vector and clips at zero, then adds that same instantaneous regret once more to the updated vector, clips, and normalizes to play. The column uses the new row strategy; instantaneous regrets are the negatives of the corresponding blocks in the formula for $F$ at the strategies used, and zero normalizes to uniform there.

Take
\[
 D=\max(d_1,d_2),\quad M=\max(1,\max_{ij}|A_{ij}|),\quad B=4D,\quad L=8D^2 M,
 \qquad 0<\eta\le (8BL)^{-1}.
\]
This is a choice within the paper's step ranges: its $L_F=\sqrt6\,\|A\|_{\rm op}\max(d_1,d_2)$ is at most $L$ by $\|A\|_{\rm op}\le DM$ (Cauchy–Schwarz on rows); the zero operator needs no restriction. No lower bound on the step or knowledge of an equilibrium is needed to run the algorithm.

Intersect $Z$ with the weak linear inequalities that specify a particular maximizing column and minimizing row in $G$, for each pair of indices. Call the resulting nonempty polytopes cells. Let $\delta$ be the minimum **positive** gap among all their vertices. If none exists the gap is identically zero, as proved below, and there is nothing to bound. Otherwise put
\[
 K=32B^2/(\delta^2\eta^2)+B/2,\qquad q=1-1/(4K).
\]
These constants are instance-explicit (cell vertices can be found by solving finite systems of active linear equalities); $0<q<1$ since $K\ge B/2\ge2$. We prove for every $t\ge0$
\[
 \boxed{\quad G(g(w^t))^2\le4L^2 B q^t,\qquad G(g(h^t))^2\le36L^2 B q^t.\quad} \tag{1}
\]
In particular these are rates on the current strategies, not on an average or a selected subsequence.

## Two elementary estimates

**Gap error bound.** $S$ is nonempty. For completeness, let $v=\min_x\max_j(A^Tx)_j$ (attained by compactness). For $\epsilon>0$ the compact convex set of vectors $A^Tx$ and the closed box $\{b:b_j\le v-\epsilon\}$ are disjoint. Choose a closest pair $k,b$ (minimize distance to the box on the compact set; the box projection is componentwise minimum with $v-\epsilon$). The nonzero $n=k-b$ is nonnegative and supported where $b_j=v-\epsilon$. For every $k'$ in the first set, differentiating squared distance to $b$ along the segment from $k$ gives $n^T(k'-k)\ge0$. Thus $y_\epsilon=n/\sum n_j$ satisfies $x^TAy_\epsilon\ge v-\epsilon$ for every $x$. A subsequential limit as $\epsilon\downarrow0$ gives the lower guarantee $v$, and any minimizing $x$ gives the upper guarantee $v$. They form a saddle pair.

Every point in a cell is a convex combination of its vertices: if the active constraints including equalities do not determine the point, move in both directions in their common nullspace up to a new tight constraint (finite endpoints by boundedness), and interpolate. Repetition increases active rank and ends at vertices. As $G$ is affine on each cell and nonnegative, the absence of any positive vertex proves the claimed zero-gap case. Otherwise for any $s\in Z$ choose such a decomposition in a cell containing it. The weight $\lambda$ on positive vertices is at most $G(s)/\delta$. Replace those vertices by one fixed saddle pair, leaving the other vertices alone. The result belongs to $S$, since $G$ is convex (a sum of maxima of linear forms) and all terms now have gap zero. Any two points of $Z$ have distance at most $2$ (in each block the squared distance is at most two by nonnegativity and simplex norm at most one). Thus
\[
 \operatorname{dist}(s,S)\le 2\lambda\le 2G(s)/\delta. \tag{2}
\]

**Lipschitz bounds on $C$.** Normalizing a block changes distances by a factor at most $1+\sqrt D\le2\sqrt D$: for $a,b$ with sums $r,s\ge1$, $a/r-b/s=((a-b)-(r-s)b/s)/r$, with $|r-s|\le\sqrt D\|a-b\|$. This factor works also for both blocks together. In strategy coordinates write $e=(x-x',y-y')$. The linear part $(Ay,-A^Tx)$ changes by at most $DM\|e\|$. The scalar payoff changes by at most $M\sqrt D(\|x-x'\|+\|y-y'\|)\le M\sqrt{2D}\|e\|$ by telescoping and the simplex constraints. Repetition of that scalar across both blocks costs at most another factor $\sqrt{2D}$. Thus $F$ on $C$ is Lipschitz with constant $6D\sqrt D M\le L$. In strategy coordinates $G$ changes by at most $M\sqrt D(\|x-x'\|+\|y-y'\|)$ by bounding each extremum separately, so $G\circ g$ on $C$ is also $L$-Lipschitz.

## Descent in a comparator-dependent metric

Fix any $(x_*,y_*)\in S$ and **independent** masses $1\le r,s\le B$. Write $p=(rx_*,sy_*)$. Use the inner product $\langle\ ,\ \rangle_p$ with weights $1/r,1/s$ on the respective Euclidean blocks, and its norm $|\cdot|_p$. Thus $|v|_p\le\|v\|\le\sqrt B|v|_p$. For every $h\in C$, writing $(x,y)=g(h)$,
\[
 \langle F(h),h-p\rangle_p=x^TAy_*-x_*^TAy\ge0. \tag{3}
\]
Indeed each regret block has zero inner product with its own strategy, the two scalar payoff terms from $p$ cancel, and the sign follows from the saddle inequalities. Importantly $P$ is **unchanged** in this metric: the two projection problems separate by block and multiplying their objectives by positive constants preserves their minimizers. Also $F$ is $L\sqrt B$-Lipschitz in this norm, so $\eta L\sqrt B\le1/8$.

Define
\[
 E_p(w,u)=|w-p|_p^2+\tfrac12|w-u|_p^2,
 \qquad a=|h-w|_p,\quad b=|w^+-h|_p,\quad c=|w-u|_p.
\]
For either update we claim
\[
 E_p(w^+,u^+)\le E_p(w,u)-\tfrac14(a^2+b^2+c^2). \tag{4}
\]
In this paragraph all products and norms are in the fixed metric. Projection gives $\langle v-Pv,k-Pv\rangle\le0$ for feasible $k$, by minimizing along a segment. Applying this to $w^+$ with $k=p$ and expanding the square gives
\[
 |w^+-p|^2\le |w-p|^2-|w^+-w|^2-2\eta\langle F(h),w^+-p\rangle.
\]
Drop the nonpositive term $-2\eta\langle F(h),h-p\rangle$ by (3). Expand $-|w^+-w|^2=-a^2-b^2+2\langle w-h,w^+-h\rangle$. Projection at $h$ with $k=w^+$ bounds this last inner product by $\eta\langle F(u),w^+-h\rangle$. Hence the error beyond $|w-p|^2-a^2-b^2$ is bounded by $2\eta L\sqrt B(a+c)b\le(a^2+c^2+2b^2)/8$ by $2ij\le i^2+j^2$. The next history term is zero for ExRM+ and $b^2/2$ for SPRM+. After subtracting the old history term $c^2/2$, the decrements have coefficients at least $7/8,1/4,3/8$ on $a^2,b^2,c^2$ respectively, proving (4).

In particular choose $r=s=1$. Initially $E_p\le4$ by the diameter bound and $w^0=u^0$. Hence at all steps $\|w-p\|\le2$, so $\|w\|\le2+\sqrt2\le4$. Each block sum of $w$ is between $1$ (feasibility) and $4\sqrt D\le B$. This use of an ordinary equal-mass comparator is only for boundedness.

## From descent to contraction

Let $E(w,u)=\min_p E_p(w,u)$ over the comparators above, remembering that the metric is part of each comparator. Equivalently minimize over the parameters $(r,s,x_*,y_*)$; their set is compact since $S$ is closed in $Z$, and the objective is continuous. At the current time fix a minimizing $p$ and use its $a,b,c$. A residual estimate follows from the projection at $h$ in the ordinary metric with test point $h+e_i$ for **each coordinate in either block** (feasible because there is no upper mass constraint). This gives $-F_i(u)\le(h_i-w_i)/\eta$. Consequently $-F_i(w)\le\|h-w\|/\eta+L\|w-u\|$. Adding the maxima of $-F_i(w)$ in the two blocks gives exactly $G(g(w))$. Therefore
\[
 G(g(w))^2\le 8B(a^2+c^2)/\eta^2, \tag{5}
\]
using $\eta L\le1$ and $(a+c)^2\le2(a^2+c^2)$.

Now upper bound the *same minimum* $E(w,u)$ using a **different** comparator. Take the actual block sums of $w$ (proved admissible), and choose a saddle pair closest to $g(w)$ (compactness). The squared position error in this comparator's metric is the sum of the two squared strategy errors multiplied by their corresponding masses, hence is at most $B\operatorname{dist}(g(w),S)^2$. The history term is at most $\|w-u\|^2/2\le Bc^2/2$ with $c$ still from the minimizing comparator. Using (2) and (5) gives
\[
 E(w,u)\le (4B/\delta^2)G(g(w))^2+Bc^2/2\le K(a^2+c^2).
\]
By (4) at the **old** minimizer and minimization at the next time, $E(w^+,u^+)\le E(w,u)-(a^2+b^2+c^2)/4\le qE(w,u)$. Induction gives $E(w^t,u^t)\le4q^t$. This argument does not assume descent in a single metric when changing the comparator.

Finally $G(g(p))=0$ and $\|w-p\|\le\sqrt{BE(w,u)}$. Also (4) and nonnegativity imply $a\le2\sqrt{E(w,u)}$, hence $\|h-p\|\le3\sqrt{BE(w,u)}$. Applying the Lipschitz bound for $G\circ g$ and squaring proves (1).

**Rate to a single limit, if measured in iterates instead of gap.** At each step use the current minimizing metric. The length of the two-segment path $w^t,h^t,w^{t+1}$ is at most $\sqrt B(a+b)\le\sqrt{2B(a^2+b^2)}\le\sqrt{32B}\,q^{t/2}$ by (4) and $E(w^t,u^t)\le4q^t$. The sum of these bounds from $t$ onward is $\sqrt{32B}\,q^{t/2}/(1-\sqrt q)$. Hence the path is Cauchy and has a common limit $w^\infty\in C$ by closedness. Its normalization is a saddle pair by (1) and continuity. For either $v^t=w^t$ or $v^t=h^t$, the squared distance to $w^\infty$ is at most $128B q^t/(1-q)^2$, since $1-\sqrt q=(1-q)/(1+\sqrt q)\ge(1-q)/2$. The same bound times $4D$ holds for squared distance of the normalized strategies to $g(w^\infty)$ by the normalization estimate. In the exceptional identically-zero-gap case every pure pair is a saddle, so every entry is smallest in its column and largest in its row. Thus entries are constant within each column and within each row, giving a constant matrix; $F=0$ and the path never moves.

**Exact checks.** `check.py` constructs the updates from the two block projections, enumerates small games, computes their cell vertices and equilibrium sets in strategy coordinates, and tests the squared inequalities (1)–(5), the mass and Lipschitz bounds, the squared two-segment length bound (using the equivalent sum-of-squares upper estimate), and the coefficient arithmetic. For (4)–(5) it samples admissible comparators (including unequal masses), not a discretized substitute for the minimum in the proof. The minimization and induction for all real games and times are analytical.
