# The last optimal candidate is $\alpha_7$; the unique optimum thereafter is $S_n$

**Question.** Gonzalez, Roychowdhury, Salinas and Veeramachaneni, Conditional Quantization for Some Discrete Distributions, Mathematics 13(11), 1717 (2025), doi:10.3390/math13111717, Section 5, Remark and Conjecture (p. 15), published journal version.

> We conjecture that the sets $\alpha_n(P)$ do not form the conditional optimal sets of $n$-points for $P$ for all $n\in\mathbb N$ with $n\ge4$. If the conjecture is true, then the following questions arise: (i) What is the least upper bound of $n\in\mathbb N$ for which the sets $\alpha_n(P)$ form the conditional optimal sets of $n$-points for $P$ with conditional quantization errors $V_n(P)$? (ii) If $k$ is the least upper bound of $n\in\mathbb N$ for which $\alpha_n(P)$ form the conditional optimal sets of $n$-points for $P$, then what are the forms of $\alpha_n(P)$ for all $n\in\mathbb N$ with $n>k$?

In Section 5 of Gonzalez, Roychowdhury, Salinas and Veeramachaneni, *Conditional Quantization for Some Discrete Distributions* (2025), the atoms are $x_j=1/j$ with masses $w_j=2^{-j}$ for integers $j\ge1$. Write $D(C)=\sum_j w_j\min_{c\in C}(x_j-c)^2$. The fixed center is 0, and $V_n$ is the infimum of $D$ over sets of at most $n$ centers including 0. For conditional optimality the infimum must be attained and the Voronoi cell of 0 must have positive mass.

Use index notation for runs: $[i,h]$ represents the atoms $x_i,\ldots,x_h$. Write $A(i,h)=\mathrm{Av}[i,h]$ for their weighted mean, $E(i,h)=\sum_{j=i}^h w_j(x_j-A(i,h))^2$, and $R(m)=\sum_{j\ge m}w_j x_j^2$ for the cost of a tail at 0. The paper proposes $\alpha_n=\{x_1,\ldots,x_{n-2},A(n-1,2n-1),0\}$ with error $W_n=E(n-1,2n-1)+R(2n)$. Read in light of questions (i) and (ii), its conjecture is that **not every** $n\ge4$ has $\alpha_n$ optimal, not that none does. We prove that the optimal members are exactly those with $4\le n\le7$. The competing family is
\[
 S_n=\{x_1,\ldots,x_{n-3},A(n-2,n-1),A(n,2n+1),0\},\qquad n\ge8.
\]
It has $n$ distinct centers by the strict ordering of the runs. We prove that $S_n$ is the unique optimum for every $n\ge8$, and independently certify the optimal splits for $4\le n\le30$ by exact search.

## Reduction to runs

**Lemma.** For this distribution and every integer $n\ge2$, a minimizer exists, uses exactly $n$ distinct centers, and assigns consecutive nonempty finite runs of indices to its $n-1$ free centers in decreasing order, followed by a whole tail assigned to 0. Each free center is its run's weighted mean. Minimizing the assigned cost over all such partitions, *without* imposing a midpoint test, gives $V_n$. Every minimizing set induces a unique optimal partition, and every optimal partition determines its minimizing set uniquely by its means and 0.

**Proof.** Projecting centers to $[0,1]$ does not increase any distance, since all the atoms and the fixed center lie there. Pad the free list with copies of 0 if necessary. On the compact cube $[0,1]^{n-1}$ the error is continuous: a change by at most $\epsilon$ in each coordinate changes each squared distance by at most $2\epsilon$ (factor the difference of squares), hence changes the minimum by at most $2\epsilon$ and its weighted sum by at most $2\epsilon$ since $\sum_j w_j=1$. The attained minimum on the cube is thus the unrestricted infimum.

For any minimizer, if fewer than $n$ distinct centers are used, insert an atom not already a center (the support is infinite). Its old minimum distance was positive, its new one is zero, and its mass is positive; no other term increases. This contradicts minimality. If a free center is never strictly nearest at an atom, remove it without changing the error, then apply the same insertion. Consequently every free center has a strictly assigned atom. In particular no free center is negative, since 0 would be closer at every atom.

Between two ordered centers $a>b$, the upper one is closer exactly above $(a+b)/2$, the lower exactly below. Thus each nearest-center region is an interval cut out by half-lines; resolving midpoint ties consistently (e.g. in favor of the larger center) gives intervals in center order. Since the atoms are in strictly decreasing order, their index sets in those intervals are consecutive. If $c$ is the smallest positive center, every $x_j<c/2$ belongs strictly to 0. Since $x_j\to0$, the cell of 0 is a nonempty tail and has positive mass, as required by conditional optimality. All other runs are finite and nonempty by the strict-assignment argument.

