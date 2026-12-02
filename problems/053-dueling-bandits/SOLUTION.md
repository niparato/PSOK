# Known-horizon gap-weighted strong regret

**Question (Section 7, “Limitations and Future Work”, item (i), no conjecture number; typography restored):**

> (i) For a known horizon $H$, we conjecture that relaxing the BAI objective in TREEASCENT to a coarse capture pass followed by direct incumbent-versus-challenger verification attains gap-weighted strong regret $O(N\Delta^{-2}\log(1/\Delta))+O(\sum_{i\ne a^\star}\log H/\Delta_i^\star)$. Proving this requires controlling the cost incurred while the incumbent is incorrect.

**Result.** A budgeted tree capture with a one-sided qualification screen, followed by direct verification, attains the conjectured expected regret without gap inputs, even with the minimal winner gap in place of the global gap.

**Model and source check.** In Section 2 the unknown matrix on $N\ge2$ arms has $0<p_{ij}<1$ and $p_{ij}=1-p_{ji}$. Given the past and the chosen ordered pair, the first arm's win is a fresh Bernoulli outcome of mean $p_{ij}$. Write $w=a^\star$ for the Condorcet winner (it beats each other arm with probability strictly above $1/2$), $d_i=\Delta_i^\star=p_{wi}-1/2$, so $d_w=0$, and $D=\Delta^\star=\min_{i\ne w}d_i$. The paper's Assumption 1 also requires $\Delta=\min_{i\ne j}|p_{ij}-1/2|>0$. BAI means best-arm identification (output the winner at a specified error probability). Here the performance criterion is the **expected sum** through the known positive integer horizon $H$ of the Remark 1 loss $(d_i+d_j)/2$. Self-comparisons are allowed, cost $d_i$ for $(i,i)$, and give no information. No order among nonwinners is assumed. Unlike `problem.md`, the section is 7, not 8, the global gap includes nonwinner pairs, and the weight is an average, not a maximum.

I checked the regret statements in Sections 4–5, the experiments in Section 6, the future-work paragraph, and the appendix topics and regret statements after it. Appendix A discusses other policies (in particular Versatile-DB already has an arm-dependent rate); B–C analyze pair tests and identification, D.3 compares losses, E proves binary strong-regret bounds and a homogeneous-gap lower bound, F assumes gap information, G treats a weak-regret obstruction, H reports experiments and I discusses societal impact. Neither the binary upper bounds nor their weighted-loss conversions give (i) for the proposed tree capture and verification architecture. It is the architecture, not the bare existence of some policy with the rate, that matters here.

## Policy

Use base-two logarithms below and $L=\lceil\log_2(2H)\rceil$. Every instruction stops at the horizon, including in mid-test. Fix an order of arms and break majority ties in favor of the left child. Use phases $k=1,2,\ldots$, with guess $g=2^{-k}$. A failed phase starts the next one; all data are fresh except the explicitly retained verification counts.

1. **Capture.** Put the arms in a full balanced binary bracket of least power-of-two capacity at least $N$, padding by byes. A bye advances its opponent without sampling (two byes give a bye). At each real match at height $h$ above the leaves (first round $h=1$), advance the majority winner of $(h+6)/g^2$ duels. Take the root representative $c$. This computes the sibling-block tournaments and ancestor merges of a TREEASCENT pass: processing the internal nodes bottom-up yields exactly those matches. We use budgeted majorities instead of sign tests; an unresolved nonwinner match need not be accurately decided.
2. **Qualify the capture.** For each $j\ne c$ in order, take fresh batches of $(c,j)$ duels, numbered $r=1,2,\ldots$ starting anew at each $j$, of sizes $m_r=2(4k+r)/g^2$. Pass that challenger as soon as *one batch* has win fraction at least $1/2+g/2$ for $c$. If all challengers pass, go to step 3. Allow at most $1536Nk/g^2$ duels for this whole screen; if a necessary batch would exceed this budget, fail the phase. Thus steps 1–2 make a coarse pass that can abstain, not a high-confidence BAI call.
3. **Verify directly.** For each ordered $(c,j)$, $j\ne c$, retain its step-3 win count $S$ and sample size $n$ across phases, initially zero. Permanently certify this pair as soon as $n>0$, $S/n>1/2$, and $n(S/n-1/2)^2\ge2L$. Visit the challengers in order, skipping certified pairs; draw direct duels until certified, allowing up to $8L/g^2$ **new** duels per challenger this phase. If still uncertified at this cap, fail the phase. When all are certified, self-play $c$ for the remainder. Nothing from the preliminary screen is counted toward a certificate.

