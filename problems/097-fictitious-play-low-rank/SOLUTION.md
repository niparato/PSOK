# The dimension question: rank bounds and a sharp binary case

Source: Jacob Abernethy, John Lazarsfeld and Andre Wibisono, Arbitrarily Slow Polynomial Convergence of Fictitious Play, arXiv:2610.08768v2, 2026. https://arxiv.org/abs/2610.08768

**Source.** Abernethy, Lazarsfeld and Wibisono, §1.2, **Open questions**, first question (unnumbered). With the spacing and superscripts restored, the passage reads:

> Open questions. Our lower bound construction leaves open two natural questions. First, what is the optimal dependence on dimension of the worst-case convergence rate under fixed tie-breaking? In particular, can a family of $n\times n$ games exhibit the slower rate of $t^{-\Theta(1/n)}$? Such a construction would match, up to constant factors in the exponent, both the lower bound under adversarial tie-breaking of Daskalakis and Pan (2014) and the general upper bound of Robinson (1951).

The supplied question summary identifies the question correctly, but its dimension comparison omits Remark 1.4: for $k\ge3$ the paper also states an action count of $(k+1)^2-9$, still quadratic. I checked the rate and action-count statements in §1.2, the construction and main and one-step theorem sections (§§2–7), and what the appendices establish (A: constants; B: example matrices; C: simulations; D: methodology). The lift adds $2k+3$ actions at step $k\to k+1$; there is neither a linear-size lift nor an upper bound ruling one out later in the paper. The positive diagonal and generalized RPS results cited in §1.3 are not a general dimension bound.

**Result (partial).** For binary games of mixed-difference rank at most two and fixed priorities, $t g_t^2\le5$ at every positive time and $\lim_{t\to\infty}t g_t^2\le9/4$, with both constants attained; the unrestricted dimension question remains open.

**Earlier general bound.** For every fixed real $m\times n$ matrix, under **any** best-response ties, $g_t\le C(A)t^{-1/(r+1)}$, where $r$ is the rank of the matrix of mixed payoff differences; in particular the exponent is at least $1/\min(m,n)$, but a fixed-priority lower family attaining order $1/n$ in the exponent remains open.

**Previous special cases retained.** With payoffs in $[-1,1]$, the worst-case fixed-priority gap in rank-one $n\times n$ games is between $1/(2\sqrt t)$ and $30/\sqrt t$ for every $n\ge2$, $t\ge1$, independently of dimension; the same bounds hold for skew-symmetric games of rank at most two with a common priority, for $n\ge4$.

### Definitions and reduction target

Start with zero row and column counts $x_0,y_0$. From counts at time $t$, choose $i$ maximizing $(Ay_t)_i$ and $j$ minimizing $(A^Tx_t)_j$, *before* incrementing $x_{t,i}$ and $y_{t,j}$ by one to obtain the next counts. A fixed priority is a total order used to select the first optimizer, also on the first round. The gap of the empirical strategies $x_t/t,y_t/t$ is
\[
 g_t=\big(\max_i(Ay_t)_i-\min_j(A^Tx_t)_j\big)/t.
\]
For the previous uniform bounds, worst case means the supremum over the indicated class of matrices and allowed fixed orders. The new general bound concerns a game-dependent constant, as appropriate for the paper's asymptotic exponents; it need not be uniform over normalized matrices. Normalization is just to compare constants: positive scaling scales the gap and preserves all decisions.

### Exact search first

Using the two count updates above, I searched every labeled ternary ($-1,0,1$) $2\times2$ matrix, not just outer products, and every binary ($0,1$) $3\times3$ matrix, through $t=256$. List order suffices since rows and columns may be separately relabeled. To compare the unnormalized gap $t g_t$ with $\sqrt t$, I maximized their squared ratio $t g_t^2$ over the matrices and positive times. The maxima were respectively $8$ and $4$. Witnesses (rows separated by semicolons) are $(-1,-1;1,-1)$ at time 2 and $(0,0,0;1,0,0;1,1,0)$ at time 4. The search gave no asymptotic counterexample: a finite maximum does not establish a decay exponent, let alone settle an existence question about an infinite family.

### A gain estimate for a finite skew matrix

Let $B$ be a real skew-symmetric matrix on a nonempty finite index set $I$. Start from **arbitrary** scores $b_i$. In one step select any maximum-score index $i$ and add column $i$ of $B$ to the scores. Denote the height (maximum score) by $H$. Put $M=\max_{ij}|B_{ij}|$. Each step changes every score by at most $M$ in absolute value and the selected score by zero, so $0\le\Delta H\le M$.

