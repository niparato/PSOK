# Strict cycles for all sufficiently extreme biases

Source: Soren Riis and Mike Paterson, Coin flipping and waiting times paradoxes: Why fair coins are exceptional, arXiv:2601.16580v2, 2026. https://arxiv.org/abs/2601.16580

Riis and Paterson, §VII, “Brief Outlook” (the supplied source text, lines 1245–1251; spacing and mathematical typesetting restored):

> **Open Question 44 (Cycles under a common non-fair bias).** For a non-fair binary source, must there always be finite patterns $A, B, C$ forming a non-transitive random-tie cycle on independent streams? If so, how does the least possible value of $\max\{|A|, |B|, |C|\}$ depend on the bias? Our examples and exact short-pattern census answer this only on particular bias intervals.

**Result (partial).** Writing $q=\min(p,1-p)$ and $M(p)$ for the least maximum length (infinity if no cycle exists), we prove $M(p)\le 12221/(9999q)$ whenever $0<q\le 1-(9999/10000)^5$, and $10\le M(p)\le120$ at $q=1/100$; we retain the previous result $M(p)=9$ on $I=[7994/10000,7996/10000]$ and $1-I$.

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
