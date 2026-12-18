# Strict cycles for all sufficiently extreme biases

Source: Soren Riis and Mike Paterson, Coin flipping and waiting times paradoxes: Why fair coins are exceptional, arXiv:2601.16580v2, 2026. https://arxiv.org/abs/2601.16580

Riis and Paterson, §VII, “Brief Outlook” (the supplied source text, lines 1245–1251; spacing and mathematical typesetting restored):

> **Open Question 44 (Cycles under a common non-fair bias).** For a non-fair binary source, must there always be finite patterns $A, B, C$ forming a non-transitive random-tie cycle on independent streams? If so, how does the least possible value of $\max\{|A|, |B|, |C|\}$ depend on the bias? Our examples and exact short-pattern census answer this only on particular bias intervals.

**Result (partial).** Writing $q=\min(p,1-p)$ and $M(p)$ for the least maximum length (infinity if no cycle exists), we prove $M(p)\le 12221/(9999q)$ whenever $0<q\le 1-(9999/10000)^5$, and $10\le M(p)\le120$ at $q=1/100$; we retain the previous result $M(p)=9$ on $I=[7994/10000,7996/10000]$ and $1-I$.

The addendum at the end certifies further cycles on 436 closed bias intervals. Their union on $p>1/2$ has width 0.076241589 and longest component $[0.965735315,0.985186437]$; together with the endpoint band it gives existence on $[0.999497565,1)$. Reflection gives the same for $p<1/2$.

The endpoint bands and the bounds at $q=1/100$ are new here. Unlike the bounded-length windows in the paper and our previous interval, the endpoint result uses words chosen as a function of the bias and covers a whole punctured neighborhood of **each** deterministic source. It gives an upper bound, not a claim that length of order $1/q$ is necessary.

The section reference in the supplied question summary is off by one: §VI contains the computational results, not the question. To check the scope, I compared the question with the common-bias census (Theorems 41–43 and Appendix E, especially E-C), the unequal-bias construction (Proposition 39), and the two-pattern reversal theorem. The census stops at length eight; the reversal theorem does not provide a third word. After §VII there are the references and Appendices A–E: A–B concern the fair order and the reversal cover, C–D give derivations for examples, and E reports finite windows. They do not give existence on $I$ or resolve the universal quantifier.

## Witness and race convention

A word is nonempty over $\{H,T\}$. On an i.i.d. stream with $\Pr(H)=p$, $\tau_U$ is the number of tosses up to and including the last letter of the first copy of $U$. In each comparison the two streams are independent with the **same** $p$. Write
\[
 W(U,V)=\Pr(\tau_U<\tau_V)+\tfrac12\Pr(\tau_U=\tau_V),\qquad g(U,V)=2W(U,V)-1.
\]
A directed edge means $g>0$, and a cycle requires all three edges strictly positive in cyclic order. All waiting times here are finite with finite mean: in disjoint blocks of word length the independent success probability is the positive word probability. Consequently $g(V,U)=-g(U,V)$, including in the presence of ties.

On $I$ the witness in winning order is
\[
             A=H^9,\qquad B=H^8T,\qquad C=THT.
\]
For example, at $r=1599/2000$ the values of $10^5g$ on $(A,B),(B,C),(C,A)$ lie strictly between $k$ and $k+1$ for $k=1580,167,148$, respectively. The proof below certifies the **whole interval**, not just this point. It also checks all shorter competitors, independently of the paper's table.

## Computing an edge from the two words

For a length-$m$ word $U$, let $c$ be its probability in one block. Use every border length $b$ (the length-$b$ prefix is the length-$b$ suffix), including $m$ but not zero. Let $c_b$ be the block probability of that prefix. Set
\[
 D_U(z)=c z^m+(1-z)\sum_b (c/c_b)z^{m-b},\qquad F_U(z)=\mathbb E z^{\tau_U}.
\]
Then $D_U F_U=c z^m$. Indeed, for every $N\ge m$ the probability of a copy ending at $N$ is $c$. Condition on the first hit at $N-j$. For $j\ge m$ the conditional terminal-copy probability is $c$ by independence. For $0\le j<m$ it is zero unless $b=m-j$ is a border, in which case the required continuation has probability $c/c_b$. Thus the series $cz^m/(1-z)$ is $F_U(z)$ times $\sum_b(c/c_b)z^{m-b}+cz^m/(1-z)$, as claimed. In particular the list of pairs $(b,\text{number of heads in that prefix})$, called the profile, determines the law for every $p$. Also
\[
 \mu_U(p)=\mathbb E\tau_U=\sum_b 1/c_b:
\]
this follows by taking $z\uparrow1$ in $(1-F_U(z))/(1-z)=\sum_b(c/c_b)z^{m-b}/D_U(z)$.

