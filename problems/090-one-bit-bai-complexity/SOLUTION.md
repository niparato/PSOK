# Exact instance-dependent expected query complexity of one-bit BAI

**Question.** Section 6, “Conclusion,” unnumbered future-work question (second item), verbatim:

> Second, our analysis currently relies on a K-arm worst-case lower bound, leaving the exact instance-dependent complexity of 1-bit BAI open.

The source is arXiv:2610.02771v2. Its question concerns instances (reward laws), not just vectors of mean gaps. Section 1.1 allows arbitrary measurable set queries, not only comparisons. I checked the results in Sections 3–5 and the appendix contents and proofs: Theorem 10 and Appendix C give gap-adaptive upper bounds (the gap bound is on a confidence event); Theorem 12 and Appendix D.1–D.3 use one common gap in the lower bound. Section 5 and Appendix F treat examples numerically; Appendices A, B and E concern localization, estimation and algorithm details. There is no matching pointwise expected-time value in those results. I use expected pulls, the cost in the paper’s lower bound, and keep its finite-confidence, positive-accuracy correctness requirement.

**Result and limitations.** No closed form or efficient algorithm is claimed, and the characteristic time for general reward laws as confidence tends to one is not given in closed form. At every admissible instance and every fixed positive accuracy and confidence parameter, the optimal expected number of queries is the limit of the finite matrix values below, with explicit two-sided additive error tending to zero; the formula uses only finitely many bin probabilities at each precision.

## Definitions and statement

There are \(K\ge2\) arms, with fresh independent rewards of law \(\nu_i\) when arm \(i\) is pulled, means \(\mu_i\), variances at most the known \(\sigma^2>0\), and supplied anchors \(c_i\) with \(|\mu_i-c_i|\le\sigma\). The largest mean is unique. At each pull the learner chooses the arm and a measurable subset of the real line before the draw, possibly at random using the past, and observes just the membership bit. An \((\varepsilon,\delta)\)-PAC procedure stops almost surely and returns an arm of mean at least \(\max_i\mu_i-\varepsilon\) with probability at least \(1-\delta\), **on the whole model**. Write \(C_\delta(\nu)\) for the infimum of its expected number of pulls at \(\nu\), holding \(\varepsilon,\sigma\) fixed. Write \(\log\) for the natural logarithm.

## The value for general laws

The formula is for the pointwise infimum just defined, not the cost of an algorithm allowed to assume the evaluation instance is true. Both sides use correctness on **all** instances. Fix the anchors, \(\sigma>0,\ \varepsilon>0,\ 0<\delta<1\); the evaluation law is \(P\). (For one arm just return it.) The ingredients may be large: the result determines query complexity, not computationally efficient planning. In particular it is not a gap-only equivalent or a KL formula valid only as \(\delta\to0\).

**A finite matrix from the inputs.** Let \(M=8\sigma^2/\varepsilon\), and define
\[
 D(\gamma)=K\left\lceil16 K M^2/(\gamma\varepsilon^2)\right\rceil,\qquad F=D(\delta/4).
\]
For precision index \(k=2,3,\ldots\), set
\[
 D=D(\delta/(4k)),\quad h=kD,\quad H=h+D,\quad
 n=\left\lceil\max(64,128kH/\delta,3kH^2)\right\rceil .
\]
Use normalized coordinates \(z=(x-c_j)/\sigma\) on arm \(j\); write \(m_j=E z\). The grid \(G=\{a/n:a\in\mathbb Z,\ -n^2\le a\le n^2\}\) has \(J=2n^2+1\) locations. The code \(v(z)\) is \(\lfloor nz\rfloor/n\) for \(|z|\le n\), and 0 otherwise. A *type* is a probability vector on \(G\) with denominator \(L=Jn^4\). Round any grid law to a type by flooring its counts after multiplication by \(L\), then adding one to each of the first few counts in increasing grid order until the sum is \(L\). Write \(p^*\) for the tuple of rounded code laws at \(P\). **This is the only input from the evaluation laws.**

