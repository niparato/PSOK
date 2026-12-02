# A tail bound for RandomizedLST

**Question (Section 7, “Conclusion”, of the supplied arXiv:2511.16100v2; mathematical typography restored):**

> Conjecture 7.3. RandomizedLST uses at most $1.027\log_2 n+O(1)$ colors for any bipartite graph $G$.

**Result.** For every fixed bipartite input and arrival order on $n\ge1$ vertices, the expected number of colors used by RandomizedLST is at most $1.027\log_2 n+21$.

The expectation is over the coloring algorithm, not over the graph: see the oblivious-adversary model and Sections 5.2 and 5.5. The label and statement in `problem.md` agree with the paper. A distinction relevant to the proof is that Table 3 is an upper-bound computation for general trees, whereas the experiment giving “around 1.027” at the end of Section 5 concerns a complete binary tree. Neither computation proves the conjecture. I checked the occurrences of RandomizedLST, 1.027, and the conjecture in `paper.txt`, including the end of Section 5 (Theorem 5.15 gives 1.034), Section 6 (a lower bound), and the conclusion through the end of the file. Conjecture 7.4 is followed by acknowledgments and references, not a proof or an appendix. No later source is needed here.

The proof bounds the probability of reaching level $t$ by a function of **one real variable**, proportional to the leaf count divided by $r^{t-1}$. The key is to certify the same function for all levels and *all* divisions of that variable between two children. Section 3 below gives the finite integer calculation and the argument extending it to all real divisions.

## 1. From a coloring to binary merges

Vertices arrive with their edges to earlier vertices and must be colored immediately and irrevocably. A level-$l$ component uses colors at most $2l$; its top pair is $(2l-1,2l)$ and at least one of these colors occurs. It is *matched* if the vertices using the pair respect a single assignment of its two colors to the component's two bipartition sides. Fix a bipartition of the final graph. The assignment for a matched component (its orientation) is unique even if only one color of the pair occurs.

Here is Algorithm 5 with the two randomizations of Section 5.2. If the arriving vertex touches no old component, it starts a level-1 component, choosing either color of its pair with equal probability. Otherwise take the maximum level $M$ of the components it joins. If the level-$M$ components agree in orientation at that pair, the new vertex takes the color for its side, and the new level is $M$. Lower-level components have no color in the pair. If the orientations disagree, the new vertex starts the pair at level $M+1$ by a fresh fair choice. In all cases the new component is matched at its own level.

The **merge forest** has a node for each arrival; its children are the nodes that last formed the old components it joins. Each such component is consumed only once. The fixed input order and graph determine the forest without using the colors. Conditional on the past sequence of levels, the current components' orientations are independent fair bits. Indeed, initially there are no bits. A new singleton uses a fresh bit. At a merge with $c\ge1$ maximal children, the event of agreement concerns just their $c$ bits and has probability $2^{1-c}$. Conditional on agreement the common bit is fair by complementation. Conditional on disagreement (if possible) the new bit is fresh and fair. Neither event conditions any surviving component's bit. This proves the assertion by induction. In particular, the joint level law is obtained by putting 1 at leaves and using independent random choices at merges: given child levels, return their maximum $M$ with probability $2^{1-c}$ and $M+1$ otherwise. These are the same successive conditional laws. Subtrees with disjoint nodes thus have independent levels. All ancestors dominate their descendants in level, so the number of colors is at most twice the maximum forest-root level.

We can upper-bound each tree-root level in stochastic order (at every tail threshold) by that of a **full binary** tree with the same number of leaves. Here are the details. Contract a one-child node, whose level is copied. For a node with $k\ge2$ children, use $k-1$ binary merges that fold them together from left to right in a fixed order. A binary merge returns the larger level if unequal, and on a tie returns that level plus a fair bit. For fixed child levels of maximum $M$, the fold gives at least $M$. To finish at $M$, the accumulator after encountering the first $M$ must stay at $M$; at each of the other $c-1$ occurrences of $M$ the corresponding merge bit must be zero. These are fixed distinct positions with independent fair bits. Thus the probability to finish at $M$ is at most $2^{1-c}$, including when $c=1$. This dominates the original node's law: thresholds at most $M$ are certain for both, $M+1$ has the claimed ordering, and higher thresholds have original probability zero. For fixed tie bit a binary merge is nondecreasing in either level: crossing from below the other level to equality gives at least that other level, and crossing above equality gives at least the former tie result. Thus replacing children with stochastically larger independent children cannot decrease any fold tail (couple each pair by the same uniform quantile, independently across pairs). Induction from the leaves proves the reduction, including a tree consisting of one leaf. No bound on the number of new internal nodes is required. The total leaf count across the forest is still at most $n$.

## 2. The binary operator and the invariant needed