For a finite nonempty run $I$, put $M=\sum_I w_j$, $S=\sum_I w_j x_j$. Completing the square gives, for any representative $a$,
\[
\sum_I w_j(x_j-a)^2=\sum_I w_jx_j^2-S^2/M+M(a-S/M)^2.
\]
At an optimum $a=S/M$: otherwise replacing the free center by $S/M$ strictly improves even the cost with assignments frozen, and nearest assignments can only improve further. This argument works for either choice at a tie. In fact an atom cannot tie in an optimum: focus on the larger of the two tied centers, necessarily free since 0 is smallest. Resolve just this tie in opposite ways. The run without the atom still has positive mass $M$ by strict assignment. If its first moment is $S$, the mean condition in both assignments gives $(S+w_j x_j)/(M+w_j)=S/M$, so $x_j=S/M$ equals the center, not the midpoint of distinct centers.

Conversely, given any partition into $n-1$ finite nonempty runs and a tail, its means and 0 give a feasible configuration whose distortion is at most the assigned cost. Thus each partition costs at least $V_n$, and the partition obtained from the minimizer attains $V_n$. Conversely, if a partition costs exactly $V_n$, its means and 0 must attain $V_n$. No assigned atom can be strictly closer to another center (that would lower the cost), and this minimizing set has no ties by the preceding paragraph. Its induced partition is therefore exactly the given one. This proves the correspondence. (With $n=1$ the only cell is the whole support at 0.)

## Exact comparison

Let $Q=\sum_{j\ge1}w_j x_j^2$, finite since $x_j\le1$. For $1\le i\le h$ write
\[
 M(i,h)=2^{1-i}-2^{-h},\quad S(i,h)=\sum_{j=i}^{h}\frac{1}{2^j j},\quad A(i,h)=S(i,h)/M(i,h),\quad G(i,h)=S(i,h)^2/M(i,h).
\]
The mass formula sums the finite geometric progression. By the square identity, using the mean on $[i,h]$ saves exactly $G(i,h)$ relative to assigning that run to 0. Hence the assigned cost is $Q-\sum G$ over the finite runs, regardless of the tail start.

For $n=8$ the candidate has singletons $1$ through $6$ **in index notation**, the run $[7,15]$, and then the zero tail. Instead keep just the first five singletons and use the runs $[6,7]$ and $[8,17]$. In coordinates the proposed improvement is the eight-element set
\[
 C=\{1,1/2,1/3,1/4,1/5,v,z,0\},
\]
where, summing $S$ and dividing by $M$ as above,
\[
 u=A(7,15)=2951392/23017995,\quad v=A(6,7)=10/63,\quad z=A(8,17)=710519533/6267020760.
\]
The centers are ordered by the disjoint runs on which they are means. To verify the stated partitions, a cut after $j$ for adjacent centers $a>b$ needs $1/(j+1)<(a+b)/2<1/j$. Between singleton neighbors this holds since the midpoint is strictly between the two atoms. Here are all remaining comparisons, in reciprocal form (the integer part follows by division in each row, with nonzero remainder):

| $(a,b)$ | $2/(a+b)$ | integer part (cut after index) |
|---|---:|---:|
| $(1/6,u)$ | $92071980/13575449$ | 6 |
| $(u,0)$ | $23017995/1475696$ | 15 |
| $(1/5,v)$ | $630/113$ | 5 |
| $(v,z)$ | $12534041520/1705284733$ | 7 |
| $(z,0)$ | $12534041520/710519533$ | 17 |

Thus $D(\alpha_8)=W_8$ and both distortions equal their assigned costs. Cancelling $Q$ and the five shared singleton savings yields
\[
\begin{aligned}
 W_8-D(C)&=G(6,7)+G(8,17)-G(6,6)-G(7,15)\\
 &= (2^{-5}-2^{-7})v^2+(2^{-7}-2^{-17})z^2-2^{-6}/36-(2^{-6}-2^{-15})u^2\\
 &=\frac{1092145824090862231}{2571446300511615477350400}>0.
\end{aligned}
\]
One can also check the sign without the large common denominator: the same difference in costs is $E(7,15)-E(6,7)-E(8,17)+w_{16}x_{16}^2+w_{17}x_{17}^2$. The exchange estimate below bounds it from below by $2^{-7}(1/42)^2[(49/100)(6/5)^2-2/3]>0$. In particular $V_8\le D(C)<W_8$. This proves the existential conjecture as posed; it does not require identifying the optimal eight centers.

## The comparison for all $n\ge8$