Rows are pairs \((p,S)\), where \(p\) is a tuple of \(K\) types and \(S\subseteq\{1,\ldots,K\}\). Include the row under the following tests. For each arm write \(b_j=E_{p_j}v\). Require \(\operatorname{Var}_{p_j}v\le 1+6/n\) and form the interval \([l_j,u_j]\) of raw means \(c_j+\sigma m\) with \(|m|\le1,\ |m-b_j|\le4/n\); reject if empty. There must exist \(w\notin S\) and a real \(t\in[l_w,u_w]\) with
\[
 t>l_j+\varepsilon\quad(j\in S),\qquad
 t>l_j,\quad t\le u_j+\varepsilon\quad(j\notin S\cup\{w\}). \tag{R}
\]
This test is finite: for each \(w\) try the least of its upper bounds for \(t\). In fact (R) says **exactly** that some vector in these intervals has unique winner \(w\) and incorrect-arm set \(S\). For \(j\in S\) use \(l_j\); for a correct nonwinner use \(\max(l_j,t-\varepsilon)\), which is strictly less than \(t\) since \(\varepsilon>0\). Necessity follows from the same inequalities. In particular rounding has not decided any comparison of true means at the PAC boundary.

Columns are built recursively: at depth zero the choices are the \(K\) leaves labeled by recommendations; at each larger depth include these leaves and all nodes \((j,A,T_0,T_1)\) for \(j\in[K], A\subseteq G\) and two columns of the preceding depth. Use depth \(H\). This enumerates finite bit trees, **not** procedures observing the grid value. Compute two numbers for each column \(T\): \(e_{p,S}(T)\) and \(d_p(T)\). At a leaf \(i\) they are \(1\{i\in S\}\) and 0. At a node take child averages with weights \(1-p_j(A),p_j(A)\), and add 1 to the depth average only. Independence of fresh rewards gives respectively the output risk and expected pulls. A zero-pull decision is allowed; if one requires a first pull, omit leaves at the root only, throughout.

Let \(V_k\) be the following finite linear-program value (in particular there are no unknown reward laws, query sets on the real line, or stopping times in its specification):
\[
 \min_{y_T\ge0,\ \sum_T y_T=1}\ \sum_T d_{p^*}(T)y_T,
 \qquad \sum_T e_{p,S}(T)y_T\le\delta-\delta/(4k)\quad\text{for every included row}. \tag{V}
\]
All matrix entries are rational. Only the parameters enter the comparison tests and right hand side. The theorem is
\[
 \boxed{\quad V_k-(3F+1)/k\ \le\ C_\delta(P)\ \le\ V_k+1/k,\qquad C_\delta(P)=\lim_{k\to\infty}V_k .\quad} \tag{5}
\]
For example, to determine the cost to within a bracket of width \(\eta>0\), use just one matrix with \(k=\max(2,\lceil(3F+2)/\eta\rceil)\); convergence need not be judged empirically. Unlike a minimization over PAC algorithms, each term uses a known finite list of rational arrays, with no correctness oracle. One could even find the minimum by intersecting subsets of the bounding hyperplanes: a linear objective on a nonempty compact polytope has a minimizing vertex (from a minimum with deficient active rank, move along a direction annihilating the active constraints until another becomes active, without increasing cost). The optimal column mixture is a globally PAC procedure when implemented on code preimages as proved next. Equivalently, the feasible vertices form a menu of PAC procedures specified entirely by the known parameters; the evaluation laws only select the smallest of their cost entries. The mixture giving the smallest cost can depend on the instance *at which the infimum is evaluated*. There is no assertion that one mixture simultaneously minimizes every pointwise cost.

### Why the matrix has the right value

Use total variation (TV), the supremum of event-probability differences. We use these elementary comparisons: rounding a grid law costs at most \(J/L=1/n^4\) in TV since each count changes by at most one from its unrounded value. For finite laws one can couple by matching the smaller masses at each point and drawing from the residuals on the unmatched event; the unmatched probability is TV (sum of positive mass differences). Postprocessing a common value with common random coins cannot increase disagreement. If each fresh draw on matching histories can be coupled with mismatch probability at most \(s\), a common seed and a union bound up to depth \(H\) give output-risk difference at most \(Hs\) and expected-depth difference at most \(H^2s\). Indeed identical draws give identical decisions up to the first mismatch and both lengths are in \([0,H]\). We will give the needed couplings also for continuous laws.