For a length-$n$ opponent $V$, use the $n$ transient prefix states indexed by $0,\ldots,n-1$. From state $i$ append a letter to the length-$i$ prefix and take the longest suffix that is a prefix of $V$. This tracks the longest matching suffix by induction: deleting the new letter from any nonempty new match gives a previous match. Drop transitions completing $V$, and let $Q$ be the remaining transition matrix (row to column). Starting at state zero, $\Pr(\tau_V>k)=e_0^t Q^k\mathbf1$, where $e_0$ is the first unit vector and $\mathbf1$ the column of ones. Every row sum of $Q^n$ is at most $1-\Pr(V)$, since the next $n$ letters could spell $V$. Thus all eigenvalues of $Q$ have modulus less than one.

Conditional on $\tau_U=k$, twice the score is the sum of the two survival probabilities for $V$ at $k-1$ and $k$, by independence. Averaging, i.e. substituting $Q$ into the convergent series $F_U(z)/z$, gives
\[
 2W(U,V)=e_0^t D_U(Q)^{-1}\,c Q^{m-1}(I_n+Q)\mathbf1,
\]
with $I_n$ the identity matrix. Indeed $D_U(0)=1$ and $D_U$ has no zero in $|z|<1$ by the identity with the analytic $F_U$ and nonzero $cz^m$ for $z\ne0$. Thus $D_U(sQ)$ is nonsingular for $0\le s\le1$ (triangularize $Q$ over the complex numbers). Its real determinant starts at one and is always positive.

Here is the integer form used in the certificate. For $p=a/d$, $0<a<d$, set
\[
 K=d^{2m}D_U(Q),\quad y=d^{2m} cQ^{m-1}(I_n+Q)\mathbf1,
 \quad N(a,d)=\det K_{0\gets y}-\det K,
\]
where the subscript replaces the first column. By Cramer's rule $g=N/\det K$ with strictly positive denominator. These are unreduced determinants: the scale matters for interpolation. Every entry of $K,y$ is a homogeneous integer polynomial of degree $2m$ in $(a,d)$. In fact $M=dQ$ has linear entries, $d^m c$ has degree $m$, and $d^j c/c_b$ has degree $j$ for $j=m-b$. In a border term of $K$ the remaining powers of $d$ multiplying $M^j$ and $-M^{j+1}$ are $d^{2m-2j}$ and $d^{2m-2j-1}$, respectively; $j\le m-1$. The column $y$ is $(d^m c) M^{m-1}(dI_n+M)\mathbf1$. This proves the assertion and hence homogeneity of $N$ of degree $D=2mn$ (allowing the zero polynomial).

## Certifying signs on an interval

Use $a(t)=7994+7996t$, $d(t)=10000(1+t)$. The ratio ranges from the left endpoint of $I$ at zero to its right endpoint at infinity. Form $P(t)=N(a(t),d(t))$, of degree at most $D$. If **all** its coefficients through degree $D$ are strictly positive, $g>0$ throughout $I$: at the right endpoint use the leading coefficient $N(7996,10000)$ by homogeneity. Strictly negative coefficients give $g<0$ in the same way. In every other case the test is inconclusive, not a sign inference.

`check.py` computes $P$ at the integers $0,\ldots,D$. It reconstructs it as $\sum_{k=0}^D (\Delta^kP(0)/k!)\prod_{j=0}^{k-1}(t-j)$, where $\Delta$ is the forward difference. This formula agrees at the sample integers by binomial expansion of the shift operator $(1+\Delta)^i$ at $i=0,\ldots,D$; degree then gives identity. The program expands the nested products into ordinary coefficients before testing them. Thus the samples alone are **not** the interval test.

For efficiency in checking the lower bound there is also a cheaper sufficient test. With $g_s$ the margin at bias $s$, for all $s,r\in(0,1)$,
\[
 |g_s-g_r|\le 4|s-r|\min(\mu_U(r),\mu_V(r)).
\]
To see this, generate each toss by thresholding a uniform variable and use the same variables for biases $r,s$, independent across tosses and players. Until the race at $r$ stops, a discrepancy on either stream is necessary to change its outcome. Reaching round $k$ at $r$ depends only on earlier variables, so the union bound for any such discrepancy is $2|s-r|\sum_{k\ge1}\Pr_r(\min(\tau_U,\tau_V)\ge k)$. The sum is at most the smaller mean. The realized signed outcome takes values $1,0,-1$ for win, tie, loss, so its change costs at most two. This proves the bound. With $r=1599/2000$ use $|s-r|\le 1/10000$ for every $s\in I$; only a **strict** margin above the error certifies the central sign.

