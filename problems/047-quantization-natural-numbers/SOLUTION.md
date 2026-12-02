# Conjecture 1.5 is true

**Question.** Gomez, Martinez, Roychowdhury, Salazar and Vallez, arXiv:2305.02372v1, Section 1, Conjecture 1.5.

> Conjecture 1.5. Let $P := \sum_{j=1}^{k-1}p_j\delta_j + \sum_{j=k}^{\infty}2^{-j}\delta_j$ be the probability measure as defined by Definition 1.2. Let $\{a_1,a_2,a_3,\cdots,a_n\}$ be an optimal set of $n$-means with $n\ge k+2$ such that $a_1<a_2<\cdots<a_n$. Then, $a_1=1$, $a_2=2$, $\cdots$, $a_{n-3}=n-3$.

Fix integers $k\ge2$ and $n\ge k+2$, and write $w_i=P(\{i\})$ for the weights of Definition 1.2: the first $k-1$ are a permutation of $2^{-1},\ldots,2^{-(k-1)}$, and $w_i=2^{-i}$ for $i\ge k$. Put $q=n-2$ and $D=2^{3-n}/3$. The key point is that **the cost of just two atoms in a broken initial segment already exhausts the entire budget $D$**. The other atoms give strictness.

## Runs and their costs

For any nonempty run $I$ (an interval in the positive integers), write $W,S,T$ for its sums of $w_i,iw_i,i^2w_i$. These are finite, with $W>0$, since all weights are positive and the eventual geometric tail has finite second moment. Completing the square gives
\[
 \sum_{i\in I}w_i(i-a)^2=T-S^2/W+W(a-S/W)^2.
\]
Thus the unique best representative is the centroid $S/W$, and the run cost is $C(I)=T-S^2/W$. For $m\ge k$, the three sums on $[m,\infty)$ are
\[
 2^{1-m},\quad (m+1)2^{1-m},\quad(m^2+2m+3)2^{1-m}.
\]
Indeed, the geometric series $\sum_{r\ge0}x^r=(1-x)^{-1}$ and its first and second derivatives at $x=1/2$ give $\sum 2^{-r}=2$, $\sum r2^{-r}=2$, and $\sum r(r-1)2^{-r}=4$. Substituting $i=m+r$ gives the formulas. The tail centroid is $m+1$ and its cost is $2^{2-m}$.

**Run reduction.** Under the stated hypotheses, $V_n$ is the minimum sum of costs over splits into $n$ nonempty runs, the last infinite. Every optimal codebook consists of the centroids of its successive runs.

To prove this, sort any codebook and assign midpoint ties to the left. Between two successive ordered representatives their midpoint separates the integers nearer the left from those nearer the right (subtract the two squared distances). Intersecting the resulting half-lines gives intervals, so the nonempty cells on the support are successive runs. Computing with their centroids cannot increase error. If there are fewer than $n$ runs one can repeatedly split off the first atom of the infinite run: using the old representative on both pieces has unchanged cost, so recentering cannot increase it. Conversely for any $n$-run split, using its centroids and assigning to nearest points costs at most its run sum. This proves equality of infima.

Here is also a finite reduction proving attainment and justifying the exact computation. Call a split *bad* if some $j\le q-1$ belongs to a nonsingleton run. For a finite run $[s,b]$ let $h=\max(s,q)$. If $b\ge h+4$, its centroid is at most $h+1$: the segment $[h,b]$ has mean at most that of $[h,\infty)$ (all removed points lie to its right), and prepending $[s,h-1]$ if nonempty can only lower the mean. Here $h\ge q\ge k$. The next run begins at $b+1$ and has centroid at most $b+2$, the infinite-tail mean there, and at least $b+1$. Thus $b$ is at distance at least $3$ from its current centroid and at most $2$ from the next. Move $b$ into the next run and recenter. This strictly lowers cost since $w_b>0$, leaves both runs nonempty, and preserves the bad/nonbad classification: the shortened run still contains at least two points and the enlarged one starts beyond $q-1$. Iteration terminates because each move decreases the sum of finite right endpoints by one. Hence for minimization, even separately in each nonempty class, it suffices to consider
\[
 s\le b\le \max(s,q)+3
\]
at each of the first $n-1$ steps. This is a finite branching search of finite depth, so the minimum exists and the centroids of a minimizing split attain $V_n$.