**Boundaries.** For $k\ge7$ put $a_k=A(k,2k+1)$. Normalize weights $2^{-i}$ for $0\le i\le k+1$ to a probability distribution on offsets $i$. Its mean is less than 1: the infinite law $2^{-i-1}$ has mean 1 and truncation removes only offsets above the retained ones. Convexity of $1/x$ then gives $a_k\ge1/(k+\mathbb E i)>1/(k+1)$. The normalizing sum is $2-2^{-(k+1)}<2$, so each retained offset has probability greater than $2^{-i-1}$. Since $k+1\ge8$, offsets 1, 2 and 3 are retained. Dropping the other nonnegative terms gives
\[
 1-ka_k=\mathbb E\frac{i}{k+i}\ \ge\ \frac{1}{k+3}\sum_{i=1}^3 i2^{-i-1}
 =\frac{11}{16(k+3)}>\frac1{2k+1},
\]
since $6k>37$. Thus $1/(k+1)<a_k<2/(2k+1)$: the cut satisfies $x_{2k+2}<a_k/2<x_{2k+1}$.

For $\alpha_n$ take $k=n-1$. The midpoint of $x_{k-1}$ and $a_k$ is above $x_k$, since $x_{k-1}-x_k>x_k-x_{k+1}>x_k-a_k$ (the consecutive gaps are $1/[j(j+1)]$, strictly decreasing). It is below $x_{k-1}$, so $D(\alpha_n)=W_n$. For $S_n$ put $v_n=A(n-2,n-1)=(2x_{n-2}+x_{n-1})/3$, since $w_{n-2}=2w_{n-1}$. The midpoint with $x_{n-3}$ is strictly between $x_{n-2}$ and $x_{n-3}$ by the same decreasing-gap inequality, since $v_n>x_{n-1}$. The midpoint of $v_n$ and $a_n$ is above $x_n$ since $v_n>x_{n-1}$ and $a_n>x_{n+1}$. It is below $x_{n-1}$ since
\[
 v_n-x_{n-1}=\frac{2}{3(n-2)(n-1)}<\frac{1}{(n-1)n}<x_{n-1}-a_n
\]
for $n>6$ (the run mean is below $x_n$). All other cuts are between adjacent singletons or at the tail already checked. Hence
\[
 D(S_n)=E(n-2,n-1)+E(n,2n+1)+R(2n+2).
\]
**A one-atom exchange for every $n\ge8$.** Remove $x_{n-1}$ from the run $[n-1,2n-1]$ and refit the remaining run $[n,2n-1]$ at its mean $b$. Write $w=w_{n-1}$ and $m=w(1-2^{-n})$ for the remaining run's mass. By the square identity, fitting the atom and remaining run separately saves $wm(x_{n-1}-b)^2/(w+m)$: this is the variance of the two group means with masses $w,m$. To keep the number of runs fixed, join the freed atom to $x_{n-2}$ and refit that pair. Since $w_{n-2}=2w$, the cost of joining them is $(2/3)w g^2$, where $g=x_{n-2}-x_{n-1}=1/[(n-2)(n-1)]$.

In units of $g$, the distance from the removed atom to $b$ is
\[
 r=\frac{x_{n-1}-b}{g}
 =\frac{\sum_{i=0}^{n-1}2^{-i}(i+1)(n-2)/(n+i)}{\sum_{i=0}^{n-1}2^{-i}}
 >3\sum_{i=0}^{6}\frac{i+1}{2^i(8+i)}=\frac{333461}{274560}>\frac65.
\]
Indeed the denominator is less than 2, the seven retained terms exist, and $(n-2)/(n+i)=1-(i+2)/(n+i)\ge6/(8+i)$. Also $m/(w+m)=(1-2^{-n})/(2-2^{-n})\ge255/511>49/100$, since $s/(1+s)$ increases with $s$. Thus the saving minus the joining cost is greater than
\[
 wg^2\left[\frac{49}{100}\left(\frac65\right)^2-\frac23\right]>0.
\]
So far the zero tail still starts at $2n$. Extending the run at $b$ by the two indices $2n,2n+1$ does not undo the saving. In fact the upper bound on $a_k$ above applies also to $b$: the offsets $0,\ldots,n-1$ include $1,2,3$ and have normalizing sum less than 2, so $1-nb\ge11/[16(n+3)]>1/(2n+1)$. Hence $0<b<2/(2n+1)$, making both atoms strictly closer to $b$ than to 0. Refitting the extended run at $a_n$ can only decrease its cost. This gives exactly the runs of $S_n$ and proves $D(S_n)<W_n$ over the whole range, without a finite case check.

