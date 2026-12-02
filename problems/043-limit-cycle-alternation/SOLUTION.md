Source: arXiv:2602.11315v1, Section 5, Structural properties of stable cycles.

# A stable cycle with two consecutive row switches

**Question.** Biggar and Papadimitriou, *Computing stable limit cycles of learning in games*, arXiv:2602.11315v1, §5, “Conclusions and open problems,” bullet “Structural properties of stable cycles” (unnumbered conjecture):

> We conjecture the following: in a two-player game, every stable cycle alternates players. This seems plausible, yet we do not know of the tools to prove it.

The section guesses in `problem.md` are incorrect. To check whether the supplied paper settles this, I checked the statements on BRD in §2 (including the 4-cycle case), the equivalence with RD in §3, the sink-cycle sufficient condition in §4, and the text after the conjecture. None asserts alternation for general stable cycles; §5 ends with another open problem and is followed only by references, with no appendix.

**Result.** The conjecture is false: the rational $4\times3$ game below has a stable simple 7-cycle in which the row player switches $0\to3\to1$ against column 0.

## Definitions and game

A bimatrix game assigns payoffs $A_{ij}$ to row and $B_{ij}$ to column at pure profile $(i,j)$. A strict improvement arc changes just one action and increases the switching player's payoff. This is the direction of a strict BRD switch in Lemmas 2.1 and 2.4 (the prose defining the graph in the preliminaries has the comparison reversed). A cycle here is a cyclic list of distinct profiles joined by such arcs. Alternation means different switching players on each pair of successive arcs, including across the end of the list.

Use payoff space, as in Definitions 1.2–1.4: $w=(r_0,r_1,r_2,r_3,c_0,c_1,c_2)$ gives each action's accumulated score. The maximizers of each player's scores select the played profile. Under best-response dynamics (BRD), while $(i,j)$ is uniquely selected the velocity is the constant vector $u(i,j)=(A_{:j},B_{i:})$ (column of $A$ followed by row of $B$). At ties one allows best-response mixtures; in our construction each tie is a crossing at a single instant. The sequence of play records maximizers on successive positive-length intervals. **Stable** means both persistent (an open set of initial scores follows the repeated sequence) and isolated (all their normalized score trajectories $w(t)/\|w(t)\|_2$ have the same limit set as $t\to\infty$). Merely finding a self-repeating itinerary at one initial score would not suffice. We prove BRD stability directly; the paper's Theorem 3.1 identifies stable periodic walks under BRD with those under the replicator dynamic (where opponents' score vectors are converted into mixed actions by softmax instead of argmax).

Take

$$
 A=\begin{pmatrix}-4&-7&2\\2&-4&-7\\-7&2&-4\\-1&-11/2&-97/64\end{pmatrix},\qquad
 B=\begin{pmatrix}2&-7&-4\\-4&2&-7\\-7&-4&2\\-1&-5/2&-11/2\end{pmatrix}.
$$

Start on the section $H=\{c_0=c_2\}$ at $v=(0,-6,-3,-9/4,-2,-5,-2)$. The table gives the proposed segments in cyclic order, with duration $t$ and *end* score. The last-to-first switch is included.

|played profile $p$|$t$|row scores at end|column scores at end|
|---|---:|---|---|
|$(0,0)$|3/4|$-3,-9/2,-33/4,-3$|$-1/2,-41/4,-5$|
|$(3,0)$|1/2|$-5,-7/2,-47/4,-7/2$|$-1,-23/2,-31/4$|
|$(1,0)$|7/4|$-12,0,-24,-21/4$|$-8,-8,-20$|
|$(1,1)$|4|$-40,-16,-16,-109/4$|$-24,0,-48$|
|$(2,1)$|8|$-96,-48,0,-285/4$|$-80,-32,-32$|
|$(2,2)$|16|$-64,-160,-64,-191/2$|$-192,-96,0$|
|$(0,2)$|32|$0,-384,-192,-144$|$-128,-320,-128$|

Indeed each line adds $t u(p)$ to the preceding score. At the end of each line exactly the current and next profiles maximize, and similarly at entry with the preceding profile. Throughout the open segment every rival has a strictly positive gap below the played action: each gap is affine, nonnegative at both ends and strictly positive at at least one (the preceding and next profiles are distinct). Each switching action thus catches up with strictly greater velocity, so the edge is a strict improvement. At the tie, the other player has a unique action; the switching player's score velocities depend only on that action, so the tie cannot persist and the indicated continuation is forced. The last score is $64v$. By homogeneity this already gives infinitely many laps on one trajectory.

## Linear return and its characteristic polynomial

Here and below a *formal* lap uses the indicated switches whether or not the input has those maximizers. For an edge $p\to q$ let $a,b$ be the old and new score indices (column indices have offset 4). Put $u=u(p)$ and set

$$
 t_p(x)=\frac{x_a-x_b}{u_b-u_a},\qquad L_p x=x+t_p(x)u .
$$

The denominator is positive by the crossings above. This is the solution to the tie equation at the next switch. Compose these seven linear maps in table order (first table row applied first) to obtain $M$. Its image lies in $H$ by the last tie equation, and $Mv=64v$.

For reproducibility the following is a determinant certificate. To form column $j$ of $M$, start with coordinate vector $e_j$ and apply $x\gets x+u(x_a-x_b)/(u_b-u_a)$ for each table row. Using these columns gives:

|$k$|0|1|2|3|4|5|6|7|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|$\det(kI-M)$|0|0|$-7409/16$|$-50325/4$|$-400545/4$|$-459020$|$-24479625/16$|$-16558101/4$|

