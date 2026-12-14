# Two-sided exponent bounds for greedy two-choice linear probing (partial)

**Question.** arXiv:2610.00688v1, Section 1, p. 3, unnumbered question and conjecture about **Theorem 1.1 (Greedy two-choice linear probing)** (spacing of the extracted text restored):

> It remains open what the precise value of $c$ is in Theorem 1.1. We conjecture based on preliminary experimental work that $c > 0.5$. This suggests that greedy two-choice linear probing reduces but does not eliminate clustering – it still falls short of the ideal bound envisioned by Peterson [Pet57].

**Result (partial).** Greedy insertion and absent-key query require at least $\varepsilon^{-11/10}/2048$ and $\varepsilon^{-1/10}/32768$ expected probes respectively for sufficiently large $n$, while Theorem 1.1 holds with $c=2/3$, placing the infimum of admissible exponents in $[1/10,2/3]$ without deciding whether it exceeds $1/2$.

The theorem states upper bounds, not the two $\Theta$ laws in `problem.md`: a witness $c$ to the theorem is not unique. Also, it is the **hash choice**, not necessarily the slot of a key, that is immutable. I checked the restatement and proof in Section 5, in particular Lemmas 5.13 and 5.16–5.22: they bound the insertion and query exponents by $2-\Omega(1)$ and $1-\Omega(1)$, respectively. They do not identify a sharp exponent or give this numerical bound. Section 4 is single-choice; Sections 6 and 7 concern other algorithms, with the general immutable-query lower bound of Section 6.4 logarithmic. I checked through the references at the end of the supplied paper; there is no later appendix settling the conjecture.

## Model and merger law

There are $n$ cyclic slots, initially empty. The insertion sequence consists of distinct keys, with independent uniform hash pairs (two independent samples with replacement per key). After $n-k$ insertions there are $k$ free slots and the load is $1-k/n$. A run consists of the occupied slots back to, but not including, the previous free slot, together with its own terminating free slot; its length can be one. The $k$ lengths sum to $n$. An insertion compares distances from its two hashes to their next free slots, scanning rightward including the starting slot. It chooses the smaller distance, choosing the first hash on a tie. For the analysis use ideal sorted order of chosen hash; the implementation under the source paper's ambiguity convention is specified and compared below. A query scans from both hashes until found, or until each sequence has encountered a free slot or a hash strictly greater than the corresponding starting hash. As in the paper, we bound slot probes. The query is for a fixed key, present or absent, not one selected adversarially after observing the hashes.

In estimates for a single merger below, condition on the current multiset of lengths (the *bag*), not their order. Write $X$ for the length at a uniform slot: each run of length $s$ has probability $s/n$. Let $A$ be the length chosen for insertion and $B$ its cyclic successor's length. When $k\ge2$ these are distinct **runs**, not necessarily distinct lengths, replaced by one of length $A+B$.

Here are two facts we need about this conditioning.

* The two candidate lengths are independent copies of $X$. Given their unordered sizes $s\le t$, the chosen length has the mixture law $s$ with weight $1-p$ and $t$ with weight $p=s/(2t)$. Indeed, unless the hash in the longer run lands in its last $s$ slots, the shorter wins. In those last slots the two distances are independent uniforms on the same $s$ offsets; the order of the candidates is random, so ties split equally between the two roles. Equal lengths give the same output in either role. Repeated hits in the same run need no correction.
* The successor is uniform among all other runs given the identity of the winner. To see this, label the initial singleton runs by a random permutation. Their cyclic order is uniform. At each step sample two labeled runs by length and independent uniform offsets within them, without consulting the order; this implements uniform hash pairs. Reveal just the successor of the winning label and contract the ordered pair, giving the merged run their paired label. Conditional on this history, cyclic order stays uniform: each contracted order has exactly one expansion with that ordered adjacency. This proves the fact by induction, and forgetting labels gives the bag law. In particular a run picked by an independent uniform hash has uniform neighbors given the bag and its identity.


### Correct implementation under the ambiguity convention