**Uniform estimates.** Scale errors by $L_n=2^n n^4$. The variance of two atoms with weights $p,q$ is $pq/(p+q)$ times their squared gap (by completing the square). Thus the scaled pair cost in $S_n$ is exactly $\frac43[n^2/((n-2)(n-1))]^2$. For any $k\ge1$, evaluating the run at $x_{k+1}$ instead of its mean gives
\[
 2^k k^4 E(k,2k+1)\le \sum_{i=0}^{k+1}2^{-i}(i-1)^2\le4,
\]
since $|x_{k+i}-x_{k+1}|\le |i-1|/k^2$. Here $\sum_{i\ge0}2^{-i}(1,i,i^2)=(2,2,6)$ by differentiating the geometric series at $1/2$. Also $R(m)\le 2^{1-m}/m^2$ by summing the weights. In particular $R(2n+2)\le 2^{-2n-3}/(n+1)^2$, so $L_nR(2n+2)\le n^4/[2^{n+3}(n+1)^2]<n^2/2^{n+3}$. For $n\ge128$ we obtain
\[
 L_n D(S_n)\le 4+\frac43\left(\frac{128^2}{126\cdot127}\right)^2+\frac{128^2}{2^{131}}<\frac{11}{2}.
\]
Indeed each factor $n/(n-d)$ for $d=1,2$ decreases, and the ratio of successive $n^2/2^n$ is $(1+1/n)^2/2\le8/9$ for $n\ge3$.

For a lower bound keep just offsets $0,\ldots,h$ in the run at $k$, where $0\le h\le k+1$, even allowing the mean to be refitted there. Write $p_i=2^{-i}$ and
\[
 U_h=\sum_{i=0}^h p_i i^2-\frac{(\sum_{i=0}^h p_i i)^2}{\sum_{i=0}^h p_i}.
\]
The unnormalized variance of values $y_i$ with weights $p_i$ equals $\sum_{i<j}p_i p_j(y_i-y_j)^2/\sum_i p_i$ by expanding the squares. For $y_i=x_{k+i}$ each difference in absolute value is at least $|i-j|/(k+h)^2$. Applying the identity first to these reciprocals and then to the offsets themselves yields
\[
 E(k,2k+1)\ge 2^{-k} U_h/(k+h)^4.
\]
For $k=n-1$ take $h=8$, for which the finite sums give $U_8=240385/65408$. As $n/(n+7)$ increases and the tail cost is nonnegative,
\[
 L_n W_n\ge 2U_8\left(\frac{n}{n+7}\right)^4\ge 2\frac{240385}{65408}\left(\frac{128}{135}\right)^4>\frac{11}{2}\qquad(n\ge128).
\]
For the upper comparison, $128^2/(126\cdot127)<128/125$ and $(4/3)(128/125)^2<7/5$; the tail term is $2^{-117}<1/10$. Thus the upper bound is less than $4+7/5+1/10=11/2$. For the lower comparison, $2U_8>7$ and $5\cdot128^4>4\cdot135^4$, so the lower bound exceeds $7\cdot4/5>11/2$.

**Limit.** For each fixed $h$, the last run bound gives $\liminf_{k\to\infty}2^k k^4 E(k,2k+1)\ge U_h$, since $k/(k+h)\to1$. The three geometric sums above give $U_h\to6-2^2/2=4$, matching the upper bound. Hence the scaled run tends to 4. The two tails vanish on the $L_n$ scale since $L_nR(2n)\le n^2/2^{n+1}\to0$ and $R(2n+2)\le R(2n)$. For $k=n-1$, the change of scale multiplies the run by $2(n/(n-1))^4\to2$. Consequently $L_n W_n\to8$, whereas $L_n D(S_n)\to4/3+4=16/3$ from the exact pair formula and the run at $k=n$. The distortion ratio tends to **$2/3$**.

## Classification of the optimum for every $n\ge8$

We first determine the last two free runs when their starting index is known. We work with assigned costs: by the reduction lemma, a strictly cheaper suffix contradicts optimality even if a boundary with the unchanged prefix would need to move under nearest assignment.

**One free run and 0.** For a suffix starting at $k\ge7$, with one free center and 0, the unique optimal free run is $[k,2k+1]$. Denote its cost including the tail by $F(k)=E(k,2k+1)+R(2k+2)$. Indeed the compactness and mean arguments in the reduction lemma apply to the restricted sum over $j\ge k$ (its mass is at most 1). A free center at $x_k$ strictly improves on using 0 alone, so an optimum has a nonempty finite free run $[k,t]$ and center $c=A(k,t)\le x_k$. Every atom through $2k-1$ is strictly above $c/2$, hence $t\ge2k-1$. As in the boundary proof, truncating the geometric law gives $c>1/(k+1)$, and the retained offsets include $1,2,3$, giving $1-kc\ge11/[16(k+3)]>1/(2k+1)$. Thus $x_{2k+2}<c/2<x_{2k+1}$ forces $t=2k+1$.

