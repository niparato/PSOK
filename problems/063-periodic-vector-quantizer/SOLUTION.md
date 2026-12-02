# Uniform ball error: entropy converses from unions of output balls (partial)

**Question.** Ling and Li, arXiv:2305.06788v4, Section VI, “Conclusion and Discussions” (unnumbered conjecture):

> The optimal normalized entropy of shift-periodic quantizers with error distribution uniform over the $n$-ball is still unknown. For $n = 2$, we conjecture that the optimal quantizer is based on the hexagonal lattice as in Example 15. For $n = 3$, we conjecture that the optimal quantizer is based on the face-centered cubic lattice as in Example 16.

**Result.** Every shift-periodic quantizer with uniform unit-ball error has normalized entropy greater than $-1.533$ bits in the plane and $-2.060$ bits in space, and at planar covolume $m\pi$ the sharp maximum mass of the largest $k$ outputs, for *each* $1\le k\le m$, is the area fraction covered by unit disks on a triangular array of site density $k/(m\pi)$.

The entropy bounds hold at **all** covolumes, improving the paper's Theorem 14 bounds of $-1.65142$ and $-2.06641$ in Examples 15–16. The sharp mass bound optimizes over both the period of the stated covolume and the quantizer. It extends the earlier largest-atom result ($m=k=1$); different $k$ need not have the same optimizing quantizer. The earlier achievability bounds $\bar H(Q)<-1.05$ and $<-0.85$ on the example lattices and the period-transfer result are retained below. The resulting intervals do not identify either entropy optimum.

The upper bounds are achievability inequalities, not comparisons against the *actual* entropies of the paper's quantizers. I checked the example statements, Section V (ensembles), the conclusion, and the appendix subjects in `paper.txt`: F proves the matching lemma, G–H prove bounds and I–J calculate the examples; none gives optimality. The paper uses $x-Q(x)$ rather than the sign in `problem.md` (immaterial for a centered ball), and requires a **preimage** basic cell in Definition 7.

## From matching by translations to entropy

Write $B$ for the closed unit ball, $V=|B|$ for its Lebesgue volume, and $\log$ for base two. A basic cell $S$ of a full-rank lattice $L=G\mathbb Z^n$ is bounded and tiles space disjointly by its lattice translates. We use measurable cells with boundaries assigned to break ties. A quantizer is measurable with countable range; Definition 1 requires $Q(x+v)=Q(x)+v$ for $v\in L$ and uniformly bounded error. Definition 2 takes the error law at a uniform input on a basic cell. In Definition 7 take $T=Q^{-1}(S)$ and $X_T$ uniform on $T$; then $\bar H(Q)=H(Q(X_T))-\log |\det G|$, with $H$ discrete Shannon entropy. Indeed $T$ is measurable as a countable union of output fibers, is bounded by bounded error and has one representative per lattice coset by equivariance. Changing representatives between any two basic cells preserves Lebesgue measure, since the change is a translation on each of countably many measurable pieces. In particular every such cell has volume $|\det G|$ by comparison with the basis parallelepiped.

**The first cases searched.** The covolume of any admissible period lattice is $mV$ for a positive integer $m$. In fact, partition $T$ by outputs $q$ in $S$. For the uniform input on $T$ the error density times $|T|$ is the sum of indicators of $Q^{-1}(q)-q$ over these outputs (translate each input piece). This sum is integer-valued a.e. on $B$ and equals $|T|/V$ there. Each cell is contained in $B+q$ up to a null set. In particular the formula for entropy in terms of probabilities $|Q^{-1}(q)|/|T|$ gives $\bar H\ge-\log V$.

We first searched the square and simple cubic alternatives at the smallest multiplicities $m=1,2$, allowing any nonempty pattern of output residues on the half-period grid, with an arbitrary common offset. This tests all possible *measurable cells* with the given pattern, not just nearest-neighbor cells. Write $L=\ell\mathbb Z^n$, $\ell^n=mV$, and take residue coordinates in $((1/2)L)/L\cong\mathbb F_2^n$. By translating both inputs and outputs one can put one occupied residue at zero. Let $H$ be the binary linear span of the candidate residues and $K$ its preimage in $(1/2)L$. If the error is uniform on $B$ and the output belongs to $K$, then the error reduced modulo $K$ must be uniform on a $K$-parallelepiped: it is just the input reduced modulo $K$, with the input uniform on $[0,\ell)^n$. Thus the count of $K$-translates of $B$ covering a point must a.e. equal $|H|/m$, the ratio of ball volume to $K$-cell volume, by summing the uniform density of $B$ over $K$. This necessary condition alone rejects every pattern.

Specifically, `check.py` enumerates all subsets containing zero of the $2^n$ residues. In half-period units it probes $y\in\{0,1/4,1/2,3/4,1\}^n$, counting the integer vectors $k$ with residue in $H$ and $\|y-k\|^{2n}(mV)^2<4^n$. Only coordinates from $-3$ through $3$ need testing: omitted vectors have distance at least 3, and the ball radius in these units is $2/\ell<2$. Strict rational enclosures using the bounds on $\pi$ below exclude equality, so a wrong count persists on an open neighborhood. A witness is found for each of the $2(2^3+2^7)=272$ patterns (counted with the designated origin). No entropy comparison of infeasible candidates is needed. This is an exhaustive restricted search, not a discretization of all quantizers.