The chosen hash h_0 is fixed at insertion, but it need not be recoverable from the current position. In an implementation using the source paper's footnote convention, define the effective hash h-hat to be the later of the two hashes that can reach the current slot without crossing an empty slot, in the run's unwrapped order. Keep the keys ordered by effective hash, not merely by h_0. Starting at the winning hash, carry the incoming key to the free slot: at each position compare the effective hashes at that position, leave the smaller key there and carry the larger key forward. While a key moves right its effective hash in run coordinates can only increase, so this single scan preserves the effective-hash ordering. Queries using the same convention are therefore correct. In particular, simply sorting by h_0 and applying the ambiguity rule only at query time is incorrect: with n=8, insertion hashes (0,3), (1,5), then four times (7,7), a fixed-hash ordering places the first two keys at 3 and 4 and can cause a search to stop before the second key.

The effective-hash and ideal fixed-hash implementations have the same occupied slots, run partition, key sets per run and initial choices h_0: the greedy choice of free slot depends only on occupancy and the new pair. In run coordinates h-hat is at least h_0. For a query start q, the scan without early success has length #{u: h(u) <= q} - (q-r) + 1, where r is the start of the run, so its effective-hash length is no greater than the ideal fixed-hash length. Thus the query upper bound below transfers. The displacement potential W is defined using h_0 and equals the sum of occupied positions minus the sum of h_0 within each run, hence is invariant under reordering. In runs containing no key with both hashes in that run, h-hat=h_0, so the discarded-run lower-bound argument transfers as well. The single carry scan also respects the stated insertion probe bound. This distinction repairs the model-to-implementation gap; it does not resolve the exponent.
## A lower bound: even the faster scan has polynomial clustering overhead

Consider $N=n^{-1}\sum_s\sqrt s=\mathbb E[1/\sqrt X\mid\text{bag}]$. A small value means even the candidate with the shorter scan is unlikely to find a free slot quickly. For $a,b>0$ let
\[
 K(a,b)=(\sqrt a+\sqrt b-\sqrt{a+b})/b.
\]
Define $J(s,t;b)$ as the mixture of $K(s,b)$ and $K(t,b)$ under the greedy mixture law above, symmetric in $s,t$. The key lower drift inequality, for all positive $a,b,c$, is
\[
 J(a,b;c)+J(a,c;b)+J(b,c;a)\ \ge\ \lambda(1/\sqrt a+1/\sqrt b+1/\sqrt c),\qquad \lambda=11/20. \tag{L}
\]
We give the full certificate. In inverse-root coordinates $x=1/\sqrt a$, $z=1/\sqrt b$, rationalization gives $K(a,b)=2z^2/(x+z+\sqrt{x^2+z^2})$. This is decreasing in $x$ and increasing in $z$ (divide the denominator by $z$ to see the latter). Scale and permute the three inverse roots so the largest is exactly $D=512$; both sides of (L) are homogeneous of degree one in the inverse roots. With $S=2^{20}$ and integer grid endpoints define
\[
 v(x,z)=\left\lfloor\frac{2z^2S^2}{S(x+z)+1+\lfloor\sqrt{(x^2+z^2)S^2}\rfloor}\right\rfloor .
\]
For $x$ an upper and $z$ a lower endpoint this bounds $SK$ **from below**, including $z=0$. In a pair, put the larger inverse root first: say their upper endpoints are $x\ge y$ and the smaller inverse root has lower endpoint $l$. The probability of choosing the smaller inverse root is at least $l^2/(2x^2)$ since it corresponds to the larger length. Thus, for upper endpoints $x>0$ and lower endpoint $z$ for the third root, a lower bound for $SJ$ is
\[
 V(x,y,l,z)=v(x,z)+\left\lfloor l^2(v(y,z)-v(x,z))/(2x^2)\right\rfloor.
\]
Indeed $v(y,z)\ge v(x,z)$ by the endpoint formula. Bound the two components of the mixture by $v$ first and then use the lower probability. For the two smallest inverse roots in $[i,i+1],[j,j+1]$ in that order, `check.py` verifies

```
for j = 0,...,D-1:
  for i = 0,...,j:
    h = V(j+1,i+1,i,D) + V(D,i+1,i,j) + V(D,j+1,j,i)
    check 20*h >= 11*S*(i+j+2+D)
```