Finally, if an optimal codebook has fewer than $n$ nonempty cells, keep only their representatives (every assigned atom retains its old distance), then add a representative at a support point of positive error, which exists since the codebook is finite. This strictly improves error with at most $n$ points, impossible. Thus all $n$ cells are present. If any representative differs from its run centroid, recentering for those assignments strictly improves by the square identity, and nearest reassignment cannot undo the improvement. This proves the run reduction without assuming in advance that the splits being minimized are Voronoi splits.

## An achievable budget

In both configurations below begin with singleton runs $1,\ldots,q-1$. For two adjacent atoms of weights $u,v$ in left-to-right order the centroid is their left endpoint plus $v/(u+v)$, and their run cost is $uv/(u+v)$ by the square identity. For a geometric pair beginning at $t\ge k$ these give offset $1/3$ and cost $2^{-t}/3$.

* Use $[q,q],[q+1,q+2],[q+3,\infty)$ as the last three runs. Their centroids are $q,q+4/3,q+4$. The cost is $0+2^{-(q+1)}/3+2^{-(q+1)}=(2/3)2^{-q}=D$. The transition from $q-1$ to $q$ has midpoint $q-1/2$; the next two midpoints are $q+2/3$ and $q+8/3$, strictly inside the gaps after $q$ and $q+2$.
* Use $[q,q+1],[q+2,q+3],[q+4,\infty)$. Their centroids are $q+1/3,q+7/3,q+5$. The cost is $2^{-q}/3+2^{-(q+2)}/3+2^{-(q+2)}=(2/3)2^{-q}=D$. The transition from $q-1$ has midpoint $q-1/3$; the next two midpoints are $q+4/3$ and $q+11/3$, in the gaps after $q+1$ and $q+3$.

Inside the initial singletons the midpoints are half-integers between consecutive atoms. Thus in each construction the displayed runs really are the Voronoi runs, and the error is exactly as computed, independent of the conjecture.

## Excluding every broken prefix

Consider any finite codebook with a nonsingleton cell containing some $j\le q-1$. If the run starts at $s$, it contains $s,s+1$ with $1\le s<s+1\le q$. Because $q\ge k$, the weights on $[1,q]$ are precisely the **distinct** numbers $2^{-1},\ldots,2^{-q}$ in some order. Of the weights at $s,s+1$, let $u$ be the smaller and $v$ the larger. Then $u\ge2^{-q}$ and $v\ge2^{1-q}$ (only one weight is below the latter bound). The cost on these two atoms at their common representative is at least
\[
 \frac{uv}{u+v}=\frac1{1/u+1/v}\ \ge\ \frac1{2^q+2^{q-1}}=\frac{2^{1-q}}3=D.
\]
Some atom outside this pair is not a representative, since infinitely many atoms remain and the codebook is finite. Its positive mass and nonzero distance contribute strictly positive additional error. The same argument applies to the assigned centroids of an arbitrary bad split, whether or not its assignments are nearest. In particular a bad split cannot tie the budget.

An optimal codebook costs at most $D$ by the construction, so every $j=1,\ldots,n-3$ occupies its own singleton run. By the run reduction their representatives are $1,\ldots,n-3$, in that order. This proves Conjecture 1.5. Now, and only as a corollary, Theorem 1.3 of Gomez, Martinez, Roychowdhury, Salazar and Vallez applies to these optimal sets and gives the two listed endings and $V_n=D$.

The lower bound $k\ge2$ specifies the nonempty permuted prefix of the family; with $n\ge k+2$ it gives $q\ge k\ge2$, so the geometric computations start in the unpermuted tail and the singleton $q-1$ exists. The permutation hypothesis is used for the distinct-weight bound on $[1,q]$; no ordering of the permuted weights was assumed.
