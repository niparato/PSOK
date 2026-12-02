# Supersets of reads and the cost of adaptive binary refinements

Source: arXiv:2610.24890v1.

**Question.** Section 7, “Discussion and Open Problems,” p. 19 of the supplied paper text (typography and displayed math restored):

> **Conjecture 7.1 (Sharp Unrestricted Converse).** For every sequence \(0<R_n<W_n\) with \(W_n/R_n\to\infty\) and \(R_n\log(W_n/R_n)\to0\),
> \[
> \liminf_{d\to\infty}dD_d^{\rm ad}(\lfloor W_nd\rfloor,\lfloor R_nd\rfloor)\ge\frac{\pi-o(1)}{4R_n\log(W_n/R_n)}.
> \]
> Here, \(o(1)\to0\) as \(n\to\infty\), with the dimension limit taken first at each fixed rate pair \((W_n,R_n)\).

the supplied problem summary describes the intended constant correctly; the formal question is a lower bound on a liminf, not an assertion that a dimension limit exists. I checked the rest of §7, Corollaries 6.2–6.3 and the appendix results: A concerns full read, B gives the upper bound (and an oracle calculation for a particular scalar observation model), and C proves the rectangle-based converses and their rate consequences. Neither Eq. (15) nor any of the appendix converses gives the conjectured coefficient.

**Result (partial).** The unrestricted fixed-rate lower bound is \(1/(e^{2L}-1)\) with \(L=Wh(\min\{R/W,1/2\})\), \(h(p)=-p\log p-(1-p)\log(1-p)\); the conjectured lower coefficient \(\pi/4\) holds for fresh-subspace packet reads and for a low-dimensional pilot followed by one batch of predicates on nearly orthogonal subspaces; it also holds for fully interleaved, answer-dependent refinements within the groups of bounded effective width specified below, including a globally near-orthogonal variant.

### Protocols and rectangles

All logs are natural. The inputs are in the closed Euclidean unit ball in dimension \(d\). Before the query, an encoder maps the source to \(w=\lfloor Wd\rfloor\) bits. A reader can choose each of at most \(r=\lfloor Rd\rfloor\) addresses using the query and all earlier replies. A decoder uses the query and the transcript but makes no more probes. The maps are measurable; seeds (public, encoder-private, reader/decoder and decoder-private) are independent of the inputs. \(D_d^{\rm ad}(w,r)\) is the infimum over these protocols of the supremum over input pairs of the seed-averaged squared error for their inner product. We may clip estimates to \([-1,1]\) without increasing risk.

Fix all seeds. Simulate repeated probes using cached bits, then pad with the first still-unused addresses in increasing order until exactly \(r\) distinct cells have been read (possible since \(r\le w\)). The unordered address set and the bit at each of its addresses form a label \(T\) of alphabet size at most
\[
 M={w\choose r}2^r.
\]
For any candidate label, its source condition is that the indicated bits agree. Its query condition is that replay, using the label to answer the distinct probes, never requests a missing address. These conditions are necessary and sufficient: replay then agrees with the actual run by induction and uses the entire set. Thus each label event is a measurable rectangle, and the query and label recover the original answers, including repetitions. This also works for zero probes (one empty label). Applying separate deterministic preprocessing to source and query merely takes separate preimages of the rectangles.

### Finite counterexample search

There is no single smallest instance of an ordered-limits conjecture. As a search for small protocol gadgets, take the uniform source on \(0,\pm e_1,\pm e_2\) and the independent uniform query on the eight signed permutations of \((3/5,4/5)\). These are actual unit-ball inputs, not noisy observations or rectangle surrogates. Five sources are enough that even two answers cannot name every source. `check.py` searches the smallest strict one- and two-probe budgets and the intermediate one-probe case. It obtains the exact minimum average squared errors:

| \((w,r)\) | \((2,1)\) | \((3,1)\) | \((3,2)\) |
|---|---:|---:|---:|
| minimum | \(11/150\) | \(11/150\) | \(1/250\) |

Here is the exhaustion argument. Each bit is a subset of the five sources. Complementing individual columns and permuting the columns can be undone in the tree and decoder, so use sorted columns that are zero on source zero. For each such record map and each query, simulate every complete binary address tree of depth \(r\) on all five records (stopping early can be simulated by ignoring answers). Within each returned-bit leaf, the best scalar estimate is the mean of the true inner products, by expanding the square. Minimize the sum of squared residuals over trees separately for each query, then minimize the uniform average over record maps. Fixing all seeds gives a deterministic candidate, so mixing cannot improve this average. Every finite map here can be extended measurably off the finite sets, e.g. by constant defaults. The two-probe improvement is real on this finite test, but supplies no upper bound on worst-pair risk on the ball and no counterexample sequence.

At the next storage size, four cells, the minima at depths one, two and three are respectively \(11/150,1/250,0\). Here the checker uses subtree optimization rather than listing all depth-three trees. On source subset \(A\) start with its one-leaf sum of squared residuals. At each depth replace the cost at \(A\) by the minimum, over the four actual stored columns \(f\), of the previous costs at \(A\cap\{f=0\}\) and \(A\cap\{f=1\}\) added together. This is exact by conditioning on the first answer; the two continuations may be chosen independently. Empty sets cost zero. Apply at the full source set for each query, sum, and minimize over the complement- and permutation-normalized records as before. Zero error at depth three means identification suffices on this support, not on the ball.

### Enlarging the label without revealing the actual read set