For two independent binary-tree child levels, write $a,b$ for their probabilities to reach $t$ and $c,d$ for their probabilities to reach $t-1$, respectively, where $t\ge2$. The parent's probability to reach $t$ is

$$F(a,b;c,d)=a+b-ab+\tfrac12(c-a)(d-b).$$

Either some child reached $t$, or both were exactly $t-1$ and the tie bit was one. On $0\le a\le c\le1$, $0\le b\le d\le1$, this function is between zero and one (the product term is at most $(1-a)(1-b)$ before the factor $1/2$). It is nondecreasing under coordinatewise increases within this domain: its slopes in $a,b$ are $1-(b+d)/2,1-(a+c)/2$, and those in $c,d$ are $(d-b)/2,(c-a)/2$. One may raise the upper coordinates $c,d$ first.

Set

$$A=77137,\qquad B=20000,\qquad r=A/B,\qquad N=4000.$$

We will prove there are functions $Q,U:[0,\infty)\to[0,1]$ with $Q(z)=1$ for $z\ge N$, $Q(z)\le z$, and

$$Q(x)\le U(x),\qquad Q(rx)\le U(x),\qquad
 F(Q(x),Q(y);U(x),U(y))\le Q(x+y) \tag{1}$$

for all $x,y\ge0$. The auxiliary function $U$ makes it possible to certify the dilation and the two-child operation on the same grid.

## 3. Certificate for (1)

**Finite calculation.** Let $D=2^{80}$. Use two integer vectors $q,u$ indexed from 0 to $N$, and write $p_i=q_i/D$, $v_i=u_i/D$. Let $P,U$ be the linear interpolants of $p_i,v_i$ on unit intervals, extended constantly past $N$. The finite facts used are:

1. Both vectors are nondecreasing, start at 0, end at $D$, and $q_i\le u_i$ throughout. Also $u_1^2\le4Dq_1$ and $q_2\ge4q_1$.
2. $P(rx)\le U(x)$ at $x=i$ and $x=j/r$ for $0\le i,j\le N$ integral.
3. For $2\le m<N$ with $q_m<D$, for **each** $1\le a\le\lfloor(m+1)/2\rfloor$, $b=m-a$,
   $$p_m-F(p_a,p_b;v_a,v_b)\ \ge\ \tfrac12(v_a-v_{a-1})(v_{b+1}-v_b). \tag{2}$$

Here is a reproducible specification of the vectors (all working coordinates in this paragraph are integers in units of $1/D$). It also avoids including a table of thousands of numbers. Start with $s_i=0$ for $i<800$, $s_i=D$ otherwise. Repeat the following step 35 times, using the output $q$ as $s$ for the next step; use the final step's $q,u$ for facts 1–3.

* Let $L$ linearly interpolate $s$, constant after $N$. Set $h_i=\lceil L(ri)\rceil$, initially $u=h$. For each $0\le i<N$, let $e$ be the maximum of zero and all $\lceil s_j-(1-f)h_i-f h_{i+1}\rceil$ with $ri<j\le\min(N,r(i+1))$ integral, $f=j/r-i$. If $h_{i+1}+e>D$, set $u_i=u_{i+1}=D$; otherwise raise each of these two entries to at least its respective $h$ entry plus $e$. Then reset $u_0=0$, raise $u_1$ to at least $\min(D,4s_8)$, and take prefix maxima.
* Set $q_0=0$, $q_1=\max(1,\lceil u_1^2/(4D)\rceil)$. For $m=2,\ldots,N-1$ use the splits $a,b$ of (2). Let $J$ be the maximum of zero and the following integers over those splits:
  $$2((q_a+q_b)D-q_a q_b)+(u_a-q_a)(u_b-q_b)+(u_a-u_{a-1})(u_{b+1}-u_b).$$
  Set $q_m$ to the maximum of $q_{m-1},m^2,\lceil J/(2D)\rceil$, also including $4q_1$ if $m=2$. If it reaches or exceeds $D$, fill this and all later entries with $D$ and stop this step. Always set $q_N=D$.

`tools/check.py` builds the vectors and **independently checks** facts 1–3 on the returned pair, not a convergence criterion for an infinite iteration. For fact 2 it evaluates both knot lists by integer quotient and remainder. For fact 3 it multiplies (2) by $2D^2$ and tests the inequality for every indicated split. Thus no accuracy or optimality property of the search for the vectors is needed.

**Extension to real arguments.** Use $Q(x)=p_1 x^2$ for $0\le x\le1$ and $Q(x)=P(x)$ for $x\ge1$. Then $Q\le P\le U$, $Q(x)\le x$ (use $Q\le1$ past 1), and $Q=1$ past and at $N$. Fact 2 gives $P(rx)\le U(x)$ everywhere, since the difference is affine between consecutive points of the combined knot lists and constant beyond $N$. This proves the dilation part of (1).