## Finite verification and minimality

The following are the exact finite steps implemented in `check.py`:

1. Compute the central margins quoted above and apply the polynomial coefficient test to the three witness edges. It returns positive in each direction $A\to B\to C\to A$.
2. Enumerate all words of lengths one through eight by binary products. Keep one representative for each profile; there are 170. This loses no strict triangle because identical profiles give identical laws, hence tie against one another and have identical scores against every independent opponent.
3. For each unordered pair of different profiles compute $g_r$. Apply the smaller-mean bound, and if it does not decide the edge apply the polynomial test. Insert only the winning direction for a certified sign and **both** directions for an inconclusive comparison. One pair needs both directions. For every stored $u\to v$ and every stored $v\to w$, test for membership of $w\to u$. No such closing edge is present. This is an exhaustive triangle check on a supergraph of every strict-win graph on $I$; there are no loops.

For reproducibility, `powers` constructs $M^j$ by successive transitions, and `signed_dets` forms the integer system above. `cramer` reverses the variable columns, leaving column zero last, then eliminates in the augmented matrix by the update $(\text{pivot}\cdot A_{ik}-A_{ij}A_{jk})/\text{previous pivot}$ (initial divisor one). To see the scaling, after eliminating an invertible leading block $B$, each active entry is $\det(B)$ times the corresponding ordinary Schur-complement entry. This holds for the empty block; adjoining the next pivot multiplies $\det(B)$ by the ordinary Schur pivot, giving precisely the new divisor scaling in the displayed update. Thus the two last entries are determinants with the last column respectively retained and replaced, by the block determinant formula. Row swaps among active rows permit a nonzero pivot since $K$ is nonsingular; their signs and the column reversal are undone. The checker tests exact divisibility at each elimination and interpolation division.

Step 1 gives maximum length nine, and steps 2–3 exclude every smaller maximum. Finally swapping $H$ and $T$ on all streams carries a race at $p$ to the complemented race at $1-p$, preserving waiting times and lengths in both directions. This proves the same minimum on $1-I$. We use this reflection also in the following new results.

## Searching the first unclassified length at an extreme bias

At $p=99/100$, outside the previous windows, `search_nine` enumerates **all** words of length at most nine just as above (264 profiles), takes the exact signed determinant for every pair of different profiles and inserts exactly its strict-win edge, if any. Testing every directed path of length two for a closing edge gives no strict triangle. This is a lower bound of ten, not a counterexample to existence. In fact the following words win cyclically at this bias:
\[
 H^{120},\qquad H^{79}TH,\qquad H^{38}TH^{34}.
\]
The finite probability certificate below verifies that each random-tie score exceeds $501/1000$.

## A construction up to the deterministic endpoints

It suffices to consider $p=1-q$ by reflection. Set $p_0=9999/10000$, $\lambda_0=-\log p_0$, and assume $p_0^5\le p<1$. In time units where the reference toss has duration one, let the actual toss have duration $r=(-\log p)/\lambda_0$, so $0<r\le5$. Write $(n)$ for $H^n$ and $(i,j)$ for $H^i T H^j$. Use the three templates, in winning order,
\[
 (12221),\quad (7800,400),\quad (3800,3600).
\]
The **actual words** are obtained by replacing every head count $h$ by $\lfloor h/r\rfloor$, leaving the single $T$ unchanged. All counts are positive. Their maximum length is at most $12221/r$: for the two words with a tail use $i+j+r\le12221$. Integrating $1/(1-s)$ from $0$ to $1-p$ gives $1-p\le-\log p\le(1-p)/p$. Thus $12221/r\le12221/(9999q)$.

Here is why one finite race certificate suffices for **every** $r$ in this range. Couple each player's reference and actual stream using random points on the nonnegative time axis. For a grid of width $d$ use the bins $[kd,(k+1)d)$, $k\ge0$: a bin is a head if empty and a tail otherwise. Use widths $1$ and $r$ on the same axis. Concretely one can split the axis at the union of the grid boundaries, put independent Poisson counts of mean $\lambda_0\ell$ on the pieces of length $\ell$, and place that many uniform points independently on each piece. Disjoint bins of either grid have independent Poisson counts of the required means (the count PGFs $\exp(\lambda_0\ell(z-1))$ multiply). There are almost surely no points on boundaries. This gives precisely the head probabilities $p_0,p$ respectively. Use independent axes for the two players.

For each template define its **slow reference word** by adding 5 to each head count, and its **fast reference word** by subtracting 6 from each. All are positive. Compare completion times measured at the right ends of bins, in the common time units.