Fix an integer \(r\le k\le w\). After the padded simulation, choose a uniformly random size-\(k\) superset \(K\) of the read set and reveal \(t=(K,\text{bits on }K)\), **not** the padded label or the random coins of this extra draw. This is only a converse experiment; it is not charged as an actual reader. Given query and new label the original protocol can be replayed. For each candidate label the conditional probability kernel given inputs and fixed protocol seeds is
\[
 c^{-1}{\bf1}_{A_t}(X){\bf1}_{B_t}(Y),\qquad c={w-r\choose k-r}.
\]
Indeed \(A_t\) checks the supplied bits and \(B_t\) tests whether padded replay stays inside \(K\). Precisely the \(c\) supersets of the actual read set succeed with the correct bits. The effective count will be
\[
 M=2^k{w\choose k}/c=2^k{w\choose r}/{k\choose r}.
\]
It need not be an integer. The old deterministic label corresponds to \(k=r\).

### Gaussian rectangle information lemma

Let \((X_i,Y_i)\), \(1\le i\le d\), be independent centered bivariate normal pairs with unit marginal variances and common correlation \(|\rho|<1\). Suppose for fixed protocol seeds a parameter-independent observation channel has at most \(N\) labels, each with kernel a rectangle indicator divided by the same \(c\), and write \(M=N/c\). Writing \(T\) now for the observed channel label, for the observation \(O=(\text{seeds},T,Y)\), its score is the conditional expectation given \(O\) of the full Gaussian log-density derivative \(L\) in \(\rho\); denote its second moment by \(J_\rho\). Then
\[
 J_\rho\le \frac{d(1-M^{-2/d})}{(1-|\rho|)^2}. \tag{1}
\]
The conditional-score rule follows by differentiating probabilities of observation events under the input density: their derivatives are the integrals of \(L\) on those events. On compact interior parameter intervals the Gaussian density and its first derivative are dominated by an integrable Gaussian times a polynomial (the covariance eigenvalues are \(1\pm\rho\), bounded above and away from zero). This argument also applies to bounded statistics and independent seeds. In particular withholding observations cannot increase information, by conditional Jensen.

First work at independence with the seeds fixed. The full score there is \(X^\top Y\) of variance \(d\) (differentiate the Gaussian density). On a rectangle of positive probability, \(X,Y\) are independent restricted standard normals; write their covariances as \(C_t,D_t\). They are positive definite because a set of positive Gaussian probability cannot lie on an affine hyperplane. Given \(t,Y\), the conditional score variance **of the full score** is \(Y^\top C_t Y\). Its conditional average given \(t\) is at least \(\operatorname{tr}(C_tD_t)\), by the nonnegative query mean term. By the arithmetic-geometric mean inequality on the eigenvalues of \(C_t^{1/2}D_t C_t^{1/2}\), this is at least \(d(\det C_t\det D_t)^{1/d}\).

For a restricted normal of covariance \(C\), its differential entropy (negative expected log density) is at most \(\tfrac12\log((2\pi e)^d\det C)\): compare its density with the Gaussian of the same mean and covariance, whose negative log density has this expectation. The relative entropy is nonnegative by \(-\log u\ge1-u\). All conditional entropies here are finite since restricting to positive mass divides the Gaussian density by a constant and preserves finite second moments. Writing \(p_t=P(T=t)>0\), the conditional joint density on its rectangle is the original joint density divided by \(c p_t\); it factors into the two conditional marginals. Hence the average sum of their entropies is \(d\log(2\pi e)+\sum_t p_t\log(c p_t)\). Applying the covariance entropy bounds gives
\[
 E\log(\det C_T\det D_T)\ge 2\sum_t p_t\log(c p_t)\ge-2\log(N/c)=-2\log M,
\]
where the last inequality compares the label law to uniform. Exponential Jensen now bounds the mean conditional variance from below by \(dM^{-2/d}\). Subtracting it from \(d\) proves (1) at zero. Empty rectangles have no role.

For the local derivative at a fixed \(\rho_0\ne0\), put \(a=|\rho_0|\), \(s=\operatorname{sign}(\rho_0)\). Generate independent standard normal vector \(Z\) and a fresh pair of vectors \((U,V)\) of the preceding Gaussian law at correlation \(\xi\). Use
\[
 X=\sqrt a\,Z+\sqrt{1-a}\,U,\qquad Y=s\sqrt a\,Z+\sqrt{1-a}\,V.
\]
This has exactly correlation \(\rho=\rho_0+(1-a)\xi\) and the required margins and coordinate independence. Reveal \(Z\) as well as the seeds. Conditional on them the kernel still has rectangle indicators divided by \(c\) in \((U,V)\), and knowing \(Y\) is equivalent to knowing \(V\). At \(\xi=0\) the independence bound applies for every such conditioning, with the same \(M\). The conditioning variables have parameter-independent law. Changing derivative from \(\xi\) to \(\rho\) multiplies the score by \(1/(1-a)\); hiding \(Z\) cannot increase its second moment. This proves (1), including arbitrary mixing over the independent seeds.

### Transfer from a local correlation to the empirical inner product

Write \(S=X^\top Y/d\). We first explain how any ball protocol of worst-pair risk \(b_d\) estimates this Gaussian target. Put \(\delta=d^{-1/4}\), scale each vector by \(1/\sqrt{d(1+\delta)}\), and project radially onto the unit ball if necessary. Run the protocol and multiply the clipped answer by \(1+\delta\) to get \(A\). On the event that neither projection clips, the conditional MSE given the inputs is at most \((1+\delta)^2 b_d\). The complementary event has probability at most \(p_d=2\exp(-d\delta^2/8)\): for one vector the exponential Markov bound using \(E e^{t\|X\|^2}=(1-2t)^{-d/2}\) at \(t=\delta/[2(1+\delta)]\) gives \(\exp[-d(\delta-\log(1+\delta))/2]\), and \(\int_0^\delta u/(1+u)\,du\ge\delta^2/4\) for \(0\le\delta\le1\). Both margins are standard normal at all correlations. By convexity and Cauchy–Schwarz, \(E S^4\le E(X_1Y_1)^4\le E X_1^8=105\) (normal even moments follow by integration by parts). Since \(|A|\le2\), uniformly in \(\rho\),
\[
 E_\rho(A-S)^2\le (1+\delta)^2 b_d+8p_d+2\sqrt{105p_d}. \tag{2}
\]
The estimator is a function of \(O\) for the preprocessed partition above, so (1) still applies.