These eight values agree with $k(k-1)^3(k-64)(k^2-9k/64+1/64)$. Since both polynomials have degree seven, this proves the factorization of the characteristic polynomial. In particular $N=M/64$ fixes $v$ and its eigenvalue 1 is simple. We next show explicitly how this return matrix yields an open set, checking that actual BRD keeps using this branch of the linear map.

## Stability

On $H$ define a finite list of linear forms $g$ by doing one formal lap from $x$. Include every segment duration, evaluated at its formal starting score. Also include, at both endpoints of each segment and for each player, the played action's score minus each rival's score **except** those tied by the prescribed switch there. (Always omit the played action itself.) All evaluations are linear in $x$. At the first entry the prescribed tie is the section equation; at subsequent endpoints the tie is an identity of the corresponding $L_p$. Thus positivity of all the forms suffices for a true lap, by exactly the affine-gap and transverse-crossing arguments used for the table. We have $g(v)>0$ for every form.

For $x\in H$ write $x_n=N^n x$, $d_n=x_{n+1}-x_n$. Take the relatively open set $V\subset H$ given by the following strict inequalities for every form:

$$
 g(x)>g(v)/2,\qquad |g(d_j)|<g(v)/64\quad(0\le j<6).
$$

It contains $v$, since there $d_j=0$. We show these finitely many conditions control *all* laps. By the characteristic polynomial and Cayley–Hamilton, $q(N)(N-I)=0$ for

$$q(z)=z(z-1/64)^3\big(z^2-9z/64^2+1/64^3\big).$$

In particular $d_n$ obeys the monic recurrence of order six given by $q$ (apply $N^n q(N)$ to $(N-I)x$). The sum of absolute values of its nonleading coefficients is at most

$$ (1+1/64)^3(1+9/64^2+1/64^3)-1 < 1/2,$$

by multiplying coefficient absolute sums and removing the monic term. For any linear functional $f$, if $D=\max_{0\le j<6}|f(d_j)|$, then

$$ |f(d_{6b+i})|\le 2^{-b}D\qquad (b\ge0,\ 0\le i<6). $$

Indeed the first block satisfies the bound by definition; in generating the next block each new term is at most half the preceding block bound since all six inputs are from the preceding block or the already bounded part of the new block. This also covers $D=0$. Summing over blocks gives $\sum_{n\ge0}|f(d_n)|\le12D$.

For $f=g$ and $x\in V$, telescoping now gives $g(x_n)>(1/2-12/64)g(v)>g(v)/4$ for every $n$. Hence every $M^n x=64^n x_n$ satisfies the true-lap inequalities. By induction these are the actual successive section returns, with each duration greater than $64^n/4$ times its counterpart in the table. In particular the times do not accumulate in finite time.

For each coordinate functional the same summability argument shows that $x_n$ converges. Its limit is fixed by $N$ by continuity and so is $a v$ for a scalar $a$, since the eigenvalue is simple. Passing any of the positive form bounds to the limit gives $a\ge1/4$. This is convergence in the full seven score coordinates, not just convergence of score differences.

In lap $n$, divide the score path by $64^n$ and parameterize each segment by its fractional elapsed time in $[0,1]$. Its endpoints are the corresponding partial products of the $L_p$ applied to $x_n$. They converge to $a$ times the tabulated endpoints (including entry $v$). Affine interpolation then converges uniformly on each segment, since the error norm is bounded by the larger endpoint error norm. The reference path never hits zero: its first three scores start with sum $-9$ and this sum has derivative $-9$ on every segment. Normalizing therefore gives uniform convergence to the normalized reference segments (normalization is continuous away from zero, and the limiting segments are compact). Every point on them is approached at its fixed segment fraction on successive laps. Conversely every sequence of times tending to infinity has a subsequence on one of the seven segments with convergent segment fraction. Thus the normalized limit set is exactly their union, independent of $x\in V$. Positive rescaling of $V$ preserves both the itinerary and this limit set, by linearity of scores and durations along a lap.

Finally the open set in Definition 1.4 must be open in **all** of payoff space. Start at the midpoint of the first table segment instead of at its entry. From this point the remainder of that lap still ends at $64v\in64V$. Take initial conditions with unique first profile $(0,0)$, positive remaining durations and strict non-tied endpoint gaps for that remainder, and with last endpoint in $64V$. These are open conditions: the same linear formulas compute the endpoints and durations, omitting the initial tie requirement, and the last endpoint map takes values in $H$. The midpoint satisfies them, so the set is nonempty. Every such trajectory completes the first lap by the gap test and then follows the cycle forever with the common normalized limit set just proved. This verifies both parts of stability and the consecutive row switches disprove alternation.

## Exact checks

`py -3.12 check.py` uses integers and rational fractions. It brute-forces the rival catch-up times and maximizing profiles at each switch, checks segment midpoints, payoffs, endpoints, improvement directions, the return factor and the negative score-sum calculation. It forms $M$ on coordinate vectors and computes the eight determinants by rational elimination, comparing to the table and factored polynomial. It verifies the rational recurrence bounds. As a separate finite neighborhood check it enumerates all 64 corners of the section box $\|x-v\|_\infty\le1/4096$, $x\in H$, and checks the defining inequalities of $V$ at each. These inequalities are intersections of strict linear inequalities, so this also certifies inclusion of the entire box. Infinite repetition and isolation follow from the recurrence proof, not from iterating the dynamics for a finite cutoff.