* A slow reference hit gives an actual hit no later than itself, provided its marked bin (the $T$ bin, if present) contains only one point. For a run, take the first actual boundary at or after the beginning of the empty reference interval. Less than or equal to $r$ units are lost and $\lfloor n/r\rfloor$ full empty cells fit. For a marked word use the actual bin containing the unique point. Its ends are within $r$ of the point. The $\lfloor i/r\rfloor$ cells before it and $\lfloor j/r\rfloor$ after it stay inside the reference occurrence: on each side the slow padding is at least $r$ beyond the requested head duration. They are empty since the occurrence has only one point.
* Conversely an actual hit gives a fast reference hit no later than itself, provided its marked bin, if present, contains only one point. For a run, the empty interval has length $r\lfloor n/r\rfloor>n-r$. Starting at the first reference boundary inside loses less than one, so $n-6$ full unit cells fit. For a marked word, take the reference bin containing the point. From its left end back to the actual word start there is more than $i-r-1\ge i-6$ time, and from its right end to the actual word end there is more than $j-r-1\ge j-6$. Thus the whole fast occurrence fits and its other bins are empty.

Only the marked bin of a **first hit** needs a multiplicity check; we do not demand simplicity of all bins up to the hit. Conditional on the entire stream of empty/nonempty indicators on the grid in question, the first hit and its marked index are fixed, and the count there has the Poisson law conditioned on being positive. This follows from independence across bins (or condition on each finite first-hit history separately). If the Poisson mean is $x<1$, the chance of a multiple given nonempty is at most $x/[2(1-x)]$: the unconditional chance is at most $\mathbb E[K(K-1)]/2=x^2/2$, whereas the chance of exactly one is $xe^{-x}\ge x(1-x)$. For the slow reference hit we have $x=\lambda_0\le1/9999$, giving failure probability below $51/10^6$; for the actual opponent's first hit $x=r\lambda_0\le5/9999$, giving below $260/10^6$. There is no failure probability for a pure run. These are unconditional bounds; no independence from the comparison event is needed.

For each directed comparison take the slow reference word of the proposed winner and the fast reference word of its opponent. If slow finishes **strictly before** fast, then, off the two failure events just described, the actual winner finishes strictly first: its first hit is at most the slow time, and the fast time is at most the opponent's actual first hit. The following are lower bounds for the reference strict-win probabilities, in millionths, rounded down after the error deduction in the certificate below:

| template edge | reference strict-win lower bound | upper allowance for failure |
|---|---:|---:|
| run to $(7800,400)$ | 500339 | 260 |
| $(7800,400)$ to $(3800,3600)$ | 500627 | 311 |
| $(3800,3600)$ to run | 500426 | 51 |

Subtracting the allowances still leaves more than half in each row. In particular the actual scores with random ties give a strict cycle. The grid construction is a coupling for proof only: the players still observe ordinary independent i.i.d. tosses, not point counts.

## Exact finite probability certificate for the long words

We give the details because solving a joint chain for words of length over ten thousand is unnecessary. Here $N=10000$ on the reference grid or $100$ for the isolated bias check, $u=1-1/N$, $v=1/N$, and $L=30N$. Let $f_t=\Pr(\tau=t)$ and $S_t=1-\sum_{a\le t}f_a$; set $f_t=0$ before the word length $m$.

* For a pure run, $f_m=u^m$, and for $t>m$, $f_t=v u^m S_{t-1-m}$. Indeed the first run must then be preceded by a tail, with no earlier hit before that tail, and these separate pieces are independent.
* For $(i,j)$ put $h=i+j$, $m=h+1$, $k=\min(i,j)$, $c=v u^h$. Its proper borders have lengths precisely $1,\ldots,k$: a proper border containing the unique tail would shift it to a different position. Conditioning a copy ending at $t\ge m$ on the first hit (as in the generating-function derivation) gives
\[
 f_t=c S_{t-m}-E_t,\qquad E_t=\sum_{b=1}^k v u^{h-b} f_{t-m+b}.
\]
Sliding this sum forward by one gives $E_t=u E_{t-1}+v u^{h-k} f_{t-m+k}-c f_{t-m}$, starting with $E_{m-1}=0$. The largest needed $f$ index is strictly less than $t$.

`prefix_law` computes scaled integers on the mesh $1/G$, $G=2^{256}$. Here hats denote these integers divided by $G$. Coefficients $u^m,vu^m,c,vu^{h-k}$ when used are rounded down to this mesh by integer division of their exact powers. In the sliding-sum update $u$ is exact and the whole right side using the rounded coefficients and mesh values is rounded down once. In a probability update the scaled product with $\widehat S$ is rounded down. $\widehat S$ itself is obtained by exact subtractions. The program checks nonnegative probabilities and survivals with $\widehat S_0=1$; thus $0\le\widehat f_t,\widehat S_t\le1$.