For \(d\ge16\) use a prior \(q(\rho)=15(1-(\rho/\epsilon)^2)^2/(16\epsilon)\) on \(|\rho|<\epsilon=d^{-1/4}\le1/2\), zero elsewhere. Its integral is one and \(E(q'/q)^2=10/\epsilon^2\), by integrating the polynomials after the substitution \(u=\rho/\epsilon\) (the latter integrand after scaling is \(15u^2\)). In what follows \(E\) includes the prior. Let \(L_O=E_\rho[L\mid O]\). Integration by parts in \(\rho\), differentiating \(E_\rho(A-\rho)\,q(\rho)\) and using zero endpoint values, gives
\[
 E[(A-\rho)(L_O+q'/q)]=1.
\]
Indeed \(A\) is a bounded parameter-independent statistic. Conditional on \(\rho\) the score has mean zero, so its cross term with the prior score vanishes. Thus Cauchy–Schwarz and (1) give
\[
 dE(A-\rho)^2\ge\left[\frac{1-M^{-2/d}}{(1-\epsilon)^2}+\frac{10}{d\epsilon^2}\right]^{-1}. \tag{3}
\]

It matters that \(S-\rho\) is not arbitrary noise: it is close to the *full score divided by* \(d\). More precisely, set \(B=d(S-\rho)\). Then
\[
 E_\rho B^2=d(1+\rho^2),\quad E_\rho BL=d,\quad E_\rho L^2=d\frac{1+\rho^2}{(1-\rho^2)^2}.
\]
For verification, in each coordinate rotate to \((X_i+Y_i)/\sqrt2,(X_i-Y_i)/\sqrt2\), independent centered normals with variances \(v_+=1+\rho,v_-=1-\rho\). Denote their centered squares by \(H_+,H_-\); these have variances \(2v_+^2,2v_-^2\). The contributions to \(B,L\) are respectively \((H_+-H_-)/2\) and \((H_+/v_+^2-H_-/v_-^2)/2\), the latter by differentiating the two normal densities. Summing their covariances gives the three formulas. Consequently for \(z=\rho^2\le1/4\),
\[
 E_\rho(B-L)^2/d=z+(3z-z^2)/(1-z)^2\le (1+3/(3/4)^2)z\le7z.
\]

Take protocols with \(b_d\le D_d^{\rm ad}+d^{-2}\), and take a subsequence realizing the normalized liminf. If it is infinite there is nothing to prove. Otherwise (2) gives bounded \(dE(A-S)^2\), since \(d\sqrt{p_d}\to0\); hence \(dE(A-\rho)^2\le 2dE(A-S)^2+2(1+\epsilon^2)\) is bounded by some \(K\) on the subsequence. In the integration by parts identity one can replace \(L_O\) by \(L\) by conditioning. Therefore
\[
 |E[(A-\rho)B]-1|\le \sqrt K\left(\sqrt7\,\epsilon+\frac{\sqrt{10}}{\sqrt d\,\epsilon}\right)\longrightarrow0.
\]
Here both error terms are Cauchy–Schwarz bounds, for \(B-L\) and for the prior score. Expanding the square now gives
\[
 dE(A-S)^2=dE(A-\rho)^2-2E[(A-\rho)B]+1+E\rho^2=dE(A-\rho)^2-1+o(1). \tag{4}
\]
This covariance calculation avoids a loss of order the square root of the normalized risk from a triangle inequality.

Take \(k=\min(2r,w)\); this minimizes the effective count since the ratio at successive \(k,k+1\) is \(2(k+1-r)/(k+1)\). Now \(\log M/d\to L\). Indeed for \(0<r<w\) the binomial law with parameters \(w,r/w\) has a mode at \(r\) (the consecutive mass ratio at \(j\) is \((w-j)r/[(j+1)(w-r)]\), above one just before \(r\) and below one from \(r\) on). Its mass there is between \(1/(w+1)\) and one, so \(\log {w\choose r}\) differs from \(wh(r/w)\) by at most \(\log(w+1)\). For \(R/W<1/2\) apply the same estimate to \({2r\choose r}\): its log is within \(\log(2r+1)\) of \(2r\log2\), cancelling the bit cost of the superset. For \(R/W>1/2\) eventually \(k=w\) and \(M=2^w\); at equality \(w-2r\in\{0,1\}\) and the first calculation applies. The strict rate inequalities ensure interior original budgets eventually and entropy continuity gives the asserted limit. Since \(L>0\), (2)–(4) yield
\[
 \liminf_{d\to\infty} d D_d^{\rm ad}(\lfloor Wd\rfloor,\lfloor Rd\rfloor)\ge (1-e^{-2L})^{-1}-1=\frac1{e^{2L}-1}.
\]

### What the superset argument gains

The previous proof used \(\ell=Wh(R/W)+R\log2\). For \(0<p=R/W<1/2\), \(L<\ell\) and \(L<W\log2\) (\(h'(p)=\log[(1-p)/p]>0\) here). Thus the improvement is strict over **both** the previous proof and the separate storage converse throughout this interval, even where storage was previously the better of the two. For \(p\ge1/2\) we recover the storage bound. For comparison to the paper, write \(t=2\ell>0\). Even the old bound \(1/(e^t-1)\) exceeds the geometric bound \(e^{-t}\). The correlated-input bound (13) is zero for \(t\ge1\); for \(0<t<1\), \(e^{-t}>1-t\) gives \(1/(e^t-1)>1/t-1>(1/\sqrt t-1)^2\), the latter difference being \(2(1/\sqrt t-1)\). The previous proof's example \(W=1,R=1/16\) satisfies \(\ell<W\log2\) since \(2\cdot16^{16}<2^{16}15^{15}\). In the doubly sparse limit, \(0\le L-R\log(W/R)\le R\) eventually, since \(-(1-p)\log(1-p)\le p\) by integration of \(1/(1-u)\) up to \(p\). Hence \(L\sim R\log(W/R)\to0\) and the unrestricted lower coefficient remains \(1/2\).

### The conjectured lower coefficient for probes of fresh subspaces

Here there is a stronger conclusion than the superset count gives. In fact allow *packets*: for fixed seeds the cells are partitioned into packets of lengths \(b_i\ge1\), \(\sum_i b_i=w\). Packet \(i\) is an arbitrary measurable \(b_i\)-bit function of the source's orthogonal projection onto a fixed subspace \(E_i\). On any query and bit history the reader may select a whole packet at cost \(b_i\), with total cost at most \(r\); repeated packets can be served from cache. Require that on **each** path the distinct selected subspaces are pairwise orthogonal (including on arbitrary supplied bit histories). Across different paths they can coincide or overlap. For example, a block may offer many different functions of the same coordinates, as long as at most one is selected on a path. There is no linearity, threshold, equal-length, query-independence or nonbranching requirement. Write \(D^{\rm fresh}_d\) for the minimax risk in this subclass. We prove, for every \(0<s<\pi/4\), that at fixed \(0<R<W\)
\[
 \liminf_d dD^{\rm fresh}_d(\lfloor Wd\rfloor,\lfloor Rd\rfloor)
 \ \ge\ \frac{s}{R[\log(W/R)+\log C_s]}-1,\qquad
 C_s=(1-2as)^{-\tau/(2a)},\quad a=2/\pi,\quad \tau=2\log2. \tag{5}
\]

**Information in one packet.** For standard Gaussian \(U\in\mathbb R^d\) and any \(b\)-bit function \(F\), let \(m_f=E[U\mid F=f]\), \(Q=E[m_Fm_F^\top]/b\). Empty events can be ignored. Then \(Q\) is positive semidefinite, \(\operatorname{tr}Q\le\tau\), and every eigenvalue is at most \(a\). For the trace, conditional Jensen applied to \(e^{m_f^\top U}\) gives
\[
 e^{\|m_f\|^2}\le E[e^{m_f^\top U}\mid F=f]\le e^{\|m_f\|^2/2}/P(F=f).
\]
Average the log bound and use entropy at most \(b\log2\). Conditional Jensen for squares gives \(b Q\preceq I\) (meaning the difference from \(I\) is positive semidefinite in the order \(I-bQ\)). For \(b\ge2\), \(1/b\le1/2<2/\pi\), as the unit disk has area less than its circumscribed square.

For \(b=1\), put \(p=P(F=1)\), \(u=E[U{\bf1}_{F=1}]\). Ignore constant bits, which have \(Q=0\). The two conditional means are \(u/p,-u/(1-p)\), so the only possible nonzero eigenvalue is \(\|u\|^2/[p(1-p)]\). For \(u\ne0\) let \(G=u^\top U/\|u\|\) and choose \(z\) so \(P(G>z)=p\). Pointwise \((G-z)({\bf1}_{F=1}-{\bf1}_{G>z})\le0\); hence \(\|u\|\le E[G{\bf1}_{G>z}]=\phi(z)\), with \(\phi\) the standard normal density. Writing \(p\) and \(1-p\) as the two tail integrals gives
\[
 \frac{p(1-p)}{\phi(z)^2}=\int_{[0,\infty)^2}e^{-(v^2+t^2)/2}e^{z(v-t)}\,dv\,dt\ \ge\ \pi/2.
\]
Indeed swap \(v,t\) and average, using \(\cosh\ge1\); the remaining integral is the square of the half-Gaussian integral. This proves the eigenvalue bound, including \(u=0\).

**Adaptive paths.** In the independent \((U,V)\) experiment, condition on the seeds and fix a query vector \(V\). The unobserved score is \(U^\top V\) before projection onto observations (its conditional mean before any reads is zero). Given a past path, its source restrictions are conditions only on the subspaces read so far: replay with the fixed query tests exactly the indicated answers. A new packet uses an orthogonal Gaussian component independent of all these conditions. The remainder orthogonal to the old and new subspaces is also independent. Thus the increment of the conditional mean score is exactly \(m_F^\top V\) for the new packet: its unconditioned mean vector is supported on its own subspace, and previous components' conditional means do not change. The increment has conditional mean zero and conditional second moment \(b_i V^\top Q_i V\) given the path selecting \(i\). Pad stopped paths with zero increments. By iterated conditioning different increments have zero cross moment. Consequently the observed information is the expectation of the sum of these conditional second moments over selected packets. This uses the actual answers, not the enlarged labels.

For \(h_i=V^\top Q_i V\), on any path with \(r>0\),
\[
 \sum_{i\ {\rm selected}} b_i h_i\le (r/s)\log\!\left(\sum_i b_i e^{s h_i}/r\right).
\]
To see this, increase the selected weights fractionally up to total \(r\), never using more than \(b_i\) per index. This cannot decrease the nonnegative sum. Apply exponential Jensen with the augmented weights divided by \(r\), then replace each weight in the exponential sum by \(b_i\). For eigenvalues \(\lambda_j\) of \(Q_i\), Gaussian integration gives \(E e^{s h_i}=\prod_j(1-2s\lambda_j)^{-1/2}\). By convexity on \([0,a]\), \(-\log(1-2s\lambda)\le-(\lambda/a)\log(1-2sa)\); the trace bound yields \(E e^{s h_i}\le C_s\). Logarithmic Jensen now bounds the information at independence by
\[
 H_d=(r/s)[\log(w/r)+\log C_s].
\]
No independence between different \(h_i\)'s is needed. For \(r=0\) the information is zero.

**Transfer and limits.** Use the same local translation by \(Z\) as in (1), with \(a\) in that translation denoting \(|\rho_0|\), not \(2/\pi\). Conditional on \(Z\), translating and scaling a projection function gives another function on the same subspace. The query rule is a function of \(V\) for each fixed \(Z\), and \(V\) itself is revealed in this conditional experiment. So the preceding path argument bounds \(J_\rho\) by \(H_d/(1-|\rho|)^2\) after hiding \(Z\). There is a preprocessing detail for (2): global radial clipping of the *source* would destroy locality. Instead scale by \(1/\sqrt{d(1+\delta)}\), project separately onto each packet subspace, clip that projection to its unit ball, and apply the original packet function. Clip the scaled query globally as before. All packets agree with the original encoder whenever the scaled source lies in the ball. Else they still form an admissible Gaussian observation channel for the fresh-path argument; the decoder is clipped on every history. This proves (2) unchanged. The integration by parts, score identities and square expansion through (4) use no rectangularity; (3) holds with \(1-M^{-2/d}\) replaced by \(H_d/d\). Taking near-minimizers now for the restricted risk, \(H_d/d\to (R/s)[\log(W/R)+\log C_s]>0\), giving (5).

Along a sequence in Conjecture 7.1 multiply (5) by \(R_n\log(W_n/R_n)\). For each fixed \(s\) the right side tends to \(s\), since the log ratio diverges and the subtracted term vanishes. Taking the supremum over \(s<\pi/4\) gives the asserted lower coefficient. Neither the paper's oracle computation for a specified scalar design nor the previous rectangle proof gave this converse for arbitrary binary predicates and packet functions. For unrestricted encoders, reading one cell may change the law in the very subspace used by the next one. Then the conditional-mean increment need not be that of a fresh Gaussian packet; (5) has not been proved for that case.

### A pilot and a batch on overlapping subspaces

There is a different extension in which the fresh-path assumption is not necessary. Fix seeds. Allow arbitrary pilot information about the projection of the source on a fixed subspace \(E\) of dimension at most \(r\) (in a real protocol its bits still count against the budgets). After this pilot the query chooses a single batch of at most \(r\) distinct cells from among at most \(w\), before seeing any batch answers. Cell \(i\) may be an arbitrary bit function of the pilot projection and the projection onto \(E_i\subseteq E^\perp\). For every selectable nonempty batch \(S\), concatenate the columns of orthonormal bases of its subspaces into a matrix \(A_S\). Assume the Gram matrix \(G=A_S^\top A_S\) is positive definite with ratio of largest to smallest eigenvalue at most \(K\ge1\), uniformly in the seeds. Zero-dimensional blocks can just be omitted. This condition concerns overlap **within** selected batches, not the conditioning of the dictionary of all \(w\) subspaces. For rate sequence \(n\) allow \(K=K_n\) with \(K_n\to1\). The conjectured sparse lower coefficient holds in this class also.

Here are the details. At independence in the local translation experiment, reveal \(P_E U\), where \(P_E\) denotes orthogonal projection. Its contribution to the observed score variance for fixed \(V\) is \(\|P_E V\|^2\), of average \(\dim E\le r\). Conditional on the revealed pilot vector, the residual standard Gaussian in \(E^\perp\) is independent of \(V\). The selection rule now only selects a batch as a function of \(V\) and the fixed conditioning variables. For each possible batch separately, let \(B_S\) be the matrix of second moments of the residual Gaussian's conditional mean given its batch answers (treat the batch as fixed when defining the matrix). Its trace is at most \(\tau r\) by the one-packet trace proof. We claim its largest eigenvalue is at most
\[
 \kappa=1-(1-a)/K .
\]
Indeed the conditional mean is supported on the column span of \(A_S\). In orthonormal coordinates for that span given by the columns of \(A_S G^{-1/2}\), the Gaussian input is \(h\sim N(0,I)\), and the vector of all subspace coordinates is \(G^{1/2}h\). Write \(v=\lambda_{\min}(G)\) and represent
\[
 h=G^{-1/2}\big(\sqrt v\,z+(G-vI)^{1/2}z'\big)
\]
with independent standard Gaussian vectors \(z,z'\) of the column dimension. This has covariance \(I\). Enlarge the batch observation by \(z'\). Its contribution to the conditional-mean second moment of \(h\) is \(I-vG^{-1}\). Conditional on it, each bit now acts on a separate coordinate block of \(z\) with a known shift. The conditional-mean second-moment matrix for \(z\) is block diagonal by independence, and each block is bounded above by \(aI\) by the binary predicate lemma. The cross terms with \(z'\) average to zero by centering. Consequently the matrix for the enlarged observation of \(h\) is bounded above by \(I-vG^{-1}+avG^{-1}\preceq\kappa I\). Withholding \(z'\) only decreases each directional second moment. This proves the claim. We use the trace bound for the **unenlarged** observation, so even high-dimensional subspaces are allowed.

The residual score increment has mean zero given pilot and query, and expected square \(V^\top B_S V\) there. To bound its average, maximize over all selectable sets (for the given pilot, including an empty set of zero matrix), rather than conditioning the law of \(V\) on selection. The list and the matrices may depend on the revealed pilot and common translation but these are independent of \(V\) at independence. There are at most \(N_r=\sum_{j=0}^r{w\choose j}\) choices. For any \(0<t<1/(2\kappa)\) the Gaussian exponential-moment argument above and \(e^{t\max h_i}\le\sum_i e^{t h_i}\) bound the conditional expected maximum by
\[
 t^{-1}[\log N_r-(\tau r/(2\kappa))\log(1-2\kappa t)].
\]
Together with the pilot contribution this bounds the independence information. For \(0<r\le w\), multiply the sum defining \(N_r\) by \((r/w)^r\) and bound by \((1+r/w)^w\le e^r\). Thus, writing \(x=W/R\), the dimension-normalized independence information has limsup bounded by
\[
 H=R+(R/t)[1+\log x-(\tau/(2\kappa))\log(1-2\kappa t)].
\]
Here the bounds were uniform in the conditioning, and the pilot's cost was only upper bounded, not subtracted from the batch budget.

For transfer to the ball, use the scaled source projected onto \(E\) for the pilot (clip within \(E\)); evaluate each batch bit on the scaled source projected onto \(E\oplus E_i\) and clipped to that subspace's ball. This preserves its dependence on just the two projections and agrees with the original bit on the no-clipping event. As before the query is clipped globally. The condition on selectable batches is imposed for all supplied pilot histories. Local translation leaves the same subspaces after conditioning on \(Z\); given \(P_E U\) all pilot answers can be replayed. The argument of (2)–(4), using the actual finite information bound just proved divided by \((1-|\rho|)^2\), yields a fixed-rate normalized liminf at least \(1/H-1\). For any fixed \(0<t<1/(2a)\), eventually \(1-2\kappa_n t\) is bounded away from zero. Multiplying by \(R_n\log x_n\) in the doubly sparse regime gives liminf at least \(t\); let \(t\uparrow1/(2a)=\pi/4\). This result permits nonorthogonal and nonlinear batch functions, but does not assert that arbitrary stored bits have such a well-conditioned subspace representation.

### Paying for refinements by expected local tree length

One can return to an already probed Gaussian component without paying for its entire packet. Here is a class for which even adaptive stopping, returning to old components and switching among them do not beat the conjectured coefficient.

Fix the seeds. Allow the pilot on \(E\) above (or no pilot), and partition the remaining cells into groups, of sizes \(b_i\ge1\) with \(\sum b_i\le w\). A bit in group \(i\) is an arbitrary function of the projections on \(E\) and on \(E_i\subseteq E^\perp\). Distinct groups visited on any one path have mutually orthogonal subspaces; there is **no** such condition on bits *within* a group. Cache repeated reads. Once entered, a group must receive at least \(q_i\) distinct probes before the run ends, where \(1\le q_i\le b_i\); one may always set \(q_i=1\). Impose these path conditions on all supplied histories. There is no prescribed order or batch boundary after the pilot. For example, one can probe a bit of group A, use it to choose group B or C, then use that reply to decide whether and how to refine A. Assume that uniformly over dimensions and seeds at a rate pair,
\[
 \max_i\min\{\dim E_i,\ b_i/q_i\}\le m.
\]
An empty dictionary satisfies the condition vacuously. The new result is the conjectured sparse coefficient if \(m=m_n=o(\log(W_n/R_n))\). In particular the number of predicates on a scalar component can be arbitrary, and a group of a few arbitrary predicates can have arbitrarily large dimension. Whole-packet reads correspond to \(q_i=b_i\).

**Local efficiency lemma.** Consider a standard Gaussian vector \(U\), any deterministic finite binary decision tree of predicates of it that reads at least one bit, the leaf \(F\), and the number of reads \(N\). Then
\[
 M_F=E[E(U\mid F)E(U\mid F)^\top]\preceq a\,E[N] I,\qquad a=2/\pi.
\]
This is not an assertion about Gaussianity *after* conditioning on the first reply. Fix a unit direction, write \(G\) for its standard normal projection, and use \(1-E\operatorname{Var}(G\mid F)\) for the directional quadratic form. If both root branches stop, use the binary predicate inequality above. If both continue, the form is at most \(1\le2a\le aE[N]\). Otherwise, let \(p\) be the probability of the stopping branch. The length is at least \(2-p\) in expectation. The subprobability law of \(G\) on that branch is dominated by the normal law, hence its density is bounded by \(D=1/\sqrt{2\pi}\). About any center \(c\), its mass outside radius \(t\) is at least \(p-2Dt\). Integrating \(2t(p-2Dt)\) from zero to \(p/(2D)\) bounds its squared residual integral below by \(p^3/(12D^2)=\pi p^3/6\), also true at zero mass. Apply at the branch mean when \(p>0\). Even if the continuing branch eventually reveals \(G\) exactly, the quadratic form is at most \(1-\pi p^3/6\le a(2-p)\). Indeed \(a(2-p)-1+\pi p^3/6\) is minimized on \([0,1]\) at \(p=a\), where it is \(2a-1-2a^2/3>0\): this expression increases on \([7/11,1]\) and takes value \(1/363\) at the left endpoint. Here \(2<\pi<22/7\) by the inscribed diamond and the positive integral of \(x^4(1-x)^4/(1+x^2)\) on \((0,1)\), equal by polynomial division to \(22/7-\pi\). This proves the lemma in all cases. A halfspace bit with threshold zero attains \(a\) at cost one.

**A common quadratic bound for all local trees.** Work at independence conditional on seeds, any common translation, and the revealed pilot projection, so each group's bits are fixed functions on a standard Gaussian block. Let \(B_i\) be the second-moment matrix of the posterior mean of that block given its *entire* record, extended by zero off \(E_i\). As before \(B_i\preceq I\) and \(\operatorname{tr} B_i\le\tau b_i\). For any tree using these cells alone with mean length \(l\ge q_i\), let \(M_F\) be its analogous matrix. The record determines the leaf, so conditional Jensen gives \(M_F\preceq B_i\). Thus \(M_F/l\preceq aI\) and \(M_F/l\preceq B_i/q_i\). For fixed \(0<\eta<1\) both bounds hold simultaneously in the following useful form:
\[
 M_F/l\preceq C_i=\big[(1-\eta)I/a+\eta q_i B_i^{-1}\big]^{-1},\qquad
 C_i\preceq A I,\quad \operatorname{tr}C_i\le D_\eta m,
 \quad A=a/(1-\eta),\quad D_\eta=\max(A,\tau/\eta).
\]
Define the inverse formula on the range of \(B_i\) and extend by zero. Inversion reverses order for positive definite matrices (conjugate by a square root and compare eigenvalues to one). Add \(\epsilon I\) on the range to each side of the two bounds for \(M_F/l\), invert, take the weighted average of the right sides, invert back and let \(\epsilon\downarrow0\). The nullspace of \(B_i\) is also annihilated by \(M_F\), so the asserted envelope extends to the full space. The two terms of the inverse formula separately give \(C_i\preceq A I\) and \(C_i\preceq B_i/(\eta q_i)\), proving the trace bound by taking the better estimate. Crucially \(C_i\) does not depend on the query, the local tree or its stopping rule.

**Interleaved trees.** Still at independence, fix the query \(V\). Subtract the known pilot contribution to the score and work in \(E^\perp\), with score the residual inner product. For a given transcript the source event is the intersection, over visited groups, of the tests on that group's bits. This follows by replay at fixed query. The visited projections are independent before restriction, so their conditional laws factor, and the orthogonal remainder retains its original law. Subtracting the posterior score variance from the original variance and averaging therefore gives a sum over groups of expected savings. The summand on a path visiting \(i\) is the prior variance \(\|P_{E_i} V\|^2\) minus the variance of the local score \(\langle P_{E_i}U,V\rangle\) under that path's tests on group \(i\); on other paths use zero. No pointwise positivity of the saving is needed.

To evaluate one such expectation, fix the source projection onto the complement of \(E_i\) in the residual space. Before the first visit to \(i\), simulate all probes on orthogonal groups with this fixed projection. If a nonorthogonal different group would be visited first, terminate the simulation with no entry: no continuation can visit \(i\). Thus entry is determined without using the Gaussian block in \(E_i\). Upon entry, every later probe outside \(i\) can be simulated using the fixed complement. Contract these simulated steps to obtain an ordinary deterministic local bit tree; its leaves are exactly the possible local answer strings when the complement is fixed. Each leaf restricts the block only by its local answers, precisely the same local tests used in the path variance above. Consequently, conditional on this complement and entry, *averaging* the variance saving gives \(V^\top M_F V\) by total variance for the standard Gaussian block. Its cost in expectation is the tree length \(l\ge q_i\). On no entry both saving and cost are zero. This use of a different fixed complement for each summand does not reveal all those complements to the reader.

Let \(c_i(V)\) be the expected number of distinct reads of group \(i\) at this query and conditioning. Integrating the local bound gives residual information at most \(\sum_i c_i(V) V^\top C_i V\), with \(0\le c_i(V)\le b_i\) and \(\sum_i c_i(V)\le r\). The cost and tree choices may be very dependent on \(V\). Apply the exponential Jensen argument of (5) with these fractional weights. If \(\sum_i b_i<r\), add unused weight with zero matrix to reach capacity \(r\) (total capacity is still at most \(w\)). For \(r>0\), \(0<s<1/(2A)\), the quadratic moment of each matrix is at most \((1-2sA)^{-D_\eta m/(2A)}\) by the eigenvalue chord bound. After averaging in \(V\), including the pilot variance, the independence information is at most
\[
 H_d^*=r+\frac r s\left[\log(w/r)-\frac{D_\eta m}{2A}\log(1-2sA)\right]. \tag{6}
\]
For \(r=0\) use zero. The pilot adds no cross term since the residual score has conditional mean zero given pilot and query before the reads. The matrices here can depend on the pilot and translation, which are independent of \(V\) in the independence experiment.

The pilot and individual bits extend to scaled Gaussian inputs by local clipping on \(E\) and \(E\oplus E_i\) respectively as above. Conditional on the local translation in (1) they retain these dependencies, and paths still satisfy the all-histories restrictions. Thus \(J_\rho\le H_d^*/(1-|\rho|)^2\) and (2)–(4) apply. With \(x=W/R\), the fixed-rate normalized risk liminf in this class is at least \(1/H^*-1\), where \(H^*\) is (6) with \(r,w/r\) replaced by \(R,x\). At fixed \(\eta,s\), if \(m_n=o(\log x_n)\), then \(H^*/(R_n\log x_n)\to 1/s\). Multiplying the risk bound by \(R_n\log x_n\to0\) gives lower coefficient \(s\). Take \(s\uparrow(1-\eta)/(2a)\) and then \(\eta\downarrow0\). The resulting coefficient is \(\pi/4\).

### Refinements with nonorthogonal groups

There is also an overlap variant of (6). Instead of orthogonality on paths, assume the basis matrix \(P\) formed by concatenating orthonormal bases of **all** residual groups has \(G=P^\top P\) positive definite of condition number at most \(K\). Empty subspaces here may be discarded: given the revealed pilot their bits cost no probes to simulate. Keep the width and minimum-read conditions for nonempty groups. Under \(K_n\to1\) we get the same sparse coefficient, even though the reader can both return to a group and switch between nonorthogonal groups. Unlike the earlier one-batch theorem, the conditioning hypothesis here is on the global Gram matrix; the protocol need not declare its final batch before probing.

With no nonempty groups the pilot bound alone suffices. Otherwise, condition as for (6) and write \(U_*,V_*\) for the coordinates of the residual source and query on the orthonormal columns of \(P G^{-1/2}\). Outside their span the source is not observed and its score term has zero posterior mean. With \(v=\lambda_{\min}(G)\), realize
\[
 U_*=Tz+Sz',\qquad T=\sqrt v\,G^{-1/2},\qquad S=G^{-1/2}(G-vI)^{1/2}
\]
using independent standard normals independent of the query and pilot. This works since \(TT^\top+SS^\top=I\). The operator norms satisfy \(\|T\|\le1\), \(\|S\|\le\gamma=\sqrt{1-1/K}\). Split the residual score as \(z^\top T V_*+{z'}^\top S V_*\). Bound the two posterior means in root mean square **separately**, not by revealing both noises together.

For the first, reveal \(z'\). Every group now tests its own block of \(z\), since the tested coordinates are blocks of \(G^{1/2}U_*=\sqrt v\,z+(G-vI)^{1/2}z'\). The fixed-query proof of (6) applies with score direction \(TV_*\) and with the original query still driving the reader. When integrating over the query, \(T C_i T\) still has eigenvalue bound \(A\) and trace at most \(D_\eta m\) since \(T^2\preceq I\); these are all the quadratic-moment argument needs. The squared norm of the projected first score is thus at most \(H_d^*-r\) (no pilot score in this term).

For the second, reveal \(z\) instead. There is no longer a fresh-block assumption, but the bits form an ordinary stored record on \(z'\) at fixed conditioning. The posterior mean of the second score has squared norm at most \(\gamma^2 d(1-M^{-2/d})\), for \(M\) from the superset count at \(k=\min(2r,w)\). Here is why the unrestricted information lemma applies despite the matrix \(S\). Pad \(z'\) to a standard normal vector of dimension \(d\) with independent unused components and use a full orthonormal query basis starting with the columns for \(V_*\). The padded coefficient matrix has norm at most \(\gamma\) and is symmetric. If \(\gamma=0\) the score vanishes. Otherwise divide by \(\gamma\); in an eigenbasis its diagonal entries lie in \([-1,1]\). Each is the mean of a sign with probabilities \((1\pm\lambda)/2\) at eigenvalue \(\lambda\), so this contraction is a convex combination of orthogonal sign matrices conjugated back to the original basis. For each orthogonal matrix \(Q\) in this combination the bilinear form with matrix \(Q\) is an ordinary independence score after rotating the standard normal query by \(Q\); the reader can undo this rotation. Superset replay and (1) therefore bound the squared norm of its conditional expectation given the actual observations by \(d(1-M^{-2/d})\). The observation law at independence is the same in original coordinates for each such bound. Linearity of conditional expectation and convexity of squared norm prove the claim after rescaling. Padding and rotations are used only for this score estimate.

Hiding each extra noise cannot increase the corresponding norm. The triangle inequality for the two resulting posterior means, plus the orthogonal pilot contribution, now bounds the independence information by
\[
 r+\left(\sqrt{H_d^*-r}+\gamma\sqrt{d(1-M^{-2/d})}\right)^2. \tag{7}
\]
This avoids charging a pilot of order \(\gamma^2 d\) for the overlap. The same local clipping and translation apply before these splits, so (2)–(4) again give the reciprocal of the dimension-normalized information upper bound minus one in the fixed-rate limit. In (7), \(1-M^{-2/d}\to 1-e^{-2L}\le2L\), with \(L\le R(\log x+1)\) for \(x>2\) as proved above. At fixed \(\eta,s\), after the dimension limit, division of (7)'s normalized bound by \(R_n\log x_n\) thus gives limsup at most \(1/s\) if \(m_n=o(\log x_n)\) and \(\gamma_n\to0\). There is no comparison needed between \(K_n-1\) and \(R_n\log x_n\). The same successive limits in \(s,\eta\) give the coefficient \(\pi/4\).

If every entered group requires at least \(q\ge2\) probes, (7) also gives a case with overlap bounded away from orthogonality. Use \(a'=1/q\) in place of \(a\) in the common envelope and all subsequent bounds: \(M_F\preceq I\) alone gives \(M_F/l\preceq a'I\). With width as before and a uniform global condition bound \(K\), dividing (7) by \(dR_n\log x_n\) after the dimension limit gives limsup at most \((1/\sqrt s+\gamma\sqrt{2})^2\). Taking \(s\uparrow (1-\eta)/(2a')\), then \(\eta\downarrow0\), gives a lower risk coefficient of \(1/[2(1/\sqrt q+\sqrt{1-1/K})^2]\). For example, even at \(q=2\) and fixed \(K=257/256\) this exceeds \(\pi/4\), since \((1/\sqrt2+1/\sqrt{257})^2<(5/7+1/16)^2<7/11<2/\pi\).

**Scope.** Neither grouped result bounds an arbitrary encoder by grouping all its cells together: the subspace can have dimension \(d\), with \(w\) available cells and no large compulsory group cost. Even if all \(r\) probes are charged to that group, \(w/r\) grows faster than \(\log(w/r)\). Splitting the cells into many small groups instead need not give orthogonality or a well-conditioned joint Gram matrix. The unrestricted sparse lower coefficient proved here remains \(1/2\), not \(\pi/4\).

**Checks versus deductions.** The checker computes the finite search table from the trees and target values, and the four-cell extension by the source-subset recursion. It checks the density-bound constants, the two-dimensional common matrix envelope for every pair of two-sign predicates and either branch refinement decision, the interleaved-tree variance identity for a switching and returning reader, and the contraction score decomposition on rational examples. It also checks superset multiplicities, replay, rectangle products, effective-count optimization, and the previous independence score test on small instances. Finite orthant packet tests check the conditional-mean and second-moment calculation, including a genuinely answer-dependent choice of subspace. The prior integrals, Gaussian moments, score algebra and binomial comparisons are checked with rational arithmetic. The Gaussian integral inequalities and the two ordered limits are analytic arguments above, not numerical estimates.