On $E=\{x\in\mathbb R^I:\sum_i x_i=0\}$ consider the alternating bilinear form $x^T B y$. Write $2r$ for its rank. **Gain lemma:** for every integer $T\ge1$, the increase in $H$ in $T$ steps is at most
\[
 C_B T^{\alpha_r},\qquad \alpha_r=r/(r+1). \tag{G}
\]
The constant is independent of $b$, a fact needed even for the zero-start application. We give recursive choices of all constants below.

**Geometry.** Factor $E$ by the kernel of the restricted form, obtaining a vector space $P$ with a nondegenerate alternating form $\omega$ of dimension $2r$. The dimension is even: for any nonzero vector there is a partner pairing nontrivially with it, their span is a nondegenerate plane, and splitting off its orthogonal complement iterates to dimension zero. Fix a reference $o\in I$. Put $p_i=(e_i-e_o)\bmod\ker$ and $a_i=B_{io}$. The $p_i$ affinely span $P$ (their differences generate it), and expansion gives
\[
 B_{ij}=\omega(p_i,p_j)+a_i-a_j. \tag{6}
\]
Write $w_i=(p_i,a_i)$. Call the list a *graph* if $a_i$ is a single affine function of $p_i$ on the list. Its lifted affine span then has dimension $2r$; otherwise it has dimension $2r+1$, since projection onto $P$ is surjective on differences and has at most a one-dimensional kernel. Score increments over an interval of length $h$ are
\[
 d_i=\omega(p_i,S)+h a_i-F,\quad S=\sum_{\rm plays}p_j,\quad F=\sum_{\rm plays}a_j. \tag{7}
\]
They average to zero with weights the play counts (the count vector $z$ satisfies $z^T Bz=0$).

For a nonempty sublist $J$, its restricted rank $2r_J$ is the rank of $\omega$ on the span of $p_i-p_j$, $i,j\in J$: the difference space of $J$ maps onto that span, and pulling back along a surjection preserves rank, by extending a basis of the kernel by preimages of a basis. Thus if the $p_i$ in $J$ fail to span $P$ affinely then $r_J\le r-1$, by evenness. If they span $P$ but the $w_i$ in $J$ do not span $P\times\mathbb R$ affinely, the lift on $J$ is a graph (projection is an isomorphism on its difference span). In that case $r_J=r$ and the intrinsic representation (6) of $B_{JJ}$ is also a graph: with reference $j_0\in J$ it uses the translated points $p_i-p_{j_0}$ up to a linear isomorphism and heights $B_{i j_0}=a_i-a_{j_0}+\omega(p_i,p_{j_0})$, still affine in those points.

We will restrict a run to the set $J$ of indices selected during a block of $h\ge1$ steps. Its decisions remain maxima on $J$ from the actual starting scores there. Its starting height agrees with the global one; at the end the global height can be at most $M$ higher than the restricted one: just before the last update a selected index is at the global maximum and keeps its score. Consequently a bound (G) for $J$ gives block gain at most $M+C_{B_{JJ}} h^{\alpha_{r_J}}$.

**Induction, rank zero.** For $r=0$, (6) is $B_{ij}=a_i-a_j$. If $i,j$ are successive leaders, the gain in the step playing $i$ is at most $B_{ji}=a_j-a_i$ by optimality of $i$ at the start. Include any optimizer at the terminal time and telescope to get (G) with $C_B=M$.

For $r\ge1$, assume (G) at all smaller ranks. Prove it first for all graphs of rank $2r$, then for all non-graphs of that rank. Empty maxima of nonnegative constants below are taken as zero.

**Graph case: charging repeated bases.** Let $N$ count the affine bases from the list of $p_i$ (each is an affinely independent spanning sublist). For each such basis $D$ write every $p_i$ in affine coordinates $\lambda_{ij}$, $j\in D$, so $\sum_j\lambda_{ij}=1$. Let $K$ be the maximum of $\sum_j|\lambda_{ij}|$ over all $D,i$. Both numbers are finite. Divide the $T$ steps into blocks of length $L=\lceil T^{\alpha_r}\rceil$ except possibly a shorter last block. Label each block whose selected points span $P$ affinely by any contained basis. Every member of its label was selected within $L$ steps of the block start and thus had score in $[H-ML,H]$ at the start: its score can rise by at most $ML$ before selection and the height cannot decrease.