In fact, in $n\ge2$ no admissible output set can be contained in a translate of **any** lattice $K$ containing the period lattice $L$. Reduction of uniform input modulo $K$ is again uniform (partition an $L$-cell into $[K:L]$ translated $K$-cells, or change representatives to such a cell). But a lattice sum of unit ball indicators is not constant a.e.: on the unit sphere about zero choose a point not on any other translated sphere boundary. Only finitely many centers within distance two matter there; each nonzero center's boundary cuts the sphere in a hyperplane section of surface measure zero. Near the chosen point all the other indicators are constant by local finiteness, while the central one changes across the sphere. A common output offset just translates the reduced law. In particular a finite output pattern with all residue differences rational in period coordinates cannot work (clear the finitely many denominators).

**Round 2 counterexample search.** We next tested the smallest support size outside the one-residue obstruction: two outputs modulo a period, at $m=1$. In square and cubic period coordinates normalized to side one, enumerate patterns $\{0,d\}$, $d_i=\sqrt{p_i}/s_i$, with $(p_i)=(2,3)$ or $(2,3,5)$ and independently $s_i\in\{2,3,4\}$. A common translation is immaterial. These are irrational patterns, not cases of the commensurate-grid exclusion. We allow all measurable choices of cells, not just polyhedral partitions. None of the 36 candidates works.

Here is the exact test from the error law. Let $g(y)$ count integer translates of the radius $V^{-1/n}$ ball at $y$ on the unit torus. With scaled coordinates its volume is one, so $g$ is the projected uniform-error density; input density on the torus is one. If the error residue belongs to a small box $A+jd$, the input residue belongs to $(A+jd)\cup(A+(j+1)d)$. For $N$ consecutive indices on the orbit, boxes of sufficiently small equal size are disjoint since the first coordinate of $d$ is irrational. Thus the sum of strict interior coverage counts at those $N$ points cannot exceed $N+1$: each strict containment persists throughout a sufficiently small box, whereas all the inputs together have measure at most $(N+1)|A|$. This is a capacity constraint, not a test of empirical uniformity.

For each candidate `check.py` finds a violating segment among indices $0,\ldots,95$ starting on the eighth-period grid. With $D=10^6$ it rounds $Dd_i$ down by integer square root and division. At index $j$, reduce the rounded position modulo $D$; the true position has a lift within $j$ units coordinatewise. Count each corner of $[0,D]^n$ whose squared distance upper bound $b=\sum_i(|x_i-\mathrm{corner}_i|+j)^2$ satisfies $b^n V_{\rm hi}^2<D^{2n}$ (using the volume upper bounds from the $\pi$ enclosure below). These are distinct translates in the lift; undercounting is harmless. Accumulate count minus one, restarting at zero when negative; exceeding one certifies the violation. This is an exhaustive search **within the stated family**, not an exclusion of arbitrary irrational offsets.

**Exclusion for arbitrary two-output offsets.** In fact in dimensions two and three, at *any* covolume, the positive-mass residues cannot even be contained in a finite arithmetic progression $q_0+j d\pmod L$, $|j|\le J$. This removes all grid and direction restrictions from the two-output search. Here is a Fourier argument, distinct from the commensurability test.

For uniform input $X$ on a period parallelepiped and any nonzero dual vector $v\in G^{-T}\mathbb Z^n$, $\mathbb E e^{2\pi i v\cdot X}=0$ by integrating in the basis coordinates. Write $F_n(t)$ for the characteristic function of one coordinate of a uniform unit-ball point, at angular frequency $t$. By rotation invariance and by subtracting the mean-zero character with constant offset $q_0$,
\[
 |F_n(2\pi\|v\|)|\le \mathbb E|e^{-2\pi i v\cdot(Q(X)-q_0)}-1|\le 2\pi J\,\mathrm{dist}(v\cdot d,\mathbb Z).
\]
We can find dual vectors with $t=2\pi\|v\|\to\infty$ along which both $t^{(n+1)/2}F_n(t)$ and $(2t)^{(n+1)/2}F_n(2t)$ tend to zero. Indeed for each integer $N\ge1$ place the $(N+1)^n$ phases $(G^{-T}b)\cdot d\bmod1$, $b\in\{0,\ldots,N\}^n$, on a circle of length one. Some two have gap at most $(N+1)^{-n}$ (possibly zero). Subtract the vectors: $v\ne0$, $\|v\|\le N\sum_i\|G^{-T}e_i\|$, and the phase distance for $jv$ is at most $j/(N+1)^n$ for $j=1,2$. If these $v$ are unbounded, pass to a diverging subsequence and use $(n+1)/2<n$. Otherwise by discreteness a fixed nonzero vector repeats for unbounded $N$, has integer phase, and its positive multiples give the required sequence.

In space, slicing the ball gives $F_3(t)=(3/4)\int_{-1}^1(1-y^2)e^{ity}dy=3(\sin t-t\cos t)/t^3$ by integration by parts. Thus $\cos t$ and $\cos(2t)$ would both tend to zero, contrary to the double-angle formula.

For the disk we supply the needed oscillation calculation. The slice function $g(y)=2\sqrt{1-y^2}$ on $[-1,1]$ and zero elsewhere has Fourier integral $\pi F_2(t)$. Put $K(s)=\sqrt{s}e^{-s}$ for $s>0$, zero otherwise. Subtract from $g(y)$ the function $2\sqrt2[K(1-y)+K(1+y)]$, and call the remainder $b(y)$. It has a continuous first derivative and $\int_{\mathbb R}|b''|<\infty$: at either endpoint the only nonsmooth part is $2\sqrt2\sqrt{s}(\sqrt{1-s/2}-e^{-s})$ on the inner side, with $s$ the distance from that endpoint. The parenthesis is $s$ times a smooth function near zero (integrate its derivative), so the first derivative extends by zero there and the second is integrable like $s^{-1/2}$. The tails decay exponentially times powers. Integration by parts twice on the three intervals bounds the remainder integral in absolute value by $t^{-2}\int |b''|$.