Moving the start one step later can save only a bounded amount:
\[
 F(k)-F(k+1)<2w_k/k^4\qquad(k\ge7).
\]
To see this, take the optimal free run starting at $k+1$ and add atom $k$ to it, leaving its tail unchanged. By the two-group variance formula the refitted cost increases by $w_k M(x_k-a_{k+1})^2/(w_k+M)$, where the run mass $M<\sum_{j\ge k+1}w_j=w_k$. Its mean is above $x_{k+2}$ and below $x_k$, so the gap is less than $2/[k(k+2)]$. The resulting assigned cost bounds $F(k)$ from above, proving the inequality.

**Two free runs and 0.** On a suffix starting at $s\ge6$ the unique minimizing first run, given two free runs, is the pair $[s,s+1]$. For each first run, the second must be optimal on the remaining suffix, by replacement. If the first is a singleton, its cost with the rest is $F(s+1)$. The one-atom exchange above with $n=s+2$ strictly improves this to $E(s,s+1)+F(s+2)$ (all earlier singleton costs cancel).

If instead the first run ends at $k\ge s+2$, compare the cost before and after removing its final atom $k$. Before adding that atom the run $[s,k-1]$ has mass $m\ge6w_k$ and mean $b\ge(2x_{k-2}+x_{k-1})/3$: any additional atoms lie above the last two. Since $x_{k-i}-x_k=i/[k(k-i)]>i/k^2$ for $i=1,2$, removing $k$ and refitting saves
\[
 \frac{w_k m}{w_k+m}(b-x_k)^2>\frac67\left(\frac53\right)^2\frac{w_k}{k^4}>2w_k/k^4.
\]
This exceeds the cost $F(k)-F(k+1)$ of taking $k$ into the suffix. Shortening strictly improves any first run of length at least three. This leaves only the pair, with its unique optimal continuation.

**Forcing the prefix.** Fix $n\ge8$ and put $r_d=n^2/[(n-d)(n-d+1)]$ for $1\le d\le4$. The scaled cost of a pair starting at $n-d$ is $L_n E(n-d,n-d+1)=(2^d/3)r_d^2$. The uniform estimates give the feasible upper bound
\[
 L_n V_n\le L_n D(S_n)\le 4+\tfrac43 r_2^2+n^2/2^{n+3}.
\]
If a nonsingleton run starts at $j\le n-4$, fitting just its first two atoms already costs at least as much as the pair at $n-4$ (both the weights and the gap decrease with $j$). Its scaled cost is therefore at least $(16/3)r_4^2$, strictly above the upper bound: $r_4>r_2$, $r_4^2>n/(n-4)>1+1/n$, and $n^2/2^{n+3}<1/n$. The last inequality holds at 8 and $n^3/2^{n+3}$ decreases thereafter, with successive ratio at most $(9/8)^3/2<1$. Since there are $n-1$ nonempty free runs before the zero tail, the first $n-4$ indices must all be singletons.

Three free runs remain. The first, starting at $n-3$, cannot have length three or more. Fitting just its first three atoms costs at least $2^{-(n-3)}U_2/(n-1)^4$, by the pairwise variance bound above with offsets $0,1,2$. Here $U_2=3/2-1^2/(7/4)=13/14$. The scaled lower bound exceeds $8U_2=52/7$, whereas the feasible upper bound is at most $4+(4/3)(64/42)^2+1/32<52/7$ (both $r_2$ and $n^2/2^{n+3}$ decrease for $n\ge8$).

If this run is a singleton, the two-run result at $s=n-2$ forces exactly the partition of $S_n$. If it is a pair, the same result at $s=n-1$ forces a second pair and then the suffix of cost $F(n+1)$. Write $P(j)=E(j,j+1)$. This alternative pays $P(n-3)+P(n-1)$ in place of $P(n-2)$, an extra cost whose scaled value is
\[
 \tfrac83 r_3^2+\tfrac23 r_1^2-\tfrac43 r_2^2>2,
\]
since $r_3>r_2>1$ and $r_1>1$. Its scaled suffix saving $L_n[F(n)-F(n+1)]$ is less than 2 by the one-run bound. Thus even this alternative is strictly more costly. Existence and the partition correspondence now give **unique optimality of $S_n$ for all $n\ge8$**, without a finite computation.

## Exact search and the optimal splits through 30

The exact search in `check.py` also determines equality or strict inequality for *every* $4\le n\le30$, not just whether a particular competing set works. The finite cutoff is certified as follows.