All $131328$ cells pass; using upper endpoints on the right proves (L), including ties and the upper boundary.

Write $N_k$ for the potential at $k$ free slots. Its decrease is $B K(A,B)/n$. Given the winner, sum over successors; if we include the forbidden self-successor in the numerator, the extra term is $A K(A,A)=(2-\sqrt2)\sqrt A\le\sqrt n$. The resulting unrestricted sum divided by $n$ is a size-biased average. By symmetrizing over three independent copies of $X$ as in (L), we obtain for $k\ge2$
\[
 \mathbb E[N_k-N_{k-1}\mid\text{bag}]\ \ge\ (\lambda N_k-1/\sqrt n)/(k-1).
\]
Start at $N_n=1$. Subtract $1/(\lambda\sqrt n)$ from the mean potential; the shifted mean at $k-1$ is at most $1-\lambda/(k-1)$ times the shifted mean at $k$. These factors are nonnegative and at most $((k-1)/k)^\lambda$ because $1-y\le e^{-y}$ and $\log(1+1/(k-1))\le1/(k-1)$. Multiplying the factors gives, for $m=\varepsilon n\ge1$,
\[
 \mathbb E N_m\le \varepsilon^\lambda+1/(\lambda\sqrt n)\le 2\varepsilon^\lambda
\]
for all sufficiently large $n$ under $\varepsilon^{-1}=n^{o(1)}$ (specifically $\varepsilon^{-\lambda}\le\lambda\sqrt n$ suffices).

Set $L=\varepsilon^{-2\lambda}/64$. A uniform hash lands in a run of length less than $L$ with probability at most $\sqrt L\,\mathbb E N_m\le1/4$. Conditional on a length $s\ge L$, its probe count **including the free slot** is uniform on $1,\dots,s$, hence is less than $L/8$ with probability at most $1/8$. Each of the two counts is therefore less than $L/8$ with probability at most $3/8$. By the union bound both are at least $L/8$ with probability at least $1/4$, without needing unconditional independence. Reaching the first free slot on even the faster sequence thus costs at least $L/32=\varepsilon^{-11/10}/2048$ probes in expectation. This is a lower bound for the paper's greedy scanning algorithm. Along admissible loads with $\varepsilon\to0$ it precludes $c<1/10$ in the insertion bound, and hence in the joint theorem.

## The upper bound: a different fractional moment

The potential is $F=n^{-1}\sum_s s^{3/2}=\mathbb E[\sqrt X\mid\text{bag}]$, summing with multiplicity. Its advantage over the quadratic potential is that $F^2$ already bounds the mean smaller candidate length, since $\min(s,t)\le\sqrt{st}$. We will control $F^2$ by proving that the relative drift of $F$ is at most $(5/6)/(k-1)$.

For $a,b>0$ put
\[
 G(a,b)=\frac{(a+b)^{3/2}-a^{3/2}-b^{3/2}}{b}
 =\frac a{\sqrt{a+b}+\sqrt b}+\frac a{\sqrt{a+b}+\sqrt a}.
\]
The identity follows by rationalizing the differences of square roots. This function is nonnegative, increasing in $a$ (also seen by differentiating the numerator of the first expression), and decreasing in $b$ by the last expression. For $s\le t$ put
\[
 H(s,t;b)=(1-p)G(s,b)+pG(t,b),\qquad p=s/(2t),
\]
and extend symmetrically in the first two arguments.

**Local inequality.** For all positive reals $a,b,c$,
\[
 H(a,b;c)+H(a,c;b)+H(b,c;a)\ \le\ \tfrac56(\sqrt a+\sqrt b+\sqrt c). \tag{1}
\]
Here we give a finite integer certificate proof, to avoid assuming that the maximum occurs at equal lengths. By symmetry and homogeneity (degree $1/2$ on both sides) take $0<\sqrt a\le\sqrt b\le\sqrt c=D=512$. Enclose the first two roots in $[i,i+1],[j,j+1]$ with $0\le i\le j<D$, including the top endpoints. The following are all the arithmetic details of the certificate; `certificate()` in `check.py` executes the indicated exhaustion.