Suppose block starts $u\le v$ have the same label $D$. The score difference between any two members of $D$ is in $[-ML,ML]$ at each of these starts. Hence their *increments* from $u$ to $v$ differ by at most $2ML$. By (7) and the graph property the increments $d_i$ are values of one affine function of $p_i$, regardless of the starting scores. For a fixed $j_0\in D$,
\[
 |d_i-d_{j_0}|=\left|\sum_{j\in D}\lambda_{ij}(d_j-d_{j_0})\right|\le 2MLK.
\]
If $v>u$, zero count-weighted mean of the increments now implies $|d_{j_0}|\le2MLK$; if $v=u$ all increments vanish. Thus $H(v)-H(u)\le\max_i d_i\le4MLK$. Including the block at $v$ costs at most a further $ML$.

Scan left to right: at a labeled block skip through the last block of its label (inclusive), charging at most $(4K+1)ML$. This charge occurs at most $N$ times since each skip exhausts its label. At an unlabeled block not skipped, use the restricted estimate with $r_J\le r-1$. Write $U=M+\max_{J:r_J<r} C_{B_{JJ}}$ over nonempty $J$. Each such block costs at most $U L^{1-1/r}$. There are at most $\lceil T/L\rceil\le2T/L$ blocks since $1\le L\le T$. Using $T^{\alpha_r}\le L\le2T^{\alpha_r}$ gives (G) with
\[
 C_B=2N(4K+1)M+2U,
\]
since $T/L^{1/r}\le T^{\alpha_r}$. The initial biases need not themselves be affine.

**Non-graph case: locating full-span blocks in time.** Here failure of the graph property costs *no additional exponent*. Let $\mathcal D$ consist of the affine bases from the lifted points $w_i$ in $P\times\mathbb R$. For each $D\in\mathcal D$ there are unique weights supported on $D$ satisfying
\[
 \sum_i\eta_i=0,\qquad \sum_i\eta_i p_i=0,\qquad \sum_i\eta_i a_i=1:
\]
the differences from any base point of $D$ form a basis and we expand the vertical unit vector in it. Put $\tau_D=-\sum_i\eta_i b_i$. By (7) the weighted score at time $u$ from this start is exactly $u-\tau_D$. If every member of $D$ is selected in a block starting at $u$ of length $h$, all their scores at $u$ differ from $H(u)$ by at most $Mh$. Since the weights sum to zero,
\[
 |u-\tau_D|\le Mh\sum_i|\eta_i|. \tag{8}
\]
In particular, on a grid of starts spaced by $h$, at most $2\lceil M\sum_i|\eta_i|\rceil+1$ of these blocks can use $D$. Let $Q$ be the sum of these integer bounds over $\mathcal D$. It is independent of the biases, even though the centers $\tau_D$ are not.

Continue the run if necessary up to the least power of two $T'\ge T$, so $T'<2T$ and it suffices by monotonicity to bound the gain through $T'$. Bisect a block whenever its selected $w_i$ affinely span $P\times\mathbb R$. Such a block contains a basis and cannot be a singleton step. By (8) at most $Q$ blocks at any one length are bisected. There are at most $2Q+1$ terminal blocks at each length (the root, or children of bisected blocks). In a terminal block the selected set has smaller restricted rank or is a graph of the present rank, by the geometric observations above. Put $U'=M+\max C_{B_{JJ}}$ over these two kinds of nonempty sublists. All these constants have already been defined. Terminal gain is at most $U'h^{\alpha_r}$ by restriction. At length $h=T'/2^j$ sum this over all terminals and then over $j\ge0$. Since $\alpha_r\ge1/2$ and $2^{-1/2}\le3/4$, the geometric sum is at most $4$. This proves (G) with $C_B=8(2Q+1)U'$, using $(T')^{\alpha_r}\le2T^{\alpha_r}$. This completes the induction.

### Dimension and rank consequences

Apply (G) to the skew matrix on **joint actions**, $B_{(i,j),(k,l)}=A_{il}-A_{kj}$, with zero initial scores. The score of $(i,j)$ at time $t$ is $(Ay_t)_i-(A^Tx_t)_j$. Its maximizers are exactly all pairs of best responses in the original game, and playing such a pair updates the joint scores by its column of $B$. Thus $H_0=0$ and $H_t=t g_t$; no synchronization or fixed-priority assumption was used.