For $I(t)=\int_0^\infty K(s)e^{its}ds$, differentiating and integrating by parts gives $I'(t)=3i I(t)/(2(1-it))$. Hence $I(t)=I(0)(1+t^2)^{-3/4}\exp((3i/2)\arctan t)$, as verified by differentiation and the initial value; $I(0)>0$. The integral from the two endpoint models together is $4\sqrt2\,\mathrm{Re}(e^{-it}I(t))$. It follows that $t^{3/2}\pi F_2(t)-4\sqrt2 I(0)\cos(t-3\pi/4)\to0$. A subsequential limit of $t\bmod 2\pi$ would therefore have to equal $\pi/4\bmod\pi$, and its double would also have to equal $\pi/4\bmod\pi$. This is impossible. This excludes progressions but not arbitrary finite residue sets of higher additive rank.

**Matching bound.** Suppose $|S|=V$ and $S\subset RB$ for $R>0$. Put $p=|B\setminus S|/V$ and $D=(1+R)^n$. For $0<p\le1$ there exists a shift-periodic $Q$ with uniform error on $B$ and
\[
 \bar H(Q)\le -\log V+p\log\!\left(\frac{e^3(D+p)}{p^2}\right). \tag{1}
\]
For $p=0$ one can achieve $-\log V$.

To prove this, start with output zero on $S\cap B$. The remaining input and error sets $S\setminus B$ and $B\setminus S$ have the same volume $r_0=pV$. If this is zero, set the output zero everywhere on $S$ and extend by equivariance, proving the separate case. Otherwise set $M=DV$, $C=M/r_0$ and prescribe residual volumes $r_k=M/(C+k)$ after $k$ matches. Suppose the current input and error remainders $U,W$ each have volume $r=r_{k-1}$. By Fubini the integral over $z$ of $|U\cap(W+z)|$ is $r^2$. Its support up to the boundary lies in $(R+1)B$, of volume $M$. Thus some translate has overlap at least $r^2/M$, strictly greater than the required match
\[
 r_{k-1}-r_k=\frac{r^2}{M+r}.
\]
Select a measurable subset $E_k$ of that overlap of precisely the required volume: cutting by $x_1\le t$ gives a continuous volume function from zero to the full volume since hyperplanes are null. Assign output $z_k=z$ there and delete $E_k$ from $U$ and $E_k-z_k$ from $W$. This proves the induction. The advantage of prescribing the match size is that the *entire distribution* of the match index is now explicit.

Because $r_k\downarrow0$, the unmatched sets are null. Give residual inputs output zero and extend the resulting map from $S$ by the shift rule. The countably many measurable pieces give a measurable quantizer and bounded error (at most $\max(1,R)$ even on the exceptional set). Subtracting the output translates the input pieces onto disjoint error pieces exhausting $B$ up to a null set. This proves the exact uniform law at a uniform input on $S$, and hence on any basic cell by periodicity. For entropy, map a uniform $X$ on $S$ to the representative in $T$; its output is $Q(X)$ reduced modulo $L$ to $S$. This output is a deterministic function of the piece index on $S$. Its entropy is thus at most the index entropy, even if outputs on different pieces are congruent.

The index is zero with probability $1-p$ and otherwise has conditional law
\[
 q_k=\frac{r_{k-1}-r_k}{r_0}=\frac{C}{(C+k-1)(C+k)},\qquad k\ge1.
\]
To bound its entropy, take an auxiliary uniform $U_0$ on $(0,1)$ and let $Y=C(U_0^{-1}-1)$. Then $K=1+\lfloor Y\rfloor$ has law $q$ since $\Pr(Y\ge t)=C/(C+t)$ for $t\ge0$. Using $K-1\le Y$, $K\le Y+1$, and $1+(Y+1)/C\le(1+Y/C)(1+1/C)$ gives
\[
 H(q)=\mathbb E[-\log q_K]\le \log C+2\mathbb E\log(1+Y/C)+\log(1+1/C)=\log(C+1)+2\log e.
\]
Here $\int_0^1-\ln u\,du=1$. The binary entropy obeys $H_b(p)\le p\log(e/p)$ by $-(1-p)\ln(1-p)\le p$ (integrate $1/(1-t)$ up to $p$; at $p=1$ use continuity). The index entropy is $H_b(p)+pH(q)$, so substituting $C=D/p$ and subtracting $\log V$ proves (1).

## Two basic cells and their cap losses

Use the nearest-origin Voronoi cell in each lattice, with ties resolved by lexicographic order of the nearest lattice points (translation invariant). It is a basic cell: every point has finitely many nearest candidates and is assigned to exactly one. Ties lie in countably many bisector planes of volume zero.