## Estimates for one phase

We use the following elementary one-sided concentration bound in either direction: for $m$ independent Bernoulli draws of common mean $p$ and any $x>0$, the chance of a sample mean at least $x$ away in the specified direction is at most $\exp(-2mx^2)$. Indeed the log moment generating function of one centered draw vanishes with its first derivative at zero; its second derivative is $q(1-q)\le1/4$ for the exponentially tilted Bernoulli parameter $q=pe^t/(1-p+pe^t)$. Integration twice gives the bound $t^2/8$ on the log moment generating function. Multiply moment generating functions and apply Markov's inequality with $t=4x$ or $-4x$. Below $e^{-u}\le2^{-u}$ for $u\ge0$.

The capacity is less than $2N$, hence the number of capture duels is at most $(2N/g^2)\sum_{h\ge1}(h+6)2^{-h}=16N/g^2$. If $g\le D$, conditional on any past in which $w$ is still in the bracket, its loss probability in a played match at height $h$ is at most $e^{-2(h+6)}\le2^{-(h+6)}$ (count even ties against it). A bye has zero loss probability. Summing over its path bounds the probability of $c\ne w$ by $1/64$. Such completion probabilities refer to fresh draws even if one imagines continuing the preliminary pass beyond the horizon; actual truncation can only prevent entry to a later phase.

If $c\ne w$, **at any guess** the chance of qualifying it is at most $g^4$, conditional on the capture history. It must pass against $w$, for which the true mean of $c$ is below $1/2$. At batch $r$ the one-sided bound at $x=g/2$ gives at most $2^{-(4k+r)}$, conditionally if reached. Sum over $r$; no union over challengers is needed. Conversely if $c=w$ and $g\le D$, the probability of failing a single batch for any challenger is at most the same bound, hence at most $1/2$. In a screen without budget limit the expected samples at a challenger are therefore at most
\[
 \sum_{r\ge1}2^{1-r}m_r=(16k+8)/g^2\le24k/g^2.
\]
This also proves almost sure completion. By addition and Markov's inequality the probability the total would exceed the screen budget is at most $24/1536=1/64$. Using one **total** budget avoids requiring every challenger to succeed on its first batch. Thus at any phase start with $g\le D$ the chance of not obtaining a qualified $w$ in the untruncated preliminary pass is at most $1/32$. Pathwise the pass costs at most $1552Nk/g^2$ samples, irrespective of gaps or output.

## Horizon-confidence event and accounting

We prove, writing $A=\sum_{j\ne w}1/d_j$, that
\[
 \mathbb E R_H^{\rm str,gw}\ \le\ 40000 N D^{-2}\log_2(1/D)+24L_0 A,\qquad L_0=\log_2 H.
\]
If $H<N$ (including $H=1$), total loss is at most $H/2$, already covered by the first term since $0<D<1/2$. Hence take $2\le N\le H$.

Realize the step-3 observations by an independent stream of Bernoulli draws for each ordered pair, independent also of the fresh preliminary draws. Using the next unused draw whenever called gives exactly the model's conditional laws. A bad prefix has $|S/n-p_{cj}|\ge\sqrt{2L/n}$ at a positive stream index $n\le H$. By the two one-sided bounds and the union bound over at most $H^3$ pair-indices, the probability of any bad prefix is at most $2H^3 e^{-4L}\le 2H^3/(2H)^4\le1/H$. For accounting only, stop at the first observed bad prefix, charging its duel but no further cost. The expected discarded cost is at most $1/2$. This stopping convention does not condition future preliminary draws on a good event.