Explicitly set $C_{ij}=A_{ij}-A_{i1}-A_{1j}+A_{11}$ for $i>1,j>1$. On zero-sum joint vectors $x,y$ the form is $x_R^T A y_C-y_R^T A x_C$ where subscripts denote row and column marginals. The marginal map is onto the product of the two zero-sum spaces: joint differences $(i,1)-(1,1)$ and $(1,j)-(1,1)$ map to their separate basis differences. In those bases the induced matrix has diagonal blocks zero and off-diagonal blocks $C,-C^T$. Its rank is $2\operatorname{rank} C$ since the images in the two components are independent. Hence (G) yields
\[
 g_t\le C_B\,t^{-1/(1+\operatorname{rank} C)}. \tag{9}
\]
In particular $1+\operatorname{rank} C\le\min(m,n)$. This sharpens the paper's cited general exponent $1/(m+n-2)$ whenever $m+n-2>\min(m,n)$; it does not require changing the paper's lower bounds. For $2\times n$ games with $n\ge2$ it proves a square-root upper rate, attained in exponent by the padded matching-pennies example below (pad columns only). The same upper rate holds at mixed-difference rank one even if $A$ is not rank one up to a constant shift. The constant in (9) involves inverses of basis matrices, unlike the earlier uniform constant below.

For skew $A$ with a common priority, equal counts imply equal best-response sets and stay equal inductively. Apply (G) directly to $A$ with $H_t=t g_t/2$. Here $2r$ is the rank of $A$ on the zero-sum space, i.e. of the mixed-difference matrix $C$ in the difference basis. Thus the exponent is at least $1/(1+\lfloor(n-1)/2\rfloor)$. In particular a synchronized skew example of exact exponent $1/k$ requires restricted rank at least $2(k-1)$ and at least $2k-1$ actions: otherwise its lower and upper powers contradict one another as $t\to\infty$. More generally (9) requires mixed-difference rank at least $k-1$ for that rate with arbitrary priorities. These are linear *necessary*, not sufficient, action/rank requirements.

As a targeted search, five is therefore the first synchronized skew size not excluded for a cubic slowdown. Among **all** $3^{10}=59049$ labeled ternary skew matrices of that size with common list priority, the maximum height at $T=32768$ was $205$ (gap $410/T$), achieved by the strict upper triangle $(-1,-1,1,1,-1,-1,1,-1,-1,-1)$ in row order. This single-horizon statistic is not an exponent. For the exhaustive calculation the checker batches identical decisions: with current scores $s=Az$, leader $i$, height $H=s_i$, at offset $h$ of repeating $i$ the scores are exactly $s_j+hA_{ji}$. A nonpositive slope cannot beat the leader, and a positive slope is exactly one; the first winning offset for that challenger is $H-s_j+\mathbf 1_{j>i}$. Take the minimum over challengers and the remaining horizon (just the horizon if none), then update the counts. This checks the fixed order on ties, including offset zero. The checker also verifies the terminal scores from counts for every matrix and plays every individual round for the displayed witness.

For square games, (9) gives $O_A(t^{-1/n})$ even with adaptive ties, matching the exponent of the *adversarial*-tie identity example cited in the paper. That example does not provide a fixed order, and neither (G) nor (9) supplies the fixed-priority lower family asked for in §1.2.

### Binary games: an all-time finite classification (follow-up 2)

Here **binary** means that entries are in $\{0,1\}$, $H_t=t g_t$ for $t>0$, and $H_0=0$. Ties in this section must be broken by fixed total orders, from zero counts. There are two sharp constants for the class of binary games of mixed-difference rank at most two:
\[
 \max_{A,\,\mathrm{orders},\ t\ge1} t g_t^2=5,
 \qquad \max_{A,\,\mathrm{orders}}\lim_{t\to\infty}t g_t^2=9/4. \tag{10}
\]
In particular every indicated limit exists. This includes every binary $3\times n$ game; when there are three rows the only possible limits, over all widths and orders, are $0,1/2,16/27,8/9,32/27$. Two fixed payoff levels $a<b$ instead of $0,1$ just multiply the gap by $b-a$: adding a constant to all entries does not change either comparison or the gap. The rank result (9) alone allows exponent $1/3$ at rank two; (10) improves it to the optimal $1/2$ in this class, **not** at unrestricted real rank two. The rank here is that of the *mixed differences*, not the rank of $A$.

**Search before certification.** At $t=4096$ the maximum $H_t$ over all labeled ternary $3\times3$ matrices is 140 (two maximizers); over all binary $4\times4$ matrices it is 96 (four maximizers). These grids go beyond the earlier binary $3\times3$ and synchronized skew searches. Rows and columns are listed in their respective priority orders. The exhaustive search in `grid_round2` uses the count rule and exact maximal runs below, and independently replays the maximizers without batching. Neither statistic gives an asymptotic counterexample. The question concerns an infinite family, so even a single game lacking a square-root bound would not by itself suffice. We instead prove what an infinite continuation of a finite run pattern does by certifying its best-response inequalities as **polynomial identities and inequalities**. We give the finite computation for (10) in detail.