Here is an explicit error bound. Compare the computed sliding sum first with the **exact window on the computed** $\widehat f$. Both start at zero; at each update the discrepancy is multiplied by $u$ and increases in absolute value by at most $3/G$ (two coefficients and the final rounding). The discrepancy through time $L$ is at most $3L/G$. Hence $\widehat f_t$ satisfies the defining window equation on the computed inputs with residual at most $\rho=(3L+2)/G$, counting also the coefficient and product errors on $c\widehat S_{t-m}$. The pure-run equation has residual at most $2/G$ including its initialization. Let $D_t=\sum_{a\le t}|\widehat f_a-f_a|$, so the survival error is bounded by $D_t$. All coefficients of previous $f$ in the window are at most $1/N$ and their indices are distinct; the coefficient of the survival is also at most $1/N$. Thus $D_t\le(1+2/N)D_{t-1}+\rho$, from $D_0=0$, for either type (including the pure-run initialization). In particular
\[
 D_L\le L\rho(1+2/N)^L\le L\rho\,3^{60}.
\]
Indeed $(1+2/N)^{N/2}\le\sum_{j\ge0}1/j!\le3$ by binomial expansion and $j!\ge2^{j-1}$ for $j\ge1$. Both $N$ are even.

For independent words $U,V$, the strict-win contribution from $\tau_U\le L$ is $\sum_{t=1}^L f^U_t S^V_t$; for a random tie add $f^V_t/2$ to the survival factor. The omitted contribution is nonnegative. The mesh survival factor (also with the half-tie) lies in $[0,1]$, and its error is at most $D_L$ since it subtracts first-hit masses up to $t$ with weights in $[0,1]$. Expanding the difference of products and using $\sum f^U_t\le1$ bounds the total score error by $2L\rho\,3^{60}<10^{-10}$, an integer inequality checked for both choices of $N$. `finite_score` sums the mesh products exactly. `long_cycles` subtracts $10^{-10}$, tests the three random-tie lower bounds for $N=100$, and for $N=10000$ tests the strict bounds against $1/2$ plus the indicated allowances. No simulation, asymptotic race approximation, or numerical logarithm is used in the proof.

This leaves biases outside the certified sets (in particular arbitrarily near fairness) unresolved in general. Neither the failure of the short search at $99/100$ nor the growth of the lengths in our endpoint construction rules out other, shorter witnesses.

## How much length does a cycle containing a head run need?

For $p>1/2$, the order $1/(1-p)$ in our construction is necessary **within the subclass containing a pure head run**. Two pure head runs cannot belong to a strict cycle: on a common stream the shorter one's hit is no later, so against an independent third player its score is at least as high (the score kernel is nonincreasing in one's hit time). It also cannot lose to the longer, by comparison with an independent copy of the longer. These two inequalities forbid both cyclic orientations. Thus in a cycle containing $H^n$ it must lose to a word containing $T$. The hit time of that opponent is at least its first tail time on the same stream, so necessarily $W(H^n,T)<1/2$.

Condition on the run time $k$; twice its score against $T$ is then $p^{k-1}+p^k$. From the border formula for $H^n$, multiplying numerator and denominator by $1-pz$ and summing the geometric progression gives
\[
 F_{H^n}(z)=\frac{(pz)^n(1-pz)}{1-z+(1-p)p^n z^{n+1}}.
\]
Consequently $2W(H^n,T)=(1+p)F_{H^n}(p)/p$, and the strict loss is equivalent to $(1+2p)p^{2n}<p$. (The checker cross-checks the resulting margin against the determinant for lengths one through nine at three rational biases.) In particular
\[
 n>\frac{\log((1+2p)/p)}{-2\log p}>\frac{p\log 3}{2(1-p)}.
\]
The last inequality uses $(1+2p)/p>3$ and the logarithm bound above. Together with the template upper bound, this pins down the growth order of the restricted minimum as $p$ tends to one; complementing gives the version for pure tail runs near zero. It is not a lower bound of this order for the unrestricted minimum.

## Addendum: interval certificates for additional common-bias cycles

This addendum concerns the same independent-stream, random-tie race convention as the preceding sections. It extends the existence results, not the minimality claims. All endpoints in the tables below are rational numbers denoted by finite decimals. The accompanying Python certificate uses integer arithmetic and exact rational arithmetic; the C++ candidate searches are not certificates.

### New 37-letter witness

In winning order, take
\[
 A=H^{37},\qquad B=HTH^{22},\qquad C=H^9TH^{12}.
\]
The independent prefix-automaton computation described below reproduces the following lower bounds on the entire closed interval $[0.969998,0.970002]$, using $L=1500$ and $G=2^{96}$.