For $k\ge1$ and $t\ge k$, let $H(k,t)$ be the largest savings for a partition of $1,\ldots,t$ into exactly $k$ nonempty free runs with means. Set $H(0,0)=0$, leaving other impossible states undefined. Removing the last run, or appending it in the reverse construction, gives
\[
 H(k,t)=\max_{k\le i\le t}\{H(k-1,i-1)+G(i,t)\}
\]
with undefined predecessors skipped. The finite problem is solved by increasing $k$. For fixed $n$ in the check, put $k=n-1$, $T=4n$, and $B=\max_{k\le t\le T} H(k,t)$. Here $t$ is the index just before the zero tail. By the lemma, maximizing savings over all $t$ is equivalent to minimizing the distortion.

For any omitted split ($t>T$), let $c_j$ denote the originally assigned center and $s_j=w_j[x_j^2-(x_j-c_j)^2]$. Then $Q-\mathrm{Cost}=\sum_{j\le T}s_j+\sum_{j>T}s_j$ atom by atom, even if a run straddles $T$; the individual savings need not be nonnegative. Restrict the assignment to the first $T$ atoms. These atoms meet at most $k$ free runs. Refitting their means can only improve the savings there. If there are fewer than $k$ runs, split a nonsingleton and refit, as often as needed: such a run exists at each step because $T\ge k$, and separate means are at least as good as using the old representative on both pieces. Hence the original savings up to $T$ are at most $H(k,T)$. Beyond $T$ the cost is nonnegative, so the additional savings cannot exceed the all-zero cost there, at most $2^{-T}/(T+1)^2$ since $x_j\le1/(T+1)$ there and the remaining mass is $2^{-T}$. Therefore the strict test
\[
 B>H(k,T)+2^{-T}/(T+1)^2
\]
excludes every omitted split. For reproducibility the following are lower bounds $2^{-d}$ on the margin $B-H(k,T)-2^{-T}/(T+1)^2$, in increasing order of $n$ within each row. The executable appendix computes $d$ as the least nonnegative integer for which multiplying the exact margin by $2^d$ gives at least 1.

| $n$ | $d$ (one per index) |
|---|---|
| 4–12 | 14, 17, 20, 23, 28, 30, 33, 35, 37 |
| 13–21 | 40, 42, 44, 47, 49, 51, 53, 56, 58 |
| 22–30 | 60, 62, 64, 66, 69, 71, 73, 75, 77 |

The script differences exact mass and first-moment prefixes to tabulate $G(i,t)$ through $t=120$, computes the recurrence through $k=29$, and checks the cutoff test. Thus $Q-B=V_n$. It compares the candidate savings with $B$ and checks the strict midpoints of the candidate and winning splits. It traces **every** maximizing $t$ and, recursively, every last run attaining each maximum down to $(0,0)$; a split is optimal exactly when all these equalities hold. There is just one winner per $n$. For $n=4,5,6,7$ it is the proposed split, so $D(\alpha_n)=W_n=V_n$, in agreement with Proposition 11. Here are the other winners. The singleton column lists indices, each in its own run; the last index column is the **first** atom served by 0.

| $n$ | Singletons | Next run | Last free run | Tail start | $S_n$ optimal? |
|---:|:---|:---|:---|---:|:---|
| 8 | 1–5 | [6,7] | [8,17] | 18 | yes |
| 9 | 1–6 | [7,8] | [9,19] | 20 | yes |
| 10 | 1–7 | [8,9] | [10,21] | 22 | yes |
| 11 | 1–8 | [9,10] | [11,23] | 24 | yes |
| 12 | 1–9 | [10,11] | [12,25] | 26 | yes |
| 13 | 1–10 | [11,12] | [13,27] | 28 | yes |
| 14 | 1–11 | [12,13] | [14,29] | 30 | yes |
| 15 | 1–12 | [13,14] | [15,31] | 32 | yes |
| 16 | 1–13 | [14,15] | [16,33] | 34 | yes |
| 17 | 1–14 | [15,16] | [17,35] | 36 | yes |
| 18 | 1–15 | [16,17] | [18,37] | 38 | yes |
| 19 | 1–16 | [17,18] | [19,39] | 40 | yes |
| 20 | 1–17 | [18,19] | [20,41] | 42 | yes |
| 21 | 1–18 | [19,20] | [21,43] | 44 | yes |
| 22 | 1–19 | [20,21] | [22,45] | 46 | yes |
| 23 | 1–20 | [21,22] | [23,47] | 48 | yes |
| 24 | 1–21 | [22,23] | [24,49] | 50 | yes |
| 25 | 1–22 | [23,24] | [25,51] | 52 | yes |
| 26 | 1–23 | [24,25] | [26,53] | 54 | yes |
| 27 | 1–24 | [25,26] | [27,55] | 56 | yes |
| 28 | 1–25 | [26,27] | [28,57] | 58 | yes |
| 29 | 1–26 | [27,28] | [29,59] | 60 | yes |
| 30 | 1–27 | [28,29] | [30,61] | 62 | yes |