**Reduction to finitely many ordered matrices.** Discard all but the earliest copy of each identical row and column. Copies always tie, so this preserves every selected payoff profile and the gap. Deleting such a copy cannot make previously unequal opposite profiles equal. Sorting the remaining actions by their own priorities reduces the problem to list priority. Swapping the players and replacing $A$ by $1-A^T$ preserves binary entries, mixed rank, and gap: at time $t$ the new row scores are $t$ minus the old column scores and vice versa. Thus either side may be used as the smaller one. With at most three rows, pad to exactly three by lower-priority copies if necessary. There are just eight possible binary columns; we test **every ordered list without repetition** of lengths one through eight.

Suppose both sides still have at least four distinct profiles and the mixed rank is at most two. Fix a reference column $b$. Modulo the all-ones direction, the differences of the columns from $b$ span a space of dimension at most two: subtracting the first coordinate from every coordinate gives precisely the mixed differences with reference $b$ (changing reference does not change the difference span). Choose two other columns $c,d$ whose differences generate modulo ones, padding the choice with arbitrary distinct columns if the dimension is less than two. Every column belongs to
\[
 b+\operatorname{span}\{\mathbf1,c-b,d-b\}. \tag{11}
\]
Hence distinct rows are already distinct on $b,c,d$, and their restrictions form a subset $R$ of the three-bit cube. In particular there are at most eight rows. The following small span count bounds the number of possible distinct columns, which may then be taken in any order:

| Number of rows in the subset |4|5|6|7|8|
|---|---:|---:|---:|---:|---:|
| maximum number of binary vectors in (11) |6|4|4|3|3|

For reproducibility, for each subset $R$ of the stated size $m$, take its three coordinate columns as $b,c,d$ in lexicographic row order. Form the three-row matrix $L$ with rows $\mathbf1^T,(c-b)^T,(d-b)^T$. Sum $[\operatorname{rank}(L; (z-b)^T)=\operatorname{rank} L]$ over all binary $z$ of length $m$, where the semicolon appends a row; maximize over $R$. This is `binary_shapes`, using rational elimination, and changing row order just permutes all the vectors together. The table implies that when both sizes are at least four, up to the player swap only $4\times4$, $4\times5$, $4\times6$ need be considered. This avoids any hypothesis on how long transient plays or ties last.

**Certificate for a single game.** All scores and lengths in the computation are integers. At the start of a run write $u=Ay$, $v=A^Tx$ and let $i,j$ be the first maximum and first minimum respectively. While the same pair is repeated, $u_k$ has slope $A_{kj}$ and $v_l$ has slope $A_{il}$ per round. Thus for each row $k$ with $s=A_{kj}-A_{ij}>0$, the first winning offset against $i$ is $\lceil(u_i-u_k+[k>i])/s\rceil$. For each column $l$ with $s=A_{ij}-A_{il}>0$ it is $\lceil(v_l-v_j+[l>j])/s\rceil$. Nonpositive relative slopes cannot win. Take the minimum of the listed offsets, or infinity if the list is empty. The chosen pair wins at all integer offsets from zero up to but excluding that minimum. Throughout these decision times $H=u_i-v_j$ is constant because both terms have slope $A_{ij}$. Thus $H^2\le Kt$ at a run start implies it until the next run start, which is tested separately. An infinite run proves the bound forever and gives limiting squared ratio zero. These rules also apply to the ternary horizon search.

For each finite run in the prefix, increment $x_i,y_j$ by its length. The only other successful termination in `tail_certificate` requires the following checks. Take two successive lists of $p$ runs with identical ordered pairs, first lengths $h_l$, second lengths $h_l+d_l$, with $h_l\ge1,d_l\ge0$. Propose that cycle $k=0,1,\ldots$ uses lengths $h_l+k d_l$. This proposal alone proves nothing. Starting at the recorded count $x_*$ just before cycle zero, its predicted row count at cycle $k$ is
\[
 x(k)=x_*+kX+\binom{k}{2}U,
\]
where $X$ sums $h_l$ into the selected row coordinates and $U$ sums $d_l$ there. There is the identical formula for column counts with their selected coordinates. This is exactly summation over prior cycles, so the last update in one cycle gives the predicted start of the next. Within cycle $k$ add the preceding run lengths to obtain the counts at any run start. To get the counts at the last decision of that run add its length **minus one** in its two coordinates. Both endpoints therefore have counts polynomial of degree at most two in $k$.