**From admissible laws to rows.** For a normalized admissible draw \(Z\), \(E Z^2\le2\), \(|m|=|EZ|\le1\), \(E|Z-m|\le1\) by Cauchy–Schwarz. The tail \(|Z|>n\) has probability at most \(2/n^2\) and contributes at most \(2/n\) to \(E|Z|\), using \(|Z|\le Z^2/n\) there. Hence \(|Ev(Z)-m|\le3/n\). On the nontail the squared distance to \(m\) increases on coding by at most \(2|Z-m|/n+1/n^2\); on the tail the coded squared distance is \(m^2\le1\). After rounding, the mean changes by at most \(2n/n^4\) and the second moment about \(m\) increases by at most \((n+1)^2/n^4\), by the finite coupling. Thus the rounded mean differs from \(m\) by at most \(4/n\) and the rounded variance is at most
\[
 1+2/n+3/n^2+(n+1)^2/n^4\le1+6/n\qquad(n\ge64).
\]
The true incorrect set therefore supplies an included row. Implement a feasible column mixture by asking the real set \(\{x:v((x-c_j)/\sigma)\in A\}\). On any instance, compared with the rounded experiment its risk increases by at most \(H/n^4\le\delta/(4k)\); at \(P\) its cost increases by at most \(H^2/n^4\le1/k\). This proves the upper bound once feasibility is proved.

**From rows back to admissible laws.** This direction matters: a coarse grid on its own need not model arbitrary measurable queries, even at depth one. Fix the evaluation instance. For each arm and grid value \(v\), let the decoder draw a normalized value from the evaluation law conditional on the *nontail* bin for \(v\), using the point \(v\) instead if that bin has zero probability. This is restriction and normalization on a finite list of sets, and always gives a draw within \(1/n\) of \(v\). When fed the actual evaluation code law, it reconstructs the evaluation law up to a coupling error of \(2/n^2\): generate the original reward and reuse it on the nontail, drawing from the zero-bin decoder on the tail. With rounded input \(p^*\) the mismatch bound is \(2/n^2+1/n^4\) by the finite coupling.