* **Plane.** Take basis $(2a,0),(a,\sqrt3a)$ with $a^2=\pi/(2\sqrt3)$, so the determinant is $V=\pi$. The squared lengths divided by $4a^2$ are $i^2+ij+j^2$ for integer $i,j$. The six solutions of value one are $(\pm1,0),(0,\pm1),\pm(1,-1)$ (completing the square bounds both coordinates by one); all other nonzero lengths are at least $2\sqrt2a$. The six bisectors cut out the regular hexagon of apothem $a$ and circumradius $R=2a/\sqrt3$. No other bisector cuts it since $R<\sqrt2a$. Thus the disk outside the cell is contained, up to ties, in six circular caps at height coordinate $x\ge a$. Since $0<a<1$, each cap has area $\int_a^1 2\sqrt{1-x^2}\,dx\le (4\sqrt2/3)(1-a)^{3/2}$. Hence
\[
 p\le 8\sqrt2(1-a)^{3/2}/\pi.
\]
* **Space.** Take $L=\beta\{v\in\mathbb Z^3:\sum v_i\text{ even}\}$ with $\beta^3=2\pi/3$. This FCC lattice has covolume $2\beta^3=V=4\pi/3$ by index two. Its twelve shortest directions are the signed permutations of $(1,1,0)$ before scaling: squared norms in the integer lattice of even sum are even, and the next possible positive value after two is at least four. The twelve half-spaces are $|x_i|+|x_j|\le\beta$ for each distinct pair (all sign choices). They bound a region inside $RB$ for $R=\beta$: if $t=\max_i |x_i|\le\beta/2$, the squared norm is at most $3\beta^2/4$; otherwise $\beta/2<t\le\beta$ and it is at most $t^2+2(\beta-t)^2\le\beta^2$ by convexity and the two endpoint values. All other bisectors therefore impose no further cut. Each face plane is at distance $a=\beta/\sqrt2$ from the origin. The unit ball outside is contained up to ties in twelve caps, each of volume $\int_a^1\pi(1-x^2)\,dx=\pi(1-a)^2(2+a)/3$ since $0<a<1$. Thus
\[
 p\le3(1-a)^2(2+a).
\]
No disjoint-cap assumption is needed in either estimate.

## Fixed covolume: the sharp largest-atom problem

Let $L$ have covolume $V$, and let $P$ be its closed origin Voronoi polytope (ignore null boundaries). Among **all** ball-error quantizers with this period, the maximum possible mass of a single output under Definition 7 is
\[
                 M(L)=|P\cap B|/V. \tag{2}
\]
Indeed each $Q^{-1}(q)-q$ lies a.e. in $B$ and projects injectively modulo $L$: two different points differing by a period cannot have the same output. Its volume is at most the volume of the projection of $B$ onto $P$, namely $|P\cap B|$ since reduction to the origin Voronoi cell can only decrease norm. Conversely the matching construction above keeps the entire intersection at output zero. Taking $S$ to be the tie-broken $P$ containing zero, this full zero cell lies in $T$, with probability at least the right side of (2); the upper bound proves equality.

**Planar extremizer.** For every planar $L$ of covolume $\pi$, $M(L)\le M(L_{\rm hex})$, strictly unless $L$ is hexagonal. Here the scale is fixed as in Example 15. The key is an area inequality, proved next so as not to assume any polygon optimization theorem.

The origin Voronoi polygon is bounded (the distance to the nearest lattice point is bounded by the diameter of a basis parallelogram); only finitely many bisectors matter on that bounded region. For an edge supported by the bisector of $0,v$, reflection through $v/2$ exchanges these two sites and preserves the lattice, hence preserves the entire edge and places $v/2$ in its relative interior. No third site ties there, since a different bisector cannot coincide with that line or cut the relative interior. In particular $v$ is not in $2L$. For another edge vector $w\equiv v\pmod{2L}$, $w\ne\pm v$, the lattice site $(v-w)/2$ is neither 0 nor $v$, so its distance $|w|/2$ to $v/2$ must exceed $|v|/2$. Interchanging $v,w$ is contradictory. There are only three nonzero classes modulo $2L$; thus there are at most six edges. Joining the center to every midpoint and vertex gives at most twelve right triangles, with center angles $0<\theta<\pi/2$ summing to $2\pi$.

For one such triangle of face distance $h$, its squared radial reach at angle $u$ from the perpendicular is $h^2\sec^2 u$, $0\le u\le\theta$. Fix $0<\lambda<1$ and put $u_0=\arctan(\lambda\tan\theta)$. Then twice the area in the disk minus $\lambda$ times twice the triangle area is at most
\[
\int_0^{u_0}h^2\sec^2u\,du+(\theta-u_0)-\lambda h^2\tan\theta
=\theta-\arctan(\lambda\tan\theta)=:f(\theta).
\]
This just bounds $\min(1,h^2\sec^2u)$ by the second argument before $u_0$ and by one after. Equality for a positive angle requires and suffices that $h=\cos u_0$. The derivative of the subtracted arctangent is $\lambda/(\cos^2\theta+\lambda^2\sin^2\theta)$, strictly increasing on $[0,\pi/2)$, so $f$ is strictly concave. Pad the angle list with zeros ($f(0)=0$); Jensen's inequality gives a sum at most $12 f(\pi/6)$, with equality only when all angles equal $\pi/6$.

For the equal-area regular hexagon take $\lambda=\tan(\arccos a)/\tan(\pi/6)$, where $a$ is its apothem above. This lies strictly between zero and one because $\cos(\pi/6)<a<1$. Every triangle now realizes equality in both steps. The subtracted area term is the same for all the polygons, proving (2) is maximized by this hexagon. In equality all triangles have the same angle and $h=a$, so the polygon is regular. Two consecutive edge vectors then have length $2a$ and angle $\pi/3$; they generate a sublattice of determinant $2\sqrt3 a^2=\pi$, thus the entire lattice. This proves uniqueness up to isometry for this objective.