For the proposed pair $i,j$ at *each* endpoint test every margin
\[
 u_i-u_a-[a<i],\qquad v_b-v_j-[b<j].
\]
Nonnegativity is exactly the priority condition. These margins are polynomials of degree at most two in $k$. To certify such a polynomial $P$ for all nonnegative integer $k$, the checker requires $P(0),P(1)-P(0),P(2)-2P(1)+P(0)$ all nonnegative: $P(k)$ is their linear combination with coefficients $1,k,\binom{k}{2}$. Both run endpoints passing suffices because for fixed $k$ every margin is affine in the within-run offset. It follows by induction over individual updates that the proposed tail, including every handoff, is *the* actual infinite trajectory.

At each run start also evaluate $H(k)=u_i-v_j$ and $t(k)=\sum_a x_a$. Require the second difference of $H$ to vanish, so $H$ is affine, and certify $K t(k)-H(k)^2\ge0$ by the same degree-two test. This enforces the desired bound on whole runs, not just at cycle boundaries. To obtain the limit, put $D=\sum_a U_a$ and $e=H(1)-H(0)$ for the current run. If $D>0$, then $t(k)$ has leading term $Dk^2/2$ at every run start, while the run length is at most $h_l+kd_l$. At every offset the time has the same quadratic leading term (squeezed between consecutive run endpoints), and $H$ is unchanged. Hence $H^2/t$ tends to $2e^2/D$ there. If $D=0$ the checker requires $e=0$, giving limit zero since elapsed time diverges. Require agreement of these limits for every run in the cycle: there are only finitely many, so this is the limit along **all** integer times. No assumed eventual periodicity theorem is used.

**Finite evaluation.** `tail_certificate` tests prefixes of at most 300 runs and looks at the last two lists of lengths $p=4,6,12,8,2,16,24,20,36,48$ whenever they exist. A failed proposal is never a certificate. `binary_all_time` evaluates the following finite loops; a missing certificate for *any* mixed-rank-at-most-two case fails the check.

* For the 109600 three-row lists above use $K=5$. All certify; collecting their limits gives exactly the five values stated above.
* For four rows and width four, test **all** $16^4=65536$ ordered matrices. Use $K=5$ at mixed rank at most two, $K=6$ otherwise. Repeated columns imply mixed rank at most two; for four distinct columns take the rational rank of the centered matrix (transposition or column sorting preserves it). For widths five and six enumerate every subset of that size of the sixteen columns; keep sets with four distinct rows and centered rank at most two, and run every ordering at $K=5$. This gives 2160 lists at each of these two widths. The largest certified limit over all the rank-at-most-two cases, including the three-row lists, is $9/4$.
* The constant 5 is attained at $t=5$ by the matrix with priority-ordered columns $(111,011,001,000)$ (strings denote columns from first row to last); the gap numerator is 5. The matrix with columns $(1100,0110,0011,1001)$ has mixed rank two and certified limit $9/4$. Together with the reductions these give both equalities in (10).
* As a further exclusion at rank **three**, all but 184 of the binary $4\times4$ labeled matrices certify for all time in the same loop. Every one of the 184 uncertified cases is, up to row and column permutations and the swap $A\mapsto 1-A^T$, the block diagonal matrix $\operatorname{diag}(1,J_3-I_3)$, where $J_3$ is all ones. The checker constructs the full orbit for this membership test; the priorities need not be preserved by these permutations. Thus outside this structural class $t g_t^2\le6$ for *all* fixed orders. Failure of our particular tail test inside the class is not a lower bound.

**Exact dimension dependence in this subclass.** If we restrict the two maxima in (10) to square binary games of mixed rank at most two, their values are:

| dimension $n$ | $1$ | $2$ | $3$ | every $n\ge4$ |
|---|---:|---:|---:|---:|
| all-time maximum of $t g_t^2$ |0|2|4|5|
| largest limit of $t g_t^2$ |0|$1/2$|$32/27$|$9/4$|

For $n=1,2,3$ the checker runs the certificate on every ordered square binary matrix at the indicated all-time constant and takes the largest certified limit. The strictly lower triangular matrix with ones below the diagonal attains the all-time constant at $t=\max(1,2n-2)$, checked from counts. For $n\ge4$ use (10) for the upper bounds; lower-priority copies pad each displayed witness to size $n$ without changing any gap or increasing mixed rank (duplicate rows or columns give duplicate differences with the reference fixed). Since at each fixed size there are finitely many matrices and orders, the largest limit is also the limit of the time-by-time worst squared ratio.