For an arbitrary included row, choose means witnessing (R), normalized to \(m_j\). On one arm let \(W\) be its decoded type draw, \(b'=EW\). Then \(|b'-m_j|\le5/n\); its standard deviation is at most \(\sqrt{1+6/n}+1/n\le1+4/n\), using the triangle inequality for centered square-integrable variables and \(|W-v|\le1/n\). Repair this law by independently replacing the draw with probability \(\alpha=32/n\) by the point \((m_j-(1-\alpha)b')/\alpha\). The repaired law has **exact** mean \(m_j\) and variance
\[
 (1-\alpha)\operatorname{Var}(W)+(1-\alpha)(b'-m_j)^2/\alpha\le (1-32/n)(1+9/n)+25/(32n)\le1,
\]
where \((1+4/n)^2\le1+9/n\) for \(n\ge64\). Its discrepancy probability from the decoded type law is at most \(32/n\). Repair each arm separately and undo normalization: the result has the required anchors, variance, unique winner and incorrect set **exactly** \(S\); an arm exactly \(\varepsilon\) below the maximum remains correct. One need not repair near a tie by assuming the tie has a fixed margin.

**A horizon and a risk reserve.** There is a fallback of deterministic length \(D(\gamma)\) and risk at most \(\gamma\) on the whole model. On each arm independently draw a uniform threshold offset in \([-M,M]\) per pull; estimate the mean by the anchor plus the average of \(M(2Y-1)\), where \(Y\) indicates exceeding (or equaling) the threshold plus anchor. The conditional expectation of this signed bit given the reward is the centered reward clipped to \([-M,M]\). Its bias is at most \(E(X-c_j)^2/M\le\varepsilon/4\) and variance at most \(M^2\). Chebyshev and a union bound give all errors at most \(\varepsilon/2\) except with probability \(\gamma\); return a maximizer. In particular \(C=C_\delta(P)\le F\).

For any \(\xi>0\) take a PAC procedure costing at most \(C+\xi\) at \(P\). With probability \(1/k\) use the length-\(F\) fallback instead. This mixture's cost there is at most \(C+\xi+F/k\); globally its risk is at most \(\delta-3\delta/(4k)\). Interrupt it if still running after \(h\) pulls and finish with a fresh length-\(D\) fallback. Its global risk increases by at most \(\delta/(4k)\), **not** by an assumed uniform tail probability of the original procedure. At \(P\), Markov bounds the probability of interruption by \((C+\xi+F/k)/h\). The resulting procedure has depth at most \(H\), risk at most \(\delta-\delta/(2k)\), and expected cost at \(P\) at most \((1+1/k)(C+\xi+F/k)\).

**Simulating the interrupted procedure with finite bits.** Run its decisions internally. When it asks \((j,A)\), independently sample one decoder value for *each* \(v\in G\), convert to raw units, and query the subset of codes whose samples are in \(A\). Feed just the returned bit to the internal procedure. This is one query, not a disclosure of the code: conditional on the history and raw query, averaging over the new simulation coins gives precisely the bit distribution of a fresh decoded reward. All simulation coins can be sampled in advance independently of input draws. Fixing them, including the original seed, leaves a deterministic bit tree on the grid of depth at most \(H\); averaging gives a single column mixture for all rows. The decoder and the interrupted procedure are used only in the existence proof for this mixture, not as oracles in (V).

On row \((p,S)\) the simulation's risk of output in \(S\) is at most the interrupted procedure's risk on the repaired instance plus \(32H/n\le\delta/(4k)\) by the coupling. Thus the mixture is feasible. At \(p^*\) its depth average is at most the interrupted cost at \(P\) plus \(H^2(2/n^2+1/n^4)\le1/k\). Consequently
\[
 V_k\le(1+1/k)(C+\xi+F/k)+1/k.
\]
Let \(\xi\downarrow0\) and use \(C\le F\) and \(k\ge2\) to obtain the lower bound on \(C\) in (5). This proves the value formula without any discreteness, slack-variance or separation-from-the-accuracy-boundary assumption on \(P\).

## More explicit consequences on two families (previous result)

The general value trades simplicity for coverage. For comparison the following estimates and sharp asymptotic example explain why a sum of penalties in the gaps is not the answer at each law. Fix all anchors at zero, and means \(x_1=0,\ x_i=-d_i\ (2\le i\le K)\), where \(0<\varepsilon<\min_{i>1}d_i\) and \(d_i\le\sigma/4\). Put
\[
 J_i=\lfloor\log_2(\sigma/d_i)\rfloor,\qquad D_i=d_i+\varepsilon,\qquad f(s)=\log(1+s^2/\sigma^2).
\]
* There is an explicit instance with these means for which, for every \(0<\delta<1/4\),
\[
 C_\delta\ \ge\ \frac{\log(1/\delta)}{128}\sum_{i>1} J_i\frac{\sigma^2}{d_i^2}. \tag{1}
\]
* Let \(P_x\) instead give probability one to \(x_i\) on arm \(i\). Then
\[
 \lim_{\delta\downarrow0}\frac{C_\delta(P_x)}{\log(1/\delta)}=T,
 \qquad T=\min_{t\ge0}\Big\{\sum_{j=1}^K t_j:\quad
 t_1 f(a)+t_i f(D_i-a)\ge1\quad( i>1,\ 0\le a\le D_i)\Big\}. \tag{2}
\]
In particular
\[
 \frac14\sum_{i>1}\sigma^2/d_i^2\ \le T\le\ 16\sum_{i>1}\sigma^2/d_i^2;
\]
for \(K=2\), \(T=1/f(D_2/2)\). The upper bound in (2) is attained asymptotically by **one strategy not told the point locations or even that the arms are deterministic**. Equations (1) and (2) distinguish hardness somewhere on a gap profile from hardness everywhere on that profile.

## Information required for a wrong-answer alternative

For two model instances \(P,Q\) with the same inputs, suppose the output must be arm 1 under \(P\) to be correct, and arm 1 is incorrect under \(Q\). Suppose on arm \(j\) every set gives binary relative entropy at most \(h_j<\infty\) from \(P\) to \(Q\). Then, with \(N_j\) the stopped pull counts and \(0<\delta<1/4\),
\[
 \sum_j h_j E_P N_j\ \ge\ L_\delta:=(1-2\delta)\log((1-\delta)/\delta)\ \ge\ \tfrac14\log(1/\delta). \tag{3}
\]
Here and below infinite expected time is no obstruction to a time lower bound; we can assume it finite. To see the first inequality, include the learner's independent random seed and pad the transcript after stopping with a fixed symbol. Up to pull \(n\), conditional on the seed the likelihood ratio on a positive-probability bit path is the product of conditional bit probability ratios: all decisions agree on that path and pads have ratio one. Taking the \(P\)-expectation of the log product gives at most \(\sum_j h_j E_P N_j\) by successive conditioning. This entropy dominates the binary entropy divergence \(\mathrm{kl}(p_n,q_n)\) of the event “stopped by \(n\) and output 1”, with probabilities \(p_n,q_n\): apply Jensen's inequality to the convex function \(u\log u\) of the likelihood ratio under \(Q\) separately on the event and its complement (zero terms by limits). As \(n\to\infty\), the probabilities increase to \(p\ge1-\delta\) and \(q\le\delta\). In \(\mathrm{kl}(p,q)=p\log(p/q)+(1-p)\log((1-p)/(1-q))\) the value increases with \(p>q\) and decreases with \(q<p\) (derivatives \(\log[p(1-q)/(q(1-p))]\) and \((q-p)/(q(1-q))\)); endpoint values follow by limits. This gives \(L_\delta\), also if \(q=0\). The last bound uses \(1-2\delta\ge1/2\) and \(1-\delta\ge\sqrt\delta\). Also \(L_\delta/\log(1/\delta)\to1\).

## One hard law per gap, all on the same base instance

Use the paper's multiscale perturbation **separately** at each challenger's own resolution; arm 1 need not carry any perturbation. For a gap \(d\) and its \(J=\lfloor\log_2(\sigma/d)\rfloor\), use scales \(m=1,2,4,\ldots,2^{J-1}\). Set \(w_m=1/(Jm^2),\ e_m=d/(2Jm\sigma)\). On \(+m\sigma,-m\sigma\), put masses \(w_m/2+e_m,w_m/2-e_m\) for law \(P^+_d\); swap them for \(P^-_d\). The remaining mass goes at zero. Indeed \(J\ge2\), \(\sum_m w_m<4/(3J)<1\) by the geometric series, and \(m\le\sigma/(2d)\) implies \(e_m\le w_m/4\). The means are \(\pm\sum_m 2m\sigma e_m=\pm d\); the raw second moment is \(\sum_m(m\sigma)^2 w_m=\sigma^2\). Thus both variances and zero anchors are valid.

For any set let \(p,q\) be its probabilities under minus and plus, replacing the set by its complement if necessary so \(q\le1/2\) (relabeling bits costs no information). If no scale is split, the probabilities agree. Otherwise let \(m_0\) be the smallest scale whose two points have different membership. Then
\[
 |p-q|\le\sum_{m\ge m_0}2e_m\le 2d/(J\sigma m_0),\qquad q\ge w_{m_0}/4.
\]
The first bound sums a geometric series; the second counts the included point. Hence \(q(1-q)\ge1/(8Jm_0^2)\). Using \(\log u\le u-1\) on the two terms of binary divergence gives \(\mathrm{kl}(p,q)\le(p-q)^2/[q(1-q)]\le32 d^2/(J\sigma^2)\). Constant bits have zero divergence by common support.

In the base take arm 1 constant zero, arm \(i>1\) of law \(P^-_{d_i}\). Change only arm \(i\) to \(P^+_{d_i}\); now arm 1 is more than \(\varepsilon\) below the unique maximum, whereas it was the only correct answer before. By (3), \(E_{\rm base}N_i\ge L_\delta J_i\sigma^2/(32d_i^2)\). These are counts under **one and the same** law, so adding them proves (1).

## Exact cost on point masses: converse

To change a constant arm at \(x\) to mean \(m=x+h\) for \(h\ne0\), keep mass \(q=\sigma^2/(\sigma^2+h^2)\) at \(x\), putting \(1-q\) at \(x+h/(1-q)\). The mean is \(m\), and the variance is \(h^2 q/(1-q)=\sigma^2\). For \(h=0\) keep the point mass. Any bit that occurs under the point mass occurs with probability at least \(q\) under the alternative, hence its divergence costs at most \(-\log q=f(h)\), including zero cost if unchanged.

Fix \(i>1\) and \(a\in[0,D_i]\). Change the means of arms 1 and \(i\) to \(-a\) and \(-d_i+D_i-a=\varepsilon-a\), respectively. All means remain strictly inside the zero-anchor box since \(D_i<\sigma/2\). A maximum is attained outside arm 1. Increase any maximizing arm's mean by \(\eta\in(0,\sigma/4)\); it stays in the box, is now uniquely optimal, and its advantage over arm 1 is strictly larger than \(\varepsilon\). Use the preceding laws for all changes from the original points. Applying (3) then letting \(\eta\downarrow0\) (continuity, finite expected counts) gives \(E N_1 f(a)+E N_i f(D_i-a)\ge L_\delta\). Thus \(C_\delta(P_x)\ge L_\delta T\).

Taking \(a=0\) forces \(t_i\ge1/f(D_i)\ge\sigma^2/D_i^2\ge\sigma^2/(4d_i^2)\), by \(\log(1+u)\le u\) and \(\varepsilon<d_i\). Summation gives the stated lower estimate for \(T\). The minimum exists: one feasible vector has \(t_i=1/f(D_i/2)\) for challengers and \(t_1=\max_{i>1}t_i\), since one of the two displacements is at least \(D_i/2\). The constraints are closed, and restricting the nonnegative objective to that feasible cost or less leaves a compact set. For \(0\le u\le1\), \(\log(1+u)\ge u/(1+u)\ge u/2\) by integration; applying this with \(u=(D_i/(2\sigma))^2\) gives the asserted factor 16 after including arm 1. For two arms the midpoint constraint gives \(T\ge1/f(D_2/2)\). Give each arm half this total: convexity on \([0,D_2]\) gives \((f(a)+f(D_2-a))/2\ge f(D_2/2)\), proving feasibility. Indeed \(f''(s)=2(\sigma^2-s^2)/(\sigma^2+s^2)^2\ge0\) there.

## Exact cost on point masses: achievable without knowing the laws

We describe a PAC procedure for \(\varepsilon>0\). Put \(B=\log(2/\delta)\), \(r=\lceil\sqrt B\rceil\). On each arm bisect \([c_j-\sigma,c_j+\sigma]\) for \(r\) steps, each time querying whether a fresh reward is at most the midpoint and keeping the indicated closed half. Call the resulting interval \(I_j=[l_j,u_j]\); its width is \(w=2\sigma\,2^{-r}\). **Do not assume** it covers a random arm's mean. Take \(b\) of largest midpoint (ties by lowest index), and let \(g_i=l_b-u_i+\varepsilon\) for \(i\ne b\).

If any \(g_i\le0\) go to the fallback below. Otherwise choose nonnegative integer counts of least total satisfying
\[
 n_b f(a)+n_i f(g_i-a)\ge B\qquad(i\ne b,\ 0\le a\le g_i). \tag{4}
\]
These counts exist by the half-displacement feasible vector argument above, scaled by \(B\) and rounded up. Ties can be resolved lexicographically; this rule is measurable since each minimum over splits can be taken as an infimum over rational fractions of \(g_i\) by continuity. It is a finite-dimensional design, not a statistical oracle: one can enumerate counts by total and test a split minimum at endpoints and all interior derivative zeros (clearing the positive denominators in the derivative gives a polynomial of degree at most three; an identically zero derivative gives a constant). Query membership in \(I_j\) on \(n_j\) new draws. If all are hits, return \(b\); otherwise use the fallback.

For any interval \(I\) at distance \(s\) from a mean \(m\), its probability is at most \(1/(1+s^2/\sigma^2)\). For \(s=0\) this is trivial; otherwise points in \(I\) satisfy \(Z\ge s\) for one of \(Z=X-m,m-X\). Markov's inequality for \((Z+\sigma^2/s)^2\) bounds this tail by \((\sigma^2+(\sigma^2/s)^2)/(s+\sigma^2/s)^2\), as claimed. Conditional on the pilot, if \(b\) is incorrect there is an \(i\) with \(\mu_i-\mu_b>\varepsilon\). Thus \((l_b-\mu_b)_++(\mu_i-u_i)_+\ge l_b-\mu_b+\mu_i-u_i>g_i\), where the positive part is the maximum with zero. Choose \(a=\min(g_i,(l_b-\mu_b)_+)\); the distances of \(\mu_b,\mu_i\) to their intervals are at least \(a,g_i-a\). Independence of new draws and (4) bound the chance of all hits by \(\exp(-B)=\delta/2\). This conditional argument needs no union bound over challengers.

For a self-contained fallback, let \(M=8\sigma^2/\varepsilon\). Independently per pull sample \(U\) uniform on \([-M,M]\), and from bit \(Y=1\{X\ge c_j+U\}\) form \(V=M(2Y-1)\). Given \(X\), its expectation is \(X-c_j\) clipped to that interval, by the length below \(X-c_j\). Its bias for \(\mu_j-c_j\) has absolute value at most \(E[(X-c_j)^2]/M\le2\sigma^2/M=\varepsilon/4\), since the excess outside the interval is bounded by the square divided by \(M\). Its variance is at most \(M^2\). Use \(n=\lceil32 K M^2/(\delta\varepsilon^2)\rceil\) fresh pulls per arm: Chebyshev gives error about the expectation exceeding \(\varepsilon/4\) with probability at most \(16 M^2/(n\varepsilon^2)\le\delta/(2K)\). Add anchors to sample averages and return a maximizer. Except with probability \(\delta/2\) all mean errors are at most \(\varepsilon/2\), so the recommendation is correct. This remains true conditional on reaching the fallback. All branches stop after finitely many draws, and total error is at most \(\delta\).

On \(P_x\) all pilot intervals contain their atoms (by the anchor guarantee and bisection), all verification queries hit, and for all sufficiently small \(\delta\) the largest midpoint is that of arm 1, since \(w<\min d_i\). Here \(D_i-2w\le g_i\le D_i\). With \(\lambda=1-2w/\min_{i>1}D_i>0\), every split of \(g_i\) is the corresponding proportional split of \(D_i\) scaled by \(g_i/D_i\ge\lambda\). Concavity of \(\log(1+u)\) for \(u\ge0\) gives \(f(\lambda s)\ge\lambda^2 f(s)\) for \(0\le\lambda\le1\). Thus for an optimizer \(t\) of (2), counts \(\lceil B t_j/\lambda^2\rceil\) satisfy (4). No fallback is used, and the total including pilot is at most \(Kr+BT/\lambda^2+K\). Since \(r/B\to0\), \(w\to0\), and \(B/\log(1/\delta)\to1\), this gives the upper limit in (2), completing the proof.

## Exact checks and scope

`check.py` is a finite sanity check, not a discretization used to infer (1) or (2). It builds the finite hard laws, enumerates all membership bits (all support subsets), checks moments, anchor/gap and alternative conditions, and verifies the rational chi-square bound that majorizes binary KL. It checks the point-mass changes including perturbed ties, tests the interval probability bound on their supports, enumerates small pilot paths and split grids, and checks the midpoint design and integer certification inequalities by products rather than floating-point logarithms. It also checks the arithmetic behind (3) and the fallback. The continuum of laws, splits, confidence parameters, adaptive transcripts and the limit are treated analytically above.

The question is a value problem rather than a proposed equality to falsify. The first follow-up search tested an obstruction: two indistinguishable noisy instances requiring incompatible answers. For two arms on \(\{-1,1\}\), zero anchors, \(\sigma=1,\varepsilon=1/2\) and quarter-grid masses (including deterministic endpoints), the checker filters by the model definitions. None of the 72 ordered pairs with disjoint correct sets among the 20 admissible instances agree on all bit laws. This finite search is not used to infer the value. As a small matrix test on this **restricted experiment only**, the checker exhausts the depth-one columns at risk budget \(3/8\): it verifies a mixture of cost \(1/2\) and a matching two-row lower certificate column by column. Further checks cover coding, row labels, decoder simulation, moment repair, coupling allowances and horizon arithmetic on rational examples. They do not enumerate the enormous precision-index matrices in (5); their certified error for all laws follows from the proof. Compared with the paper's worst-case lower bound and gap-adaptive confidence event, and with the previous two special families, (5) gives both sides at the same arbitrary law and confidence, albeit with no computational efficiency claim. Even the two-arm comparison here rules out a universal pointwise lower bound with the extra gap logarithm: take successively smaller gaps with \(\varepsilon=d_2/2\), comparing the high-confidence coefficients for each fixed gap.