In addition to certifying this table, `check.py` checks the three means, five reciprocal comparisons and exact positive difference at eight, the shifted-gain inequalities for $8\le n<128$ and independently at 200, and the value of $U_8$ and both rational bounds at the threshold 128. It also checks the three-atom, tail decay and shortening constants of the classification, the last-run saving for $7\le k<128$ and at 200, and the prefix and extra-pair bounds for $8\le n<128$ and at 200. All computations use only integers and rational arithmetic; no evaluation of $Q$ is needed.

**Consequences.** The conjecture holds. For question (i) the set of qualifying indices is $\{4,5,6,7\}$, with least upper bound **7**. The proposed family in the question is defined for $n\ge4$; including any indices $n\le3$ under an extension would not change this bound. Proposition 12 ($n=200$) and the remark claiming optimality “for all $7<n<200$” are false: in every such case $V_n\le D(S_n)<D(\alpha_n)$. For question (ii), the classification proves that **$S_n$ is the unique conditional optimal set for every $n>7$**, with $V_n=E(n-2,n-1)+E(n,2n+1)+R(2n+2)$. The finite table independently verifies the first 23 cases of this conclusion.

## Appendix: executable finite verification

The following is the full source of `check.py` (Python 3.12, standard library). It can be run on its own; it needs no data files.