Set $S=2^{20}$. For integer endpoints $x>0,z\ge0$, compute $r=\lfloor\sqrt{(x^2+z^2)S^2}\rfloor$ by integer square root, and
\[
 g(x,z)=\left\lceil\frac{x^2S^2}{r+zS}\right\rceil+\left\lceil\frac{x^2S^2}{r+xS}\right\rceil .
\]
Set $g(0,z)=0$. This bounds $S G(x^2,z^2)$ from above by the rationalized formula, taking a right limit at $z=0$. For a sorted pair of roots with upper endpoints $x,y$, lower endpoint $l$ for the larger, and lower endpoint $z$ for the remaining root, define
\[
 U(x,y,l,z)=g(x,z)+\left\lceil P\max(0,g(y,z)-g(x,z))\right\rceil,
 \quad P=\begin{cases}1/2& x\ge l,\\x^2/(2l^2)&x<l.\end{cases}
\]
Indeed, bound each term of the convex mixture separately by monotonicity of $G$, then maximize the resulting linear function of $p$ over $[0,P]$. Thus $U$ bounds $S H$ throughout the cell, even for $l=0$. The finite check, in pseudocode, is

```
for j = 0,...,D-1:
  for i = 0,...,j:
    h = U(i+1,j+1,j,D) + U(i+1,D,D,j) + U(j+1,D,D,i)
    check 6*h <= 5*S*(i+j+D)
```
All $131328$ inequalities hold. The right side uses **lower** endpoints, so this verifies (1) on the whole domain, not just on grid points.

Now write $\Delta$ for the change in an insertion. Given the winning run, $n\Delta F=B G(A,B)$. In summing over its possible successors, adding back the excluded run only increases the numerator. Consequently
\[
 \mathbb E[\Delta F\mid\text{bag}]\le\frac1{k-1}\mathbb E[H(X_1,X_2;X_3)\mid\text{bag}]\le\frac{5F}{6(k-1)}. \tag{2}
\]
Here $X_1,X_2,X_3$ are independent size-biased samples as in the definition of $X$. The factor $B/n$ turns the unrestricted sum into the third size-biased sample. The last inequality averages (1), using interchangeability of the three samples.

## From drift to an insertion bound

We give the second-moment details, since squaring a bound on $\mathbb E F$ would not suffice. Let $M=n^{-1}\sum_s s^4=\mathbb E[X^3\mid\text{bag}]$. For $k\ge2$, $j=1,2,3$, conditioning first on the winning run gives
\[
 \frac{\mathbb E[A^{4-j} B^j\mid\text{bag}]}{n}
 \le \frac{2}{k-1}\mathbb E[X^{4-j}\mid\text{bag}]\mathbb E[X^{j-1}\mid\text{bag}]
 \le \frac{2M}{k-1}.
\]
Indeed, sum $s^j$ over all runs rather than over the allowed successors, and bound the winner's power by the sum of the two candidates' powers. For the last inequality nondecreasing powers have nonnegative covariance: for independent copies $X,Y$ multiply the differences of the two powers at $X,Y$ and take expectations. Expanding $(A+B)^4-A^4-B^4$ now bounds the conditional drift of $M$ by $28M/(k-1)$ (coefficients $4,6,4$). Subscripts below indicate the **number free**. Since $M_n=1$ and $1+d/(k-1)\le (k/(k-1))^d$ for $d\ge1$ by convexity, iteration gives $\mathbb E M_k\le(n/k)^{28}$.

Also $(\Delta F)^2\le (A+B)^3/n^2\le4(A^3+B^3)/n^2$ by convexity. In the bag, $\mathbb E A^3\le2M$; $\mathbb E B^3$ is at most $k/(k-1)$ times the uniform-by-count mean cube, hence at most $2M$. The size-biased mean cube dominates the uniform mean cube by the same nonnegative covariance argument, for length and length cubed under uniform-by-count sampling. Therefore $\mathbb E[(\Delta F)^2\mid\text{bag}]\le16M/n^2$.