This eliminates a fixed-priority cubic slowdown throughout a nonplanar rank class with a two-level payoff alphabet. It does not eliminate higher binary ranks, other payoff alphabets at rank two, or the growing ranks allowed in the paper's first question.


### Uniform constants in the earlier planar cases

Write $[u,v]=u_1v_2-u_2v_1$. Both previous upper bounds follow from one fact about adding vectors in the plane. The important point is to bound the **total** score gain over a short interval, not the number of switches (which could depend on the number of actions).

### Planar estimate

Let $V$ be any nonempty finite set in the real plane, $S_0=0$, $H_s=\max_{v\in V}[v,S_s]$. Choose any maximizing $v_s$ and put $S_{s+1}=S_s+v_s$. Let $M=\max_{v,w\in V}|[v,w]|$. Then for every $t\ge1$,
\[
 0\le H_t\le 15 M\sqrt t. \tag{1}
\]
Indeed, $[v_s,S_{s+1}]=H_s$, while every score increases by at most $M$ per step. Thus $H_0=0$ and $0\le H_{s+1}-H_s\le M$. This proves (1) if $M=0$.

**Block estimate.** On any integer interval $[s,e]$ for which $u=v_s$ satisfies $[u,S_r]>0$ for *all* $s\le r\le e$, the gain is $H_e-H_s\le6M$. To see this, choose $w$ from $V$ up to sign so that $D=[u,w]=\max_{v\in V}|[u,v]|$. Then $D>0$, since $S_s$ is a sum of members of $V$ and $[u,S_s]>0$. In the basis $(u,w)$ write $S_r=p_r u+q_r w$, $v_r=a_r u+b_r w$. For any $v=a u+b w$ in $V$ one has $|a|=|[v,w]|/D\le M/D$ and $|b|=|[u,v]|/D\le1$. Also $q_r=[u,S_r]/D>0$. Maximization at time $r$ is therefore maximization of $a-\lambda_r b$ with $\lambda_r=p_r/q_r$. For $s\le r<e$,
\[
 \lambda_{r+1}-\lambda_r=\frac{a_r q_r-b_r p_r}{q_r q_{r+1}}
 =\frac{H_r}{Dq_r q_{r+1}}>0,
\]
since $H_r\ge[u,S_r]>0$.

Denote forward differences by $\Delta$. Optimality at the two consecutive parameters gives
\[
 \lambda_{r+1}\Delta b_r\le \Delta a_r\le \lambda_r\Delta b_r.
\]
Thus $\Delta b_r\le0$ and $\sum|\Delta b_r|\le2$ over the block. If $\lambda_{r+1}\le0$ then $\Delta a_r\ge0$; if $\lambda_r\ge0$ then $\Delta a_r\le0$. There is at most one step strictly straddling zero, and its increment, of either sign, can be attached to the increasing or decreasing part accordingly. Hence $a_r$ first does not decrease and then does not increase (either part may be empty), and $\sum|\Delta a_r|\le 4M/D$. Finally
\[
 H_{r+1}-H_r\le [v_{r+1},v_r]=[v_{r+1}-v_r,v_r]
 \le D\big(|\Delta a_r|+(M/D)|\Delta b_r|\big).
\]
The first inequality uses $[v_{r+1},S_r]\le H_r$. Summation gives the block estimate, with no strictness required in the choice among optimizers.

For (1) when $M>0$, take $L=\lceil\sqrt t\rceil$. If $H_t\le LM$ there is nothing further to bound. Otherwise let $s$ be the first time $H_s>LM$; $H_s\le(L+1)M$ by the one-step bound. Partition the remaining steps up to $t$ into at most $L$ consecutive blocks of length at most $L$, possible since $t\le L^2$. At the start $b$ of any such block the chosen vector has score $H_b>LM$ by monotonicity. Its score stays positive even at the block end because it loses at most $M$ per step. The block estimate gives $H_t\le(7L+1)M$, also valid in the case $H_t\le LM$. Now $L\le2\sqrt t$ and $1\le\sqrt t$, proving (1).

### Applications to fictitious play