As a consequence **every** planar quantizer at this covolume has $\bar H>-1.43$ bits. Indeed put $p_0=1-M(L_{\rm hex})$. Its six disk caps have disjoint interiors: the disk outside a given face subtends half-angle $\arccos a<\pi/6$ about the face normal. Thus $p_0=(6/\pi)\int_a^1 2\sqrt{1-x^2}\,dx$. The earlier upper estimate gives $p_0<.0376$; the lower estimate $p_0\ge(8/\pi)\sqrt{1+a}(1-a)^{3/2}>.0369$ follows by bounding $1+x$ below by $1+a$. If the actual largest mass $b$ exceeds $1/2$, grouping all other outputs gives entropy at least $H_b(1-b)\ge H_b(p_0)$ by (2) and monotonicity on $[0,1/2]$. Otherwise the entropy is at least one by bounding every $-\log p_i$ below by one. Subtract $\log\pi$ and use the certificate below. This lower bound is for $m=1$, **not** a replacement for Theorem 14 over unrestricted periods.

## All planar covolumes: how much mass can $k$ outputs carry?

Write $w_i=|Q^{-1}(q_i)|/V$ for representatives of the output residues of positive volume. Then $0<w_i\le1$, $\sum_i w_i=m$, and the probability of output $i$ on the preimage cell is $w_i/m$. In either dimension our entropy objective, above the trivial lower bound and converted to nats, is
\[
 C=(\bar H(Q)+\log V)\ln2=\frac1m\sum_i -w_i\ln w_i. \tag{4}
\]
For any $k$ selected residues, all their cells, including period copies, lie a.e. in the union of balls about the selected sites. Their total mass $P_k$ is therefore at most the fraction of space covered by this periodic union. Indeed the fraction is its volume in one period divided by $mV$; the cell fraction can be computed on the preimage period instead, by invariance under a change of representatives.

In the plane, for every such selection, $0<\lambda<1$ and $k\ge1$, we claim
\[
 P_k\ \le\ \lambda+\frac{k}{m}z,\qquad z=1-\frac6\pi\arctan(\lambda/\sqrt3). \tag{5}
\]
The same right side bounds the entire covered fraction. Use the Voronoi polygons of the $k$ sites per period (not those of the period lattice). Each is a bounded convex polygon containing its site in its interior: the sites are locally finite and uniformly separated, and the covering radius is finite already for the translates of one site. Only finitely many neighbor bisectors can then matter. Summing over the $k$ polygons, their areas sum to $m\pi$; the covered area per period is the sum of their intersections with their *own* unit disks, by the nearest-site rule.

Let $s$ be the total side count of those polygons, counting all incidences before period identification. There is a face-to-face tessellation: in the relative interior of a Voronoi edge just two sites tie (the bisectors for two different neighbors cannot coincide), and at a vertex at least three cells meet. More explicitly, an additional tie cannot occur just at an interior point of an edge: a different bisector line there would cut off part of that edge. The sum of polygon angles is $(s-2k)\pi$, also $2\pi v$ where $v$ counts vertices modulo the period, with all incident angles included in the sum. Since $s\ge3v$, we get $s\le6k$.

Unlike in a lattice Voronoi cell, the perpendicular foot from the site to the edge line need **not** be on the edge. To handle this, consider the full triangle over an edge at distance $h>0$, subtending angle $2\theta\in(0,\pi)$ at the site. From the edge normal its angular interval $J$ lies in $(-\pi/2,\pi/2)$. The squared radial reach is $h^2\sec^2 u$. Write $r(x)$ for the increasing rearrangement of $|u|$ on $J$, parameterized by length $0<x<2\theta$ (so integrals of functions of $|u|$ are the corresponding integrals of functions of $r(x)$). If $0\in J$ and the nearer endpoint is at absolute distance $b$, then $r(x)=x/2$ up to $2b$ and $r(x)=x-b$ afterwards. If $0\notin J$, $r(x)=b+x$ with $b$ the smaller absolute endpoint. These formulas follow by intersecting $J$ with $[-r,r]$. In each case $r(x)\ge x/2$ and $r'\ge1/2$ away from breakpoints. Thus $\sec^2 r(x)/\sec^2(x/2)$ is nondecreasing, by differentiating its log. The lowest $l$ units of angular length carry at most the fraction $\tan(l/2)/\tan\theta$ of the full integral of $\sec^2 r$: the weighted mean of that nondecreasing ratio on $[0,l]$ is at most its full mean, with weights $\sec^2(x/2)$.

Take $l=2\arctan(\lambda\tan\theta)$. On these lowest angles bound the disk-truncated squared reach by the full squared reach; on the rest bound it by one. Twice the covered triangle area minus $\lambda$ times twice its area is at most $2\theta-l=2 f(\theta)$, for the strictly concave $f$ above. Summing, padding the $s$ half-angles $\theta$ with zeros to length $6k$, and using $\sum\theta=k\pi$, bounds the total by $12k f(\pi/6)$. Division by $2m\pi$ proves (5).