| Edge | Downward-rounded lower bound |
|---|---:|
| $A\to B$ | 0.500356002 |
| $B\to C$ | 0.501629462 |
| $C\to A$ | 0.501822848 |

The same words satisfy all three strict inequalities on the larger closed interval
\[
 J=[0.969959755,0.970165452].
\]
The certified lower bounds on $J$, from fourteen subintervals, are respectively 0.500000000840, 0.501814560001 and 0.500000000584. At $p=0.969959754$ the reverse edge $B\to A$ has score at least 0.500000011866; at $p=0.970165453$ the reverse edge $A\to C$ has score at least 0.500000005528. Thus the component of the strict-cycle set containing $J$ has left and right boundaries enclosed in intervals of width $10^{-9}$. This is not an assertion that the triple has no other disconnected cycle windows.

### Direct interval computation with prefix states

Write $f_U(t)=\Pr_p(\tau_U=t)$ and $S_U(t)=\Pr_p(\tau_U>t)$. For a fixed word use the longest-prefix-suffix automaton, with one absorbing state for a complete hit. On a closed bias interval $[a,b]\subset(0,1)$, start with integer mass $G$ at the empty-prefix state and zero elsewhere. For each transient state of integer mass $x$, send $\lfloor ax\rfloor$ to its head successor and $\lfloor(1-b)x\rfloor$ to its tail successor. Add incoming contributions, then remove the mass at the absorbing state. Let $F_U(t)$ denote the removed mass and $Z_U(t)$ the sum of remaining masses. They satisfy
\[
 0\le F_U(t)/G\le f_U(t),\qquad
 0\le Z_U(t)/G\le S_U(t)
\]
simultaneously for every $p\in[a,b]$, by induction on rounds: each transition has nonnegative coefficient at least the one used in the integer update. Importantly, the survivor lower bound is the sum of transient masses, **not** one minus the sum of lower hit masses.

Independence and the random-tie convention give
\[
 W(U,V)=\sum_{t\ge1} f_U(t)\bigl(S_V(t)+f_V(t)/2\bigr).
\]
Both factors are nonnegative. Thus
\[
 W(U,V)\ge
 \frac{\sum_{t=1}^{L} F_U(t)(2Z_V(t)+F_V(t))}{2G^2}.
\]
The omitted contribution is nonnegative, and all rounding is downward. Strict superiority is checked by comparing the integer numerator directly with $G^2$. In the 37-letter reproduction, the three unreduced numerators, in cyclic order, are

```text
6281571062042482036397546492195775398981254440100514011783
6297558333397081943584164744929260239647684210571442709040
6299986144905394185737492002590410700065371434355769824547
```

### A curvature bound for an entire bias interval

Here is a different, useful interval test. Fix $U,V$, and let $T_L=\min(\tau_U,\tau_V,L)$. Stop the two independent streams after $T_L$ rounds. Let the reward $Y$ equal one for a win by $U$ by round $L$, one half for a tie by $L$, and zero otherwise (including neither word completing by $L$). Then $W_L(p)=\mathbb E_pY\uparrow W(p)$. The stopped history records both tosses of each executed round. If its head and tail counts are $h,t$, its probability is $p^h(1-p)^t$, so with
\[
 X=h/p-t/(1-p),\qquad Z=h/p^2+t/(1-p)^2
\]
we have the finite-polynomial identity
\[
 W_L''(p)=\mathbb E_p[Y(X^2-Z)].
\]
The score increment for each toss has conditional mean zero and conditional second moment $1/[p(1-p)]$. The two tosses of each round are independent conditional on all earlier rounds. The event of executing a round depends only on those earlier rounds. Expanding the square and discarding cross terms by conditional expectation therefore gives
\[
 \mathbb E_pX^2=\frac{2\mathbb E_pT_L}{p(1-p)}
 =\mathbb E_pZ.
\]
Since $0\le Y\le1$, both $\mathbb E_p(YX^2)$ and $\mathbb E_p(YZ)$ lie between zero and this common second-moment bound. Consequently
\[
 |W_L''(p)|\le \frac{2\mathbb E_p T_L}{p(1-p)}
 \le\frac{2\min(\mu_U(p),\mu_V(p))}{p(1-p)}.
\]

