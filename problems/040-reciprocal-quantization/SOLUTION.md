Source: arXiv:2507.07923v2, Section 5.2, Open 5.2.14.

# Open 5.2.14 — the reciprocal support

Section 5.2, “Constrained quantization when the constraint is the two sides of an equilateral triangle,” p. 22 of the supplied arXiv:2507.07923v2 (spacing and mathematical typesetting restored):

> **Open 5.2.14.** It is still not known whether the sets $\{Av[n+1,\infty], Av[n-1,n], \frac{1}{n-2}, \cdots, \frac{1}{3}, \frac{1}{2}, 1\}$ give the unconstrained optimal sets of $n$-means for all positive integers $n\ge 2001$. If not, then the least upper bound of $n\in\mathbb N$ for which such sets give the unconstrained optimal sets of $n$-means for the probability measure $\mu$ is not known yet. Consequently, constrained optimal sets of $n$-points for all positive integers $n\ge 2001$ are not known yet.

**Result.** Yes: the displayed set is the unique unconstrained optimum for every $n\ge2001$, and projecting its means onto the nearer triangle sides gives the constrained optima described below.

The measure is called $\mu$, not $P$, in the paper. The range previously claimed for the pair-and-tail pattern in the proof of Theorem 5.2.13 is $6\le n\le2000$, not $1\le n\le2000$ as suggested by `problem.md`. We do not need that theorem. Checking from Open 5.2.14 to the end of `paper.txt`: §6 changes the support to the positive integers and the constraint to a line; §7 describes only moderate $n$ for the reciprocal support. Declarations and references follow, with no appendix or later resolution.

## Reduction to three intervals

Fix $n\ge2001$. The atoms are $x_k=1/k$ with masses $2^{-k}$ for $k=1,2,\ldots$. The unconstrained distortion of a nonempty set of at most $n$ real centers is the sum over atoms of mass times squared distance to the nearest center. A minimizing set is an optimal set of $n$-means. The paper's $[a,b]$ denotes the atoms indexed from $a$ to $b$, inclusive (possibly $b=\infty$); $Av[a,b]$ is their weighted sum divided by their total mass. We scale all costs and masses in the unconstrained proof by $2^n$, so $w_k=2^{n-k}$. This does not change the means or minimizers. Put $d_k=x_k-x_{k+1}=1/(k(k+1))$, strictly decreasing.

For any nonempty block $I$ with mass $W$, let $C(I)$ denote its minimum assigned cost with one center. For bounded data $y_i$ of positive summable weights $w_i$, its mean $m=\sum w_i y_i/W$ is the unique minimizer: the cost at $a$ exceeds the cost at $m$ by $W(a-m)^2$, by expansion. Also
\[
 C(I)=\sum w_i y_i^2-(\sum w_i y_i)^2/W
     =W^{-1}\sum_{i<j\ \in I}w_iw_j(y_i-y_j)^2 . \tag{1}
\]
These identities follow by expanding squares; the same expansions hold for unbounded data of finite second moment by absolute convergence. Restricting a block to fewer atoms cannot increase its minimum cost. For two disjoint blocks of masses $u,v$ and means $p,q$, merging increases minimum cost by $uv(p-q)^2/(u+v)$: minimize $u(p-a)^2+v(q-a)^2$ in $a$.

Assigning to nearest centers in sorted order, with ties to the smaller center, partitions the atoms into at most $n$ nonempty consecutive blocks (the boundaries on the line are midpoints). The distortion is at least the sum of their $C$'s. Conversely, for any proposed block partition, its centroids achieve distortion at most that sum, since one can always use the proposed assignments. Thus it suffices to prove a strict minimum over block partitions, and equality will require each center to be the mean of its block.

Let $A$ be the partition into singletons through $n-2$, the pair $[n-1,n]$, and the tail $[n+1,\infty]$; denote its sum of costs by $T$. By (1) the cost of a pair starting at $k$ is $(w_k/3)d_k^2$. In the tail starting at $s$, the conditional offset $J=k-s$ has law $\Pr(J=j)=2^{-j-1}$ for $j\ge0$. It has finite second moment by geometric decay. With probability $1/2$ it is zero, otherwise it has the law of $1+J$ with a fresh copy of $J$. Thus $EJ=(1+EJ)/2=1$, $EJ^2=(1+2EJ+EJ^2)/2=3$, and its variance is $2$. Since $|x_{s+i}-x_{s+j}|\le d_s|i-j|$, (1) bounds the tail cost by its mass times $2d_s^2$. The mass for $s=n+1$ is one, so
\[
 T\le (2/3)d_{n-1}^2+2d_{n+1}^2 < (8/3)d_{n-1}^2. \tag{2}
\]
Any block containing $k,k+1$ with $k\le n-3$ costs at least $(8/3)d_{n-3}^2>T$ because $w_k\ge8$. Hence any partition costing at most $T$ has singleton blocks through $n-3$, and at most three blocks left, starting at $n-2$.

## Finite certificate for all but one competitor

Restrict those remaining blocks to indices $n+j$ for $-2\le j\le13$, discarding empty intersections. If $i<j$ are in this window, then $x_{n+i}-x_{n+j}\ge (j-i)d_{n+12}$. Therefore (1) bounds the remaining cost below by $d_{n+12}^2$ times the cost of the restricted partition for the **integer data** $j$ with weights $2^{-j}$. The scale comparison uniform in $n$ is
\[
 \frac{d_{n+12}}{d_{n-1}}=\frac{n-1}{n+12}\frac{n}{n+13}\ \ge\ R:=\frac{2000\cdot2001}{2013\cdot2014},
\]
since both factors are one minus $13$ divided by an increasing positive denominator.