**Sharp partial sums for $k\le m$.** Use a triangular site lattice of area $m\pi/k$ per site and an index-$k$ sublattice as period (multiply one basis vector by $k$). Its regular hexagonal cells have apothem $h=a\sqrt{m/k}\ge a$. If $h\ge1$ the covered fraction is $k/m$, the trivial sum bound. Otherwise $\cos(\pi/6)<h<1$ and setting $\lambda=\tan(\arccos h)/\tan(\pi/6)$ makes every triangle an equality case: the angular interval is symmetric and the switch between the two reach bounds is exactly at radius one. Hence this array attains the coverage upper bound against *all* arrangements of $k$ periodic sites at this covolume.

It remains to attain coverage by actual quantization cells. In fact this last step works for **any** prescribed $k\le m$ distinct residues, any period of volume $mV$, in any dimension. Start on a basic cell made of the $k$ tie-broken site Voronoi regions at period representatives (bounded by periodicity and forming one period by translation-invariant tie breaking). On the covered part output the nearest site. Site $i$ supplies one copy of $E_i=B\cap P_i$, with $P_i$ its region recentered at zero. The desired error measure times the period volume consists of $m$ copies of $B$. Since $k\le m$, the remaining target list consists of the $k$ sets $B\setminus E_i$ and $m-k$ copies of $B$; the sum of their volumes is exactly the unmatched input volume. Cut the unused input into blocks of these respective volumes by coordinate cuts. Match each positive-volume block to its target by the translation induction of (1), using $r_0$ equal to the block volume and $M$ the volume of any ball bounding the difference set. The argument there gives disjoint matches up to null sets, countably many bounded translations and finite conditional index entropy. Give null remainders output zero, then extend by the period rule. The error has the required constant density, the selected residues carry at least the covered fraction, and their own union bound forbids them from carrying more. For the planar triangular array the geometric converse forbids even the best $k$ residues of any competing quantizer from carrying more. This proves the claimed sharp top-$k$ result (zero probabilities may be appended to a finite list). For $k>m$, (5) still holds but this construction no longer guarantees attainment.

**Shannon converse.** For $0<z<1$ select precisely the $w_i>z$; there are finitely many. By (5) with $\lambda=\sqrt3\tan((1-z)\pi/6)$,
\[
 \frac1m\sum_i(w_i-z)_+\le\lambda.
\]
This includes the empty selection. For $0<w\le1$ one has $-w\ln w=\int_0^1[\min(w,z)-wz]\,dz/z$ by splitting the integral at $w$. The integrands are nonnegative, so summing and changing variable $x=1-z$ gives
\[
 C\ \ge\ \int_0^1\frac{x-\sqrt3\tan(\pi x/6)}{1-x}\,dx . \tag{6}
\]
This uses *all* thresholds, rather than bounding Shannon entropy by just the largest atom.

Here is an algebraic lower bound on (6). Put $t=\pi/6$, $A=\sqrt3\,t$, $D=\sqrt3\,t^3/3$. On $(0,t]$, $\tan u/u$ increases by convexity. Since $\tan u-u=\int_0^u\tan^2 v\,dv$, substitution $v=uy$ shows $(\tan u-u)/u^3$ increases too. Therefore $(\tan^2 u-u^2)/u^4$, the product of this last ratio and $(\tan u+u)/u$, is increasing. Integrate $\tan^2 v-v^2$ from zero to $u$ and substitute $v=uy$ again: $(\tan u-u-u^3/3)/u^5$ is increasing. As $\sqrt3\tan t=1$, we obtain $\sqrt3\tan(tx)\le A x+D x^3+(1-A-D)x^5$ for $0\le x\le1$. In (6) this gives
\[
 C\ge(1-A)\,(1/2+1/3)+(1-A-D)\,(1/4+1/5), \tag{7}
\]
by integrating $(x-x^3)/(1-x)$ and $(x^3-x^5)/(1-x)$. The rational checks below give $\bar H(Q)>-1.533$.

## All spatial covolumes: a sphere cannot follow finitely many nearby faces

We give a different converse in dimension three. Large cells force separation, as in the paper, but we charge **both** the volume missing from and the volume outside a ball in their Voronoi tessellation. No sphere packing density theorem is required.

Select residues with $w_i\ge c=227/250$ and all their period copies. Write $k$ for their count per period, $x=k/m$, $W=\sum_{\rm selected} w_i/m$, and $a_0=1-c$. From (4), $C\ge c(x-W)+a_0(1-W)$: for selected cells use $-w\ln w\ge c(1-w)$, and for the rest $-\ln w\ge1-c$. In particular $C\ge a_0(1-x)$. If $k=0$ this already gives $C\ge a_0$.

Otherwise the selected sites have pair distances at least $2d$, $d=5/8$. For two unit balls at separation $2h\le2$, their overlap fraction is $2(1-h)^2(2+h)/4$, by the two-cap integral in the FCC calculation. Overlap cannot exceed the sum of the two missing fractions $2(1-c)$ since the two actual input cells are disjoint a.e. The cap fraction at $d$ exceeds $1-c$, and decreases on $[0,1]$, proving separation (also for copies of the same residue).

Use the Voronoi polyhedra of just these sites. They are bounded by periodicity, as in the planar case. Let $U$ be the union-of-balls fraction, so $W\le U$. The total normalized volume of the parts of the balls missing from their corresponding polyhedra is $x-U$; that of the parts of the polyhedra outside their own balls is $1-U$. This uses the nearest-site rule and sums volumes over one period. Consequently
\[
 C\ge c(x-U)+a_0(1-U). \tag{8}
\]