For a word $U$, define the rational uniform mean bound
\[
 M_U(a,b)=\sum_{k\text{ a nonempty border of }U}
 a^{-h_k}(1-b)^{-(k-h_k)},
\]
where $h_k$ counts heads in the length-$k$ prefix. The mean formula in the earlier sections gives $\mu_U(p)\le M_U(a,b)$ on the interval. Hence $|W_L''|\le K$ there, uniformly in $L$, where
\[
 K=\frac{2\min(M_U(a,b),M_V(a,b))}{a(1-b)}.
\]
For any twice differentiable function with $|f''|\le K$, the chord joining its values at $a,b$ differs from $f(x)$ by at most $K(x-a)(b-x)/2$; this follows by applying convexity/concavity to $f(x)\pm Kx^2/2$. In particular its minimum on the interval is at least $\min(f(a),f(b))-K(b-a)^2/8$. Letting $L\to\infty$ pointwise establishes the same lower bound for the infinite race score without requiring differentiability of the infinite sum.

Thus if rational numbers $\ell_a,\ell_b$ are rigorous point lower bounds for $W(U,V)$, then throughout $[a,b]$,
\[
 W(U,V)\ge \min(\ell_a,\ell_b)-
 \frac{\min(M_U(a,b),M_V(a,b))(b-a)^2}{4a(1-b)}.
\]
The checker applies the test to the three directed edges simultaneously and bisects any inconclusive cell, up to a declared depth of 20. A cell is accepted only when all three rational lower bounds are strictly greater than one half. A failure to certify is not an exclusion result. The final interval bound is the minimum of accepted cell bounds. The endpoints do not need to use the same truncation length.

### Computing rigorous point bounds

For short arbitrary words the checker independently implements the integer determinant formula already proved in the earlier sections: with $p=a/d$, $M=dQ$, $K=d^{2m}D_U(Q)$ and $y=d^{2m}cQ^{m-1}(I+Q)\mathbf1$, Cramer's rule gives $W=\det K_{0\gets y}/(2\det K)$. The positivity of $\det K$ and the validity of the substitution were established above. The separate implementation constructs all matrix powers by automaton transitions and computes the two determinants by integer Bareiss elimination, checking every exact division. When useful it computes the reverse score and subtracts from one.

For a pure head run or a word with exactly one tail, a faster linear-time calculation uses the finite PMF recurrences from the preceding long-word certificate. For clarity, write $q=1-p$, $H^h$ for a pure run, or $H^iTH^j$ with $h=i+j,m=h+1,k=\min(i,j)$. For the run, $f_h=p^h$, $f_t=qp^hS_{t-1-h}$ for $t>h$. For the marked word,
\[
 c=qp^h,\quad v=qp^{h-k},\quad
 E_t=pE_{t-1}+v f_{t-m+k}-c f_{t-m},\quad
 f_t=cS_{t-m}-E_t.
\]
The proper borders are exactly the pure head runs of lengths 1 through $k$; these equations follow from conditioning on the first occurrence and sliding the resulting border sum. They also apply to $k=0$, when the window sum vanishes.

The implementation uses $R=2^{384}$, exact rational $p$, and floors coefficients and mesh updates. It maintains the survivor by exact mesh subtraction, checks all computed PMFs and survivors lie between zero and one, and does **not** assume the signed sliding-window recurrence preserves one-sided error. Let $\widehat f,\widehat S,\widehat E$ be the mesh quantities. The difference between the computed window and the exact window evaluated on $\widehat f$ has absolute value at most $3L/R$: the recurrence multiplies the difference by $p$ and introduces at most three mesh units per update (two coefficient roundings and the final rounding). The first-hit equation therefore has residual at most $\rho=(3L+2)/R$; the pure-run update satisfies the same bound. Let $D_t=\sum_{j\le t}|\widehat f_j-f_j|$. Both the survival error and the sum of previous PMF absolute errors over distinct border indices are at most $D_{t-1}$. All window and survival coefficients are at most $q$; more tightly they are at most $v$ for a marked word and $qp^h$ for a run. Therefore, with $s=q$ or the tighter bound respectively,
\[
 D_t\le(1+2s)D_{t-1}+\rho,\qquad
 D_L\le L\rho\,3^{\lceil2sL\rceil},
\]
using $1+x\le e^x$ and $e<3$. The score kernel error at any time is at most the opponent's $D_L$. Expanding the difference of products in the finite score, using survivor factors in $[0,1]$ and total computed and true PMF masses at most one, gives error at most $D_L^U+D_L^V$. Subtract that rational error from the computed finite score. The tail omitted after the horizon is nonnegative, so this is an infinite-score lower bound. The proof does not require a tail estimate. For ordinary long runs and one-tail patterns the point horizon is $\max(\max |U|,\lceil24/q\rceil)$; for higher-mean candidates a larger horizon based on the smaller race mean and the tighter coefficient error bound is used. Every point and interval acceptance depends on the computed rational inequality, not on the heuristic choice of horizon.

### Certified coverage and search scope