Write a restricted partition as the tuple of last offsets before cuts. Omit the tuples $(-2,0)$ and $(-1,1)$. The following table gives the minimum integer-data cost $M$ in each remaining class. In each row $M(2000\cdot2001)^2>(8/3)(2013\cdot2014)^2$ by cross multiplication.

|Number of cuts|Minimizing tuple|$M$|
|---:|---|---:|
|0|$()$|$4286447617/268431360$|
|1|$(-1)$|$356270081/67104768$|
|2|$(-1,2)$|$483656725/176074752$|

Here are full finite arithmetic details in pseudocode to reproduce the table (all divisions exact rational). The sentinel $-3$ lies just before the first offset, and $13$ is the last offset, not a cut.

```
for a = -2,...,13:
    S = H = K = 0
    for b = a,...,13:
        S += 2^(-b); H += b*2^(-b); K += b^2*2^(-b)
        c[a,b] = K - H^2/S
for r = 0,1,2:
    take the minimum of the following values:
        for each increasing r-tuple t drawn from -2,...,12:
            skip t if t = (-2,0) or (-1,1)
            form the list (-3, entries of t, 13)
            value = sum of c[u+1,v] over consecutive list entries u,v
```

The formula for `c` is (1); choosing the cut positions lists every consecutive partition into at most three nonempty blocks. The table and (2) exclude every row's partitions because their cost is at least $M R^2 d_{n-1}^2>T$. Both omitted tuples already use three blocks, so there can be no further cuts beyond the window. The first tuple gives $A$. The other gives partition $B$ with two pairs $[n-2,n-1]$, $[n,n+1]$ and the tail $[n+2,\infty]$ after the forced singletons.

## The strict comparison

Relative to $A$, the change in pair contributions for $B$ is
\[
 (4/3)d_{n-2}^2-(2/3)d_{n-1}^2+(1/3)d_n^2 > d_{n+1}^2.
\]
Indeed the first two terms together are at least $(2/3)d_{n-2}^2$, and both $d_{n-2}$ and $d_n$ exceed $d_{n+1}$. The saving on the tail is precisely the merge cost of $\{n+1\}$ and $[n+2,\infty]$ (here the singleton is specified by index). Each has mass $1/2$. The difference of their means is positive and at most $d_{n+1}E(1+J)=2d_{n+1}$ by summing the decreasing gaps to each atom of the latter block. Thus the saving is at most $(1/4)(2d_{n+1})^2=d_{n+1}^2$. Partition $B$ strictly loses. This comparison uses the strict decrease, not merely an approximation by equally spaced atoms.

It follows that every set has scaled distortion at least $T$, and the centroids of $A$ attain it. Every attaining set must induce $A$, which uses all $n$ centers, and (1) forces exactly its centroids. There is no finite upper endpoint for optimality of this form.

## Constrained sets in the question

Identify the atom $x$ with $(x,0)$ and use squared Euclidean distance, now with the original masses. The constraint is the union of $BC$ and $AC$ in the triangle with $A=(0,0), B=(1,0), C=(1/2,\sqrt3/2)$ (vertex labels in this paragraph). Parametrize the two supporting lines, respectively, by
\[
 U_1(t)=((3+t)/4,\sqrt3(1-t)/4),\qquad U_2(t)=(t/4,\sqrt3 t/4).
\]
Every allowed point has such a representation, possibly with $t$ outside $[0,1]$. Squaring the coordinate differences gives its distance squared from $(x,0)$ as $(x-t)^2/4$ plus $3(1-x)^2/4$ on $BC$, or plus $3x^2/4$ on $AC$. Consequently any constrained set costs at least the expectation of $b(x)=(3/4)\min(x^2,(1-x)^2)$ plus one quarter the unconstrained minimum: take any one representation per center and bound the pointwise cost below by $b(x)+\min_t(x-t)^2/4$ over those parameters.

For the centroids $t$ just proved optimal, use $U_1(1)$, either $U_1(1/2)$ or $U_2(1/2)$, and $U_2(t)$ for all other means. These points lie on the segments since $0\le t\le1$. Assigning by the optimal blocks gives equality in the bound: $1$ and $1/2$ are singleton blocks and all other atoms are below $1/2$. These are also the only possibilities. Equality requires the scalar parameters to form the unique $n$-mean optimum and requires each assigned atom to use both a nearest scalar parameter and a side realizing $b(x)$ (every mass is positive). No parameter can go unused, since fewer than $n$ cannot attain the scalar minimum. At $1$ and $1/2$ the unique nearest scalar parameters are themselves; $1$ requires $BC$. Every parameter other than these two must therefore serve an atom below $1/2$, requiring $AC$. This gives the stated choices without assuming a general constrained-to-unconstrained correspondence.

## Exact checks

`check.py` checks the moment and merge coefficients, exhausts the cut tuples in the table using (1), verifies all three minima and the strict rational scale comparisons. As independent small residual tests at $n=2001,2002$ it also enumerates cuts on actual reciprocal data through offset $48$: the cost of the proposed truncated partition plus $2^{-48}/(n-2)^2$ is below every other restricted cost. This allowance is valid since the omitted scaled mass is $2^{-48}$ and the omitted atoms and the last truncated centroid all lie in $[0,1/(n-2)]$. The finite table, not extrapolation of these two tests, is used in the uniform proof.