Around any selected site at the origin, put $R=28/27$. At most 47 neighbors have center distance $\le2R$. Indeed their lengths $s,t$ are in $[2d,2R]$ and the cosine of the angle between them is at most $(s^2+t^2-4d^2)/(2st)$ by separation. For fixed $t$, this expression, of the form $A s+B/s$ with $A>0,B\ge0$, has its maximum at an endpoint, and likewise for $t$. The corner bounds are $1/2, R/(2d),1-d^2/(2R^2)$, all at most $5/6$. The directions therefore have disjoint open spherical caps of angular radius $\tfrac12\arccos(5/6)$; each occupies $(1-\sqrt{11/12})/2$ of the unit sphere, more than $1/48$. Here the dot product of a uniform direction with a fixed unit vector is uniform on $[-1,1]$, by the spherical area element $\sin\theta\,d\theta\,d\phi$. This proves the count.

For a uniform direction let $r$ be the radial reach of the site polyhedron. If $1-u/9\le r\le1+u$, $0<u\le1/27$, the ray meets a face plane at distance $h\le1+u\le R$ from the origin, so its neighbor is among those just counted. Its direction cosine with the face normal belongs to $[h/(1+u),\min(1,h/(1-u/9))]$. This interval has length at most $(1+1/9)u/(1+u)$: the length increases up to $h=1-u/9$ and decreases afterwards. Dividing by two for spherical probability and taking the union bound yields
\[
 \Pr\{1-u/9\le r\le1+u\}\le 47(1+1/9)u/2\le27u. \tag{9}
\]
Thus even when the polyhedra differ from site to site, few directions can have boundary radius very close to one.

Per site, the contribution to the right side of (8), in ball-volume units before division by $m$, is the spherical average of $c(1-r^3)_+ +a_0(r^3-1)_+$. This follows by radial integration ($\int_0^r 3s^2ds=r^3$). For each direction bound this quantity below by
\[
 3a_0\int_0^{1/27}\mathbf1\{r<1-u/9\ \text{or}\ r>1+u\}\,du.
\]
In fact on the inner side integrate the derivative $3(c/9)(1-u/9)^2$ of $c[1-(1-u/9)^3]$ as long as $r<1-u/9$; it is at least $3a_0$. On the outer side the corresponding derivative of $a_0[(1+u)^3-1]$ is at least $3a_0$ as well. By (9) the mean is at least $3a_0\int_0^{1/27}(1-27u)du=a_0/18$. Hence $C\ge a_0 x/18$. Together with $C\ge a_0(1-x)$ this implies $C\ge a_0/19$, splitting at $x=18/19$. The conclusion includes $k=0$ and is independent of $m$ or period shape. It yields $\bar H(Q)>-2.060$ below.

## Large covolume: transfer to any prescribed lattice shape

Fix any full-rank matrix $A$, rescaled so $|\det A|=V$, and let $I_A(m)$ be the infimum over ball-error quantizers periodic for $m^{1/n}A\mathbb Z^n$ (not necessarily their smallest period). If $I$ is the unrestricted infimum, then
\[
                       \lim_{m\to\infty} I_A(m)=I \qquad(m\text{ positive integral}). \tag{3}
\]
In particular this holds for the two conjectured shapes, but *also for every competing shape*. It does not assert anything about attainment at the example scales. We give the construction because simply clipping a good infinite quantizer at a new period boundary need not preserve its exact error law.

Take any old quantizer of finite normalized entropy $H_0$, period $L_0'$ and preimage basic cell $T_0$ of volume $m_0 V$. Set $s=m^{1/n}$ and use the new basic cell $P_s=A[0,s)^n$. Keep all complete copies $T_0+v\subset P_s$, $v\in L_0'$, with the old map unchanged there. They have disjoint interiors and indeed are disjoint including assigned boundaries. Conditional on any one copy the error is exactly uniform on $B$, and the old output entropy is $H_0+\log(m_0V)$. Let $d$ be the diameter of $A^{-1}T_0$ in the maximum norm. For $s>2d$, every point of $A(d,s-d)^n$ belongs to a kept copy, because the entire copy containing it stays in $P_s$. Thus the unfilled fraction $\rho$ satisfies
\[
                 \rho\le 1-(1-2d/s)^n\le 2nd/s.
\]
There are finitely many kept copies by positive volume. The remainder volume is an integer multiple of $V$, by the multiplicity identity and the choice of $s$. Split it into measurable blocks of volume $V$ by successive coordinate cuts (ignore any null remainder).

Choose $R=\sum_i\|Ae_i\|$ with $e_i$ the coordinate vectors. Each such block lies inside $sRB$. Match the **whole** block to $B$ by the overlap induction used for (1), with initial $r_0=V$, $M=V(1+sR)^n$, no initial zero piece. The induction only used equal volumes and the difference-set support bound, both valid here. Thus the conditional index entropy is at most $J_s=\log(1+(1+sR)^n)+2\log e$. On discarded null inputs use output zero. Extend from $P_s$ by new periods; errors are bounded (also on old copies by the old error bound), range countable, and the conditional uniform laws on all positive-volume blocks give the exact uniform law overall.

For a uniform input on $P_s$, use as index first the kept copy or remainder block, then the old output or match index within it. The new output on the preimage cell is a function of this index after reduction, as in (1). For a component of volume $w$ the first index contributes $-\log(w/|P_s|)$ with weight $w/|P_s|$. After subtracting $\log |P_s|$, each component therefore contributes its conditional entropy minus $\log w$, with that same weight. The resulting upper bound is
\[
                  (1-\rho) H_0+\rho(J_s-\log V).
\]
Its limit is $H_0$, since $\log(1+(1+sR)^n)/s\to0$. Hence $\limsup I_A(m)\le H_0$, while $I_A(m)\ge I$ by inclusion. There exist finite-entropy examples in every dimension by (1) on any bounded equal-volume cell, and $I\ge-\log V$. Taking the infimum over $H_0$ proves (3). In particular the previous strict numerical upper bounds persist for all sufficiently large integer multiplicities with *any* fixed period shape in the corresponding dimension.