The accompanying `intervals/certified_intervals.csv` is a finite certificate, with 436 distinct rows. A row encodes its words by `R:n` = $H^n$, `S:i:j` = $H^iTH^j$, or an explicit word, and records rational endpoints, three downward-rounded score bounds, and the number of accepted subintervals. Each row proves every bias in its entire closed interval, including its endpoints. The union of the rows on $p>1/2$ has 184 connected components and length 0.076241589. Reflecting all words (interchanging heads and tails) proves the mirror union for $p<1/2$.

The longest connected component is
\[
 [0.965735315,0.985186437],
\]
of width 0.019451122, covered by 136 overlapping or touching rows in the separate greedy cover `intervals/longest_cover.csv`. Different words may be needed at different biases. There is also a row
\[
 [0.999497565,0.999502363]
\]
with words $H^{2283},\ TH^{1462},\ H^{624}TH^{681}$. It overlaps the earlier endpoint theorem, since $(9999/10000)^5$ lies strictly between its two endpoints. Together they prove existence throughout $[0.999497565,1)$ and its reflection, a small strict enlargement of the endpoint band.

For examples away from the earlier PSOK intervals and the Appendix E-C short-pattern census, the table gives the following certificates (cyclic order as displayed).

| Interval | A | B | C |
|---|---|---|---|
| [0.715981417, 0.716109827] | $TH^{10}$ | THTHT | HTHHHTHH |
| [0.725964144, 0.726018195] | $HTH^9$ | THTTH | HHTTHHHH |
| [0.763420780, 0.763945284] | $H^3TH^5$ | THHTH | $H^9$ |
| [0.805835933, 0.807072493] | $TH^9$ | HTTH | $H^{10}$ |
| [0.917872355, 0.918082160] | $H^{32}$ | $H^7TH^{23}$ | HTTHH |
| [0.969959755, 0.970165452] | $H^{37}$ | $HTH^{22}$ | $H^9TH^{12}$ |

The original paper (Riis and Paterson, arXiv:2601.16580v2, Appendix E-C) already gives 16 windows for maximum length at most eight. Nine rows in the new ledger have maximum length at most eight and are rediscoveries, not new families. The overlap with the old length-nine PSOK window at 0.7995 is also not claimed as new. For descriptive comparison, subtracting the earlier PSOK bands and the published Appendix E-C decimal windows padded outward by 0.00002 from this union leaves width 0.066772838990 on the upper half. This last quantity is a conservative bookkeeping comparison to the printed windows, not a claim about all literature or an additional proof obligation for the existence certificates.

Search was deliberately heuristic: (i) one representative per border/count profile for words of length up to 12, on a grid of 890 biases from 0.5005 through 0.9450, with a mean-ratio filter of 1.5 and a cap of $10^8$ on the mean; (ii) run/one-tail candidates with several grids at larger biases and targeted gap filling, binary-searching the one-tail size for fixed border length; (iii) mixed patterns containing a run, a one-tail word and a third word of length up to seven with at least two tails, searched at 91 biases from 0.845 through 0.935. The C++ searches use floating-point scores and discard many candidates: no negative search result is a nonexistence certificate. Exact verification of a positive interval is independent of search ordering and numerical error. The heuristic raw logs and target lists are supplied to permit reproduction without repeating exploration. The result leaves substantial gaps, especially near fairness; no new lower bound for $M(p)$ is asserted.

### Reproduction

The certificate files are in [intervals/](intervals/). Run from that folder with Python 3.12 (standard library only):

```text
py -3.12 verify_psok099.py
py -3.12 make_results.py --verify certified_intervals.csv --jobs 8
py -3.12 crosscheck.py
py -3.12 merge_results.py certified_intervals.csv
```

The first command reproduces the 96-bit certificate and certifies the expanded interval and its two exterior reverse edges. The second checks every ledger row by exact rational arithmetic; `--jobs 1` is sufficient and uses less memory. The third compares independent prefix-chain score brackets against the exact border/determinant calculation on selected edges. The fourth rebuilds the union, the greedy cover and `coverage_summary.txt` from the ledger itself, without floating-point arithmetic. The outputs are saved as `results/intervals_*.txt`. The supplied C++ programs (`search_*.cpp`), search logs (`search_logs/`) and per-search certified tables (`cert_parts/`) are optional for the exact proof; the full certificate ledger is sufficient. The result does not rely on decimal approximations to prove any edge.

`intervals/float_crosscheck.py` is a separate floating-point cross-check, written apart from the certificate code (it needs numpy). It solves the joint absorbing chain of the two prefix automata for the 37-letter witness, recomputes every ledger row at five points by propagating the two waiting-time laws, and recomputes the union, the greedy cover and the comparison with the Appendix E-C windows. All values agree with the certificate; this is a consistency check, not part of the proof.