Before such stopping, a certificate implies $p_{cj}>1/2$ (the deviation is strictly less than the radius). Consequently only $w$ can enter self-play. For $c=w$, certification against $j$ occurs no later than the sample taking its cumulative count to $n_j=\lceil8L/d_j^2\rceil$, if reached without stopping: then $\sqrt{2L/n_j}\le d_j/2$ and $S/n_j-1/2>d_j-\sqrt{2L/n_j}\ge\sqrt{2L/n_j}$. Even including a last bad draw, no more than $n_j$ samples of that stream are charged, since an earlier good crossing permanently stops sampling. Their total loss over all phases is at most $\sum_{j\ne w}n_j d_j/2\le(4L+1)A$. In particular when $g\le D$, the per-visit cap is an integer at least $n_j$ for every challenger, so a qualified $w$ cannot fail verification and start another phase in the stopped process.

For a wrong incumbent we need no information about any nonwinner gap. Conditional on reaching phase $k$, wrong qualification has probability at most $g^4$, and step 3 then spends at most $8NL/g^2$ duels. Loss per duel is at most $1/2$, in particular at most one. Even summing without a phase-reach discount gives wrong verification cost in expectation at most $8NL\sum_{k\ge1}4^{-k}=8NL/3$. This is why both qualification and the verification cap are used: one limits the chance of an expensive wrong comparison, the other limits its cost even at a tie.

It remains to charge the preliminary passes. Let $K$ be the first $k$ with $2^{-k}\le D$. At and after $K$, conditional on any live phase start, reaching the next phase requires failure to obtain a qualified $w$ in steps 1–2: otherwise verification succeeds or the horizon or the accounting stop intervenes. The conditional probability is at most $1/32$. Induction gives reach probability at most $32^{-s}$ at $K+s$. Since each sampled round costs at most one, the preliminary cost is bounded in expectation by $1552N$ times
\[
 \sum_{k=1}^K k4^k+4^K\sum_{s\ge1}(K+s)8^{-s}
 \le K4^K\left(4/3+\sum_{s\ge1}(1+s)8^{-s}\right)<3K4^K.
\]
Here the latter series is $15/49$ by the geometric series and its derivative (the same identities give the earlier series sums). Also $K\le1+\log_2(1/D)\le2\log_2(1/D)$ and $4^K<4/D^2$. The preliminary cost is thus at most $37248ND^{-2}\log_2(1/D)$. Rounding the coefficient to $40000$ absorbs the discarded cost $1/2$. Finally $A\ge2(N-1)\ge N$, so $(4L+1)A+8NL/3\le8LA\le24L_0 A$, using $L\ge1$ and $L\le2+\log_2 H\le3\log_2 H$. This proves the display. Since $0<\Delta\le D<1/2$ under Assumption 1, replacing $D$ by $\Delta$ only increases its first term; changing log base costs a constant. Positivity of the global gap was needed only for this last formulation, not for the policy or its analysis.

**Exact checks.** `tools/check.py` checks the series and budget arithmetic, bracket capture distributions on small preference matrices (including byes, heterogeneous gaps, ties and cycles among nonwinners), batch tails and verification boundaries. It also sums full small two-arm horizon experiments over their Bernoulli histories, grouping identical counts, with both winner labels. These are finite checks of the ingredients and regret accounting, not a numerical extrapolation to arbitrary instances; the latter follows from the probability bounds above.


Source: Tree-Guided Identify-Then-Exploit: A Unified Framework of Best Arm Identification and Regret Minimization for Dueling Bandits, arXiv:2606.01799v2, Section 7.