## Exact numerical certificates

All terminating decimals below denote rationals. Set $L_0=3.14159$, $U_1=3.14160$, $s=1.73205$, $t=1.73206$. We use $L_0<\pi<U_1$, $s^2<3<t^2$, and $e^3<81/4$. For reproducibility the $\pi$ enclosure follows from $\pi=16\arctan(1/5)-4\arctan(1/239)$ (the tangent double-angle formula gives $\tan(4\arctan(1/5))=120/119$, so subtracting $\arctan(1/239)$ gives tangent one in the first quadrant; $2\arctan(1/5)$ has tangent $5/12<1$). Bound each arctangent by its alternating series through six and seven terms. For $e$, sum $1/j!$ through $j=5$ and bound the remaining tail by $(7/6)/6!$ by a geometric series.

Use the following upper estimates $p_*,D_*$ and lower estimates $V_*$:

| $n$ | lower bound $b$ on $a$ | upper bound on $R$ | $p_*$ | $D_*$ | $V_*$ | target $h$ |
|---|---:|---:|---:|---:|---:|---:|
| 2 | .9523 | 1.10 | .0376 | 4.41 | $L_0$ | 1.05 |
| 3 | .90469 | 1.28 | .0793 | 11.86 | $4L_0/3$ | .85 |

In the plane the rational checks are $b^2<L_0/(2t)$, $U_1/(2s)<1$, $2U_1/(3s)<1.10^2$, and $128(1-b)^3<(L_0p_*)^2$. In space they are $8b^6<(2L_0/3)^2<(2U_1/3)^2<8$, $2U_1/3<1.28^3$, and $3(1-b)^2(2+b)<p_*$ (the cap volume decreases in $a$). These certify the radius and loss estimates; raising one plus the radius bound to power $n$ gives at most $D_*$. 

The last term of (1) increases with $D$, and with $p$ on $(0,1]$ for $D\ge1$: its derivative in $p$, multiplied by $\ln 2$, is $\ln(e^3(D+p)/p^2)+p/(D+p)-2>0$. Thus use $p_*,D_*$ in (1) (also valid as an upper estimate in the zero-loss case). For each row put $A=(81/4)(D_*+p_*)/p_*^2$ and let $m$ be the least common multiple of the reduced denominators of $h,p_*$. The final rational comparisons are
\[
 A^{mp_*}2^{mh}<V_*^m.
\]
Taking logs gives $\bar H(Q)<-h$ as asserted, strictly improving the paper's $-1.01666$ and $-0.77892$ upper bounds respectively.

For the new converse, $4(.9523)^2>3$ and $U_1/(2s)<(.9524)^2$ give $\cos(\pi/6)<a<.9524$. With $z=.0369$ the remaining rational comparisons are
\[
64(1+.9523)(1-.9524)^3>(U_1 z)^2,\qquad U_1^{10000}z^{369}(1-z)^{9631}<2^{14300}.
\]
These give $p_0>z$ and $H_b(z)-\log\pi>-1.43$, respectively.

For the unrestricted converses `check.py` checks $\ln2<l=.6932$ by $\sum_{j=0}^7 l^j/j!>2$. It substitutes $A_*=t U_1/6$ and $D_*=A_*(U_1/6)^2/3$ for $A,D$ in (7), here using $t=1.73206$ from the numerical enclosure. With $C_*$ the resulting lower bound it verifies
\[
 U_1^{100000}<2^{165151},\quad C_*/l-1.65151>-1.533,\qquad
 (4U_1/3)^{50000}<2^{103327},\quad a_0/(19l)-2.06654>-2.060.
\]
It checks the cap, direction-count, shell and derivative inequalities in (8)–(9) by rational operations (in particular $11/12<(1-2/48)^2$). It verifies the incompatible double phases for the two-output obstruction and finds strict capacity witnesses for every candidate in the irrational-pattern search. On six input residues it tests all three-element error subsets of $\{0,\ldots,6\}$, enumerating assignments of two copies per error; for every one- and two-site selection, maximum assignable mass equals the size of its covered union in counting units. This tests the attainment step even with coincident error projections. The continuous geometric and Fourier arguments above, not finite tests, establish universality.

`check.py` also verifies the fixed-scale converse inequalities and the half-grid output-pattern search described above. As independent finite checks, it enumerates bijections from five input residues to the five points of the radius-one integer disk, checking the largest-atom projection formula for the kernels of $x+iy\pmod 5$ ($i=0,\ldots,4$) and $y\pmod 5$. It also checks the complete-copy volume estimate and component entropy accounting for small square periods with translated rectangular old cells. These are tests of the arguments, not reductions of the continuous optimization to finite problems.

For the previous achievability bounds `check.py` performs the series enclosures, squared/cubed estimates, table bounds and final integer-power comparisons above with exact fractions. It also enumerates the shortest-vector cases and tests overlap averaging on all nonempty equal-size subset pairs of a six-point integer interval. These finite tests are sanity checks; the existence and entropy arguments for measurable sets are the proof above.