```python
"""Exact run-partition search; all costs are expressed as savings over {0}."""
from fractions import Fraction as F


def require(test, message):
    if not test:
        raise ArithmeticError(message)


N = 30
TMAX = 4 * N
mass = [F(0)]
first = [F(0)]
N0 = 128
for j in range(1, max(TMAX, 2*200+3) + 1):  # also compare the Proposition 12 case
    w = F(1, 2**j)
    mass.append(mass[-1] + w)
    first.append(first[-1] + w / j)


def av(i, j):
    return (first[j] - first[i-1]) / (mass[j] - mass[i-1])


def gain(i, j):
    return (first[j] - first[i-1]) * av(i, j)


G = {(i, j): gain(i, j)
     for j in range(1, TMAX + 1) for i in range(1, j + 1)}


def consistent(runs):
    """Strict Voronoi boundaries, including the one with the zero tail."""
    centers = [av(i, j) for i, j in runs] + [F(0)]
    for (_, j), a, b in zip(runs, centers, centers[1:]):
        if not F(1, j+1) < (a+b)/2 < F(1, j):
            return False
    return True


dp = {(0, 0): F(0)}
for k in range(1, N):
    for t in range(k, TMAX+1):
        dp[k, t] = max(dp[k-1, i-1] + G[i, t]
                       for i in range(k, t+1) if (k-1, i-1) in dp)

def optimal_runs(k, t):
    if k == 0:
        yield []
        return
    for i in range(k, t+1):
        if (k-1, i-1) in dp and dp[k-1, i-1] + G[i, t] == dp[k, t]:
            for prev in optimal_runs(k-1, i-1):
                yield prev + [(i, t)]


print(' n  singleton indices | other runs | first index at 0 | cutoff d')
equal = []
smaller = []
cutoff_exponents = [14, 17, 20, 23, 28, 30, 33, 35, 37,
                    40, 42, 44, 47, 49, 51, 53, 56, 58,
                    60, 62, 64, 66, 69, 71, 73, 75, 77]
for n in range(4, N+1):
    T = 4*n
    best = max(dp[n-1, t] for t in range(n-1, T+1))
    # If the zero tail starts beyond T+1, at most n-1 runs meet 1..T.
    omitted_bound = dp[n-1, T] + F(1, 2**T * (T+1)**2)
    margin = best - omitted_bound
    require(margin > 0, f'inconclusive truncation for n={n}')
    d = 0  # least d >= 0 with cutoff margin >= 2**(-d)
    while margin * 2**d < 1:
        d += 1
    require(d == cutoff_exponents[n-4], f'cutoff certificate n={n}')
    runs = [(i, i) for i in range(1, n-1)] + [(n-1, 2*n-1)]
    require(consistent(runs), f'candidate boundaries n={n}')
    cand = sum(G[r] for r in runs)
    require(best >= cand, f'missing candidate n={n}')
    (equal if best == cand else smaller).append(n)
    opts = [v for t in range(n-1, T+1) if dp[n-1, t] == best
            for v in optimal_runs(n-1, t)]
    expected = (runs if n <= 7 else
                [(i, i) for i in range(1, n-2)] + [(n-2, n-1), (n, 2*n+1)])
    require(opts == [expected] and consistent(expected), f'optimal splits n={n}')
    for v in opts:
        blocks = [(i, j) for i, j in v if i < j]
        print(f'{n:2}  1..{blocks[0][0]-1} |', *(f'[{i},{j}]' for i, j in blocks),
              '|', v[-1][1]+1, '|', d)

u, v, z = av(7, 15), av(6, 7), av(8, 17)
require((u, v, z) == (F(2951392, 23017995), F(10, 63), F(710519533, 6267020760)),
        'n=8 centroids')
for a, b, j, recip in [(F(1, 6), u, 6, F(92071980, 13575449)),
                        (u, 0, 15, F(23017995, 1475696)),
                        (F(1, 5), v, 5, F(630, 113)),
                        (v, z, 7, F(12534041520, 1705284733)),
                        (z, 0, 17, F(12534041520, 710519533))]:
    require(2/(a+b) == recip and j < recip < j+1, 'n=8 boundary')
delta = G[6, 7] + G[8, 17] - G[6, 6] - G[7, 15]
require(delta == F(1092145824090862231, 2571446300511615477350400) > 0, 'witness gain')
r_lower = 3 * sum(F(i+1, 2**i * (8+i)) for i in range(7))
require(r_lower == F(333461, 274560) > F(6, 5), 'exchange distance')
require(F(255, 511) > F(49, 100) and F(49, 100)*F(6, 5)**2 > F(2, 3),
        'exchange saving exceeds pair cost')
require(delta > F(1, 2**7 * 42**2) * (F(49, 100)*F(6, 5)**2 - F(2, 3)),
        'eight-point exchange margin')
require(equal == list(range(4, 8)) and smaller == list(range(8, N+1)), 'search results')
print('Exact search, certified infinite-tail cutoff for each n:')
print('V_n = W_n:', *equal)
print('V_n < W_n:', *smaller)
print('n=8 witness: W_8 minus witness error =', delta)
for n in [*range(8, N0), 200]:
    require(gain(n-2, n-1) + gain(n, 2*n+1) > gain(n-2, n-2) + gain(n-1, 2*n-1),
            f'shifted split at n={n}')
print('Exact shifted-set improvement: 8..127 and 200.')

p = [F(1, 2**i) for i in range(9)]
U8 = sum(i*i*w for i, w in enumerate(p)) - sum(i*w for i, w in enumerate(p))**2 / sum(p)
require(U8 == F(240385, 65408), 'nine-term index variance')
a = N0
require(2*U8*F(a, a+7)**4 > F(11, 2) >
        4 + F(4, 3)*F(a*a, (a-2)*(a-1))**2 + F(a*a, 2**(a+3)), 'uniform bounds')
require(F(a*a, (a-2)*(a-1)) < F(128, 125) and F(4, 3)*F(128, 125)**2 < F(7, 5)
        and F(a*a, 2**(a+3)) == F(1, 2**117) < F(1, 10), 'upper bound factors')
require(2*U8 > 7 and F(128, 135)**4 > F(4, 5), 'lower bound factors')
print('Scaled bounds for n >= 128: D(S_n) below 11/2, W_n above 11/2.')
# Constants for the all-n classification, and exact local cost cross-checks.
u2 = sum(i*i*p[i] for i in range(3)) - sum(i*p[i] for i in range(3))**2 / sum(p[:3])
require(u2 == F(13, 14) and 4 + F(4, 3)*F(64, 42)**2 + F(1, 32) < 8*u2,
        'three-atom exclusion')
require(8**3 < 2**11 and F(9, 8)**3 < 2 and F(6, 7)*F(5, 3)**2 > 2,
        'tail decay and shortening margin')
for n in [*range(7, N0), 200]:
    # F(n) - F(n+1): cancel the common all-zero cost from n+1 onward.
    scale = 2**n * n**4
    saving = F(1, 2**n * n**2) - gain(n, 2*n+1) + gain(n+1, 2*n+3)
    require(scale*saving < 2, f'last-run saving n={n}')
    if n >= 8:
        r1, r2, r3, r4 = (F(n*n, (n-d)*(n-d+1)) for d in range(1, 5))
        upper = 4 + F(4, 3)*r2**2 + F(n*n, 2**(n+3))
        require(upper < min(F(16, 3)*r4**2, 8*u2), f'prefix exclusion n={n}')
        require((8*r3**2 + 2*r1**2 - 4*r2**2)/3 > 2, f'extra pair cost n={n}')
print('Classification: prefix, last-run and pair bounds verified at test indices.')
print('All checks passed.')
```