Put $\beta=5/3$. Expanding $(F+\Delta F)^2$ and using (2),
\[
 \mathbb E F_{k-1}^2 \le (k/(k-1))^\beta\,\mathbb E F_k^2 + (16/n^2)(n/k)^{28}.
\]
Divide by $(n/(k-1))^\beta\ge1$ and sum the resulting increments down from $F_n=1$. For any target $m\ge2$ with $16(n/m)^{28}\le n$, at every $k\ge m$ this gives
\[
 \mathbb E F_k^2\le(n/k)^\beta[1+(16/n)(n/m)^{28}]\le2(n/k)^\beta. \tag{3}
\]
There are at most $n$ error terms. This is where we use $\varepsilon^{-1}=n^{o(1)}$: with $m=\varepsilon n$, both displayed restrictions on $m$ hold for all sufficiently large $n$.

Finally let $\Phi=n^{-1}\sum_s s^2$, the conditional mean candidate length. Given candidate lengths $s\le t$, the mixture mean of the winner is $s+(s/(2t))(t-s)\le3s/2$. Hence $\mathbb E[A\mid\text{bag}]\le3F^2/2$. Since $\Delta\Phi=2AB/n$ and the conditional mean successor length is at most $n/(k-1)$, (3) gives
\[
 \mathbb E\Phi_{k-1}-\mathbb E\Phi_k\le\frac{6}{k-1}(n/k)^\beta\qquad(k>m).
\]
With $\Phi_n=1$, induction yields $\mathbb E\Phi_k\le4(n/k)^\beta$ for $k\ge m$, since $4\beta\ge6$ and $(k/(k-1))^\beta\ge1+\beta/(k-1)$. At $m$ slots free, the two scans up to the winning free slot and the ordered insertion into that run together use at most four times the sum of the two candidate lengths in probes: scan both, then scan and shift within the chosen suffix (at most a read and a write per shifted slot). Thus the expected insertion probe count is at most $32(n/m)^{5/3}$.

## Queries, including queries to inserted keys

For a start slot $q$ use an upper bound on its scan: inspect through the first free slot or the first key with chosen hash greater than $q$, ignoring early success. The number inspected starts at one. It increases by at most one per insertion, and only if the winner's run contains $q$ *before* insertion. In fact the sorted insertion changes only that run up to its old terminating slot. For $q$ in the run, the last index there of a key with hash at most $q$ advances by at most one (interpret the empty prefix as ending just before the run); the keys in the successor all have hashes to the right of $q$. Taking just the suffix starting at $q$ preserves the one-slot bound. For $q$ elsewhere, its own scan to its old stopping point is unchanged. All comparisons here may be unwrapped at a surviving free slot. This argument uses ordering, not merely the occupied/free pattern.

Fix either hash $q$ of the queried key $u$. Just before another key is inserted at $k$ free slots, the expected length of the run containing $q$ is at most $6(n/k)^\beta$ for $k\ge m$. If $u$ has not been inserted, $q$ is independent uniform, so the bound $4(n/k)^\beta$ already suffices. Otherwise couple to a second process with the insertion of $u$ omitted but all other pairs unchanged. Its occupied set stays a subset of the actual one, differing by one slot. This holds just after inserting $u$. For the induction, if the smaller set would fill the discrepant slot, it catches up to the old larger set, before the larger set adds a slot. If it would fill a different slot, the winning distance is unchanged in the larger set, and the other distance cannot shrink; with consistent first-hash tie breaking the same slot is filled in both. This proves the coupling.

In the omitted process $q$ is independent uniform and there are $k+1$ runs. In the actual one, two of those runs have merged; thus the length at $q$ is bounded by its omitted-process run plus both neighbors. The former has mean at most $4(n/(k+1))^\beta$ and each neighbor has mean at most $n/k$ by uniform cyclic order. Their sum is at most $6(n/k)^\beta$. This comparison needs no independence of the discrepant slot from $q$.

The fresh key's hashes are independent of that run. The probability one of them hits it, necessary for a scan increment, is at most twice its expected length divided by $n$. Sum over both starts. Count the insertion of $u$ itself, if present, separately at cost at most two scan increments. Including the two initially inspected slots, the expected query cost after $n-m$ insertions is bounded by
\[
 4+\frac{24}{n}\sum_{k=m+1}^n(n/k)^\beta
 \le 4+36(n/m)^{2/3}.
\]
Indeed $x^{-\beta}$ decreases and $\int_m^n x^{-\beta}\,dx\le m^{1-\beta}/(\beta-1)$. This proves both asserted upper bounds with the same exponent. The insertion lower bound proved above does not match its upper bound; neither estimate asserts an exact power law.