If $x,y\in[0,1]$, the left side of the merge inequality in (1) is at most
$$p_1(x^2+y^2)+\tfrac12 v_1^2 xy\ \le\ p_1(x+y)^2.$$
Here $Q\le U$ allows bounding the two differences by $U(x)=v_1 x$ and $U(y)=v_1 y$. For $x+y\le1$ this is exactly the required majorant. On $[1,2]$ the chord from $p_1$ to $p_2\ge4p_1$ dominates the convex quadratic $p_1 z^2$. This handles the whole first square, including its boundary.

Elsewhere assume by symmetry $x\le y$. If $x+y\ge N$ the inequality follows from $F\le1$. For the remaining squares take $x\in[i,i+1]$, $y\in[j,j+1]$ with $0\le i\le j<N$, $j\ge1$. By monotonicity it suffices to bound
$$H(x,y)=F(P(x),P(y);U(x),U(y))\ \le\ P(x+y),$$
since $x+y\ge1$. At integer pairs with sum $m$ this holds: a zero argument gives equality, $p_m=1$ gives a trivial bound (use the constant extension for $m>N$), and otherwise use (2) with the smaller positive argument first and discard its nonnegative right side.

Inside the square $H$ is bilinear (affine in each variable separately). The only interior change of slope of the target that needs consideration is the diagonal $x+y=m=i+j+1$. Write $x=i+f,y=j+1-f$ there, $0\le f\le1$. With $\Delta v_i=v_{i+1}-v_i$ and similarly for $p$, the mixed coefficient of $H$ on the square is
$$C=-\Delta p_i\Delta p_j+\tfrac12(\Delta v_i-\Delta p_i)(\Delta v_j-\Delta p_j)\ \le\ \tfrac12\Delta v_i\Delta v_j,$$
by expanding and using nonnegative increments. Its value on the diagonal is
$$(1-f)H(i,j+1)+f H(i+1,j)+C f(1-f).$$
If $p_m=1$, the bound follows again from $F\le1$. Otherwise the first endpoint is at most $p_m$; at the second endpoint (2) applies with $a=i+1,b=j$ (so $a\le b+1$), and gives a surplus of at least $\Delta v_i\Delta v_j/2$ below $p_m$. This surplus weighted by $f$ covers the mixed term, since $f(1-f)\le f$. The entire diagonal satisfies the inequality. On the four outer edges the difference $H-P(x+y)$ is linear between the corners, so is nonpositive. Finally, on either triangle cut out by the diagonal, for fixed $x$ the same difference is affine in $y$ and its endpoints are on edges just checked. This proves (1) throughout. In particular the check is not sampling fractional splits and presuming the maximum occurs at an integer split.

## 4. Applying the invariant

For any full binary tree with $s\ge1$ leaves and any integral $t\ge1$, the root reaches $t$ with probability at most $Q(Ns r^{1-t})$. Induct on the tree for all thresholds simultaneously. For $t=1$ the bound is 1. At a leaf with $t\ge2$ the probability is zero. At an internal node with $t\ge2$, let $x,y$ be $N r^{1-t}$ times the left and right leaf counts. The child tails at $t$ are bounded by $Q(x),Q(y)$; at $t-1$ they are bounded by $Q(rx),Q(ry)$, hence by $U(x),U(y)$. Independence, monotonicity of $F$, and (1) give the bound $Q(x+y)$, as required.

Let $Z$ be the maximum original root level. By Section 1, the preceding bound, $Q(z)\le z$, and the union bound over roots with total leaf count at most $n$,
$$\Pr(Z\ge t)\le\min(1,Nn r^{1-t}).$$
Let $h=\lceil\log_r(Nn)\rceil$. Sum the first $h$ tail probabilities using 1, and at $t=h+1+j$ use $r^{-j}$ for $j\ge0$. Thus $\mathbb E Z\le h+r/(r-1)$. Since $r>3$ and $N<3^8$, twice this expectation is at most
$$2\log_r n +2\log_r N+2+2r/(r-1) \ \le\ 2\log_r n+21.$$
Finally $A^{1027}\ge 2^{2000}B^{1027}$ by integer comparison, hence $2/\log_2 r\le1027/1000$. The color bound of Section 1 now gives the result.

Besides the finite facts and the final constant comparisons, the checker exhausts all simple graphs on the fixed order with one through five vertices, filtering by bipartiteness. It enumerates the actual color choices using matching of the top pair, checks properness and the level-based color bound, and compares the full level-vector distribution to the independent merge model. These small tests exercise the reduction; the all-size argument is the invariant, not an extrapolation of those tests.


Source: Online Graph Coloring for k-Colorable Graphs, arXiv:2511.16100v2, Section 7.