1. **Rank one, independent priorities.** Write $A_{ij}=c_i d_j$ (every column is a scalar multiple of a single nonzero column). Use $V=\{(c_i,d_j):i,j\}$ and $S_t=(X_t,Y_t)=(\sum_i c_i x_{t,i},\sum_j d_j y_{t,j})$. Maximizing $c_iY_t-d_jX_t$ separates into exactly the two simultaneous best-response problems. The joint action adds the selected vector to $S_t$, and $H_t=t g_t$. Every determinant between two such vectors is a difference of two entries of $A$, so $M\le2$. This proves $g_t\le30/\sqrt t$; in fact the upper bound did not need either order to be fixed.
2. **Rank at most two, skew-symmetric, common priority.** The zero matrix gives zero gap. Otherwise choose $p,q$ with $d=A_{pq}\ne0$; columns $p,q$ are independent by their two entries in rows $p,q$. By the rank hypothesis they span every column. Matching rows $p,q$ shows column $j$ is $(-A_{qj}/d)$ times column $p$ plus $(A_{pj}/d)$ times column $q$. By skew-symmetry this says $A_{ij}=[v_i,v_j]$ for $v_i=(A_{ip},A_{iq}/d)$. Equal counts give identical optimizer sets for the two players since $A^T=-A$; common priority preserves equal counts from time zero. Thus $S_t=\sum_i x_{t,i}v_i$ follows the planar update with $V=\{v_i\}$, $t g_t=2H_t$, and $M\le1$. Equation (1) gives the asserted bound. The synchrony hypothesis is used only in this application.

### Sharp exponent from zero counts

In the rank-one case take both lists of coefficients to be $(1,-1)$ in priority order. Thus $A$ has diagonal entries $1$ and off-diagonal entries $-1$. Now $H=|X|+|Y|$. The increment of $X$ is $1$ if $Y\ge0$ and $-1$ otherwise; the increment of $Y$ is $1$ if $X\le0$ and $-1$ otherwise. For any integer $m\ge0$, put $r=4m$. From $(0,r)$ the following table goes to $(0,r+4)$:

|increment|number of steps|end point|
|---|---:|---|
|$(1,1)$|1|$(1,r+1)$|
|$(1,-1)$|$r+1$|$(r+2,0)$|
|$(1,-1)$|1|$(r+3,-1)$|
|$(-1,-1)$|$r+3$|$(0,-r-4)$|
|$(-1,1)$|$r+4$|$(-r-4,0)$|
|$(1,1)$|$r+4$|$(0,r+4)$|

In the second and fourth rows both coordinates are strictly of the starting signs before every step. In the fifth row $X\le0,Y<0$ before every step; in the sixth $X<0,Y\ge0$. The first and third rows use exactly the stated zero-coordinate priorities, including the origin. The length is $4r+14$; since $T_m=8m^2+6m$ has $T_0=0$ and $T_{m+1}-T_m=16m+14$, induction gives $H_{T_m}=4m$. For $T_m\le t<T_{m+1}$ with $m\ge1$, $t<T_{m+1}=8m^2+22m+14\le44m^2$. Monotonicity gives $4H_t^2\ge64m^2\ge t$. For $1\le t<T_1=14$ one has $H_t\ge H_1=2$, so again $4H_t^2\ge t$. Dividing yields $g_t\ge1/(2\sqrt t)$ at every positive time. Repeating the last coefficient with lower priority in both lists gives every larger dimension without changing any selected coefficient.

For the skew example use the four planar vectors $(1,1),(1,-1),(-1,1),(-1,-1)$ in that order and $A_{ij}=[v_i,v_j]/2$. Its entries have absolute value at most one and its columns lie in the span of the two coordinate columns of the vector list, hence its rank is at most two. Both players stay synchronized. The maximizing vector for $[v,(X,Y)]$ with this priority has exactly the two increments of the table: maximize the first-coordinate contribution $v_1Y$ and the second-coordinate contribution $-v_2X$ separately, choosing $+1$ on each tie. The normalized matrix halves the scores, so its gap is $2(H_t/2)/t=H_t/t$ with the very same $H_t=|X_t|+|Y_t|$. Duplicate the last vector at lower priority for any $n>4$. This proves both lower bounds.

**Scope and checks.** The general exponent bound constrains but does not exclude the proposed slowdown. The checker reproduces the exhaustive search from counts, compares joint scores and ranks, exercises the subset-rank dichotomy, repeated-basis and time-location estimates, block restrictions and gain bounds on exact trajectories, including nonzero starting biases. The induction, not a finite simulation, establishes (G) for all biases and times. `check.py` runs the count update and gap formula directly on small games, compares the planar representation, tests the block and time bounds, and checks the two lower examples against the full circuit table, endpoints, times and gap inequalities. The estimates for arbitrary real vectors, dimensions and times follow from the proof, not extrapolation from the checks.