## Transferring the clustering lower bound to an absent-key query

Let $W$ be the sum, over stored keys, of forward displacements from their chosen hashes to their positions. These paths never cross a free slot. At an insertion from hash $h$ reaching free slot $e$, $W$ increases by the forward distance from $h$ to $e$: the new key's displacement to its ordered position plus the unit shifts of the old keys from there through the slot before $e$ telescope to this distance. Hence the mean increment is at least $(k/n)^{-11/10}/2048-1$ at $k$ free slots, by the faster-scan lower bound (which counted the free slot). Its finite-size condition holds throughout $k\ge m$ once it holds at $m$. When $2m\le n$, sum just the increments at $m<k\le2m$, using nonnegativity for the rest, to get
\[
 \mathbb E[W/n]\ge \varepsilon\big((2\varepsilon)^{-11/10}/2048-1\big)\ge \varepsilon^{-1/10}/8192-1,
\]
where $2^{11/10}\le4$.

Take the independent first hash $q$ of a fixed absent key. In a run ordered by unambiguous hashes, each key at position $j$ with chosen hash $h$ forces a probe of $j$ from each starting $q$ in the cyclic interval $[h,j]$: no earlier key in that suffix can have hash greater than $q$. Thus its displacement divided by $n$ is a lower bound on its contribution to expected probes for this start. Since the key is absent, both scans need a stopping certificate; we count only the first scan. To cover even the paper's convention of interpreting a stored hash by the larger option in case of ambiguity, discard all runs containing a key with *both* hashes in the run. In the remaining runs the chosen hash is identifiable and the argument applies exactly.

Here is an explicit bound on the lost displacement divided by $n$. Set $T=n^{1/4}$. A run of length $s$ contributes at most $s^2/n$; summing over $s>T$ costs at most $M_m/T^2$ since $s^2\le s^4/T^2$. In runs of length at most $T$, a key with both hashes there must have hashes within cyclic distance $T$ (in one direction or the other). For each key this event has probability at most $(2T+1)/n\le3T/n$ by its independent uniform hashes, with no conditioning on the final run. There are at most $n$ keys, so the expected number of discarded short runs is at most $3T$, each costing at most $T^2/n$. The total expected loss is at most $(n/m)^{28}/\sqrt n+3/n^{1/4}\le2$ eventually, by the subpolynomial hypothesis. This bound needs no independence between the run and the ambiguous hash pair.

For $2m\le n$, write $z=\varepsilon^{-1/10}/8192$. The expected query cost is at least $\max(1,z-3)\ge z/4$: use $1$ if $z\le4$ and $z-3$ otherwise. For $2m>n$, the claimed bound $\varepsilon^{-1/10}/32768$ is already below one. This proves the query lower bound without assuming a relationship between the insertion and query exponents.

**What is computed.** The two grid tests for (L) and (1) are the only computer-assisted inequalities in the proof. `py -3.12 check.py` also checks the numerical factors used in the moment and cost estimates, independently enumerates hash-pair transitions from all reachable occupancy masks for $2\le n\le9$ with exact history multiplicities to test the bag/choice/successor law, and tests the ordered scan increment, displacement increment, and displacement-to-scan comparison using the reachable ordered states with at least two free slots for $2\le n\le5$. These small cases are cross-checks, not a limiting argument. The separately written `check/independent_check.py`, sharing no code with `check.py`, certifies (L) and (1) on 2833 and 426 adaptive cells, checks the merger law on 466 weighted tables for $2\le n\le8$, and checks effective-hash insertion and queries on 563623 paired tables for $2\le n\le6$, including the stated $n=8$ failure of query-only ambiguity. It also recomputes the numerical constants and catches four deliberate mutations; the normal record is [results/independent_check.txt](results/independent_check.txt).

Source: Amir Azarmehr, Michael A. Bender, William Kuszmaul, and Rose Silver, *The Power of Two-Choice Linear Probing*, arXiv:2610.00688v1.
