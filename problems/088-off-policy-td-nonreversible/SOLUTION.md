# Removing detailed balance from the discount condition

**Question (unnumbered, §5, “Conclusion and Discussion”, arXiv:2510.25514v1).** The broad question in §1 is: “In this paper we address the open question as to how small the discount factor should be to achieve convergence.” The specific extension left open in §5 is (line wrapping and mathematical typography restored):

> In Remark 1, we have already shown that our results also hold if the original Markov chain is not reversible, but still satisfies $p_{ij}>0\iff p_{ji}>0$ for any $i,j\in\mathcal S$, i.e., the reverse transition always exists. It is worth investigating to extend our result to the case where the perturbed chain is also not reversible, and instead satisfies the assumption that the reverse transition exists. This extension requires changing our analysis and it seems to lead to a more complex result as we can no longer use the definition of reversibility to rewrite the terms in the sum mentioned above. As a result, we would have to add correction terms to account for this, which may in turn change the bound on $\gamma$.

There is no numbered conjecture that the *same* bound holds, as distinct from the proposed test in `problem.md`. I checked Theorem 2, Remark 1, Lemma 1 and the paragraph following it, the two applications in §4, the remainder of §5 and Appendices A–C. Lemma 1 already works without reversibility but uses the stationary incoming masses $(\hat qP)_i$; the conversion to the transition-ratio bound in Appendix B, (88), uses detailed balance of **the perturbed chain**. Appendix C treats the simple random walk. Neither the applications nor the appendices give a nonreversible replacement in terms of transition ratios.

**Result.** The unchanged guarantee $\gamma<2/(1+c)$ fails already on three states with identical transition ratios, but $\gamma<2\sqrt{cD}/(1+cD)$ guarantees almost-sure convergence, where $D$ is the largest oriented simple-cycle product of the perturbed transition ratios (including 1 in the maximum).

## Setting

On $\mathcal S=\{1,\ldots,n\}$ let $P,\hat P$ be finite irreducible aperiodic row-stochastic matrices. Keep (8): their positive entries have the same support $E$; assume $(i,j)\in E\iff(j,i)\in E$. On $E$ define $\rho_{ij}=p_{ij}/p_{ji}$ and $\hat\rho_{ij}=\hat p_{ij}/\hat p_{ji}$. Fix $c\ge1$ with $1/c\le\hat\rho_{ij}/\rho_{ij}\le c$ on $E$. Write $d=\hat q$ for the unique stationary probability row of $\hat P$ and $Q_d=\operatorname{diag}(d)$; irreducibility gives $d_i>0$. Reversibility means $d_i\hat p_{ij}=d_j\hat p_{ji}$ on every edge for the perturbed chain (likewise with its own stationary law for the original chain).

In the paper's sampling model, the current state $i=\hat S_t$ evolves by $\hat P$, but the TD successor $j=S'_t$ is drawn from $P(i,\cdot)$, **not** necessarily the next behavior state. The pair process has kernel (50), $K((i,j),(k,l))=\hat p_{ik}p_{kl}$. The discount is $0<\gamma<1$, the reward is a real vector $r$, and the real feature matrix $\Phi$ has linearly independent columns and rows $\phi_i^T$. The value approximation is $\Phi w$. TD adds $\alpha_t(G_{ij}w_t+h_{ij})$ to $w_t$, with $G_{ij}=\phi_i(\gamma\phi_j-\phi_i)^T$, $h_{ij}=r_i\phi_i$. Steps are positive, nonincreasing, with $\sum_t\alpha_t=\infty$ and $\sum_t\alpha_t^2<\infty$. Under the stationary pair law $d_i p_{ij}$ the means, by summation, are
\[
 A=\Phi^T Q_d(\gamma P-I)\Phi,\qquad b=\Phi^T Q_d r.
\]
Negative definite here means $u^TAu<0$ for every nonzero real $u$, not that $A$ is symmetric. The projected Bellman error is $\|\Pi_d(r+\gamma P\Phi w)-\Phi w\|_d$, where $\|x\|_d^2=x^TQ_dx$ and $\Pi_d$ is orthogonal projection onto the column space in this inner product. The error vanishes exactly when the residual $r+\gamma P\Phi w-\Phi w$ is orthogonal to all columns, i.e. $Aw+b=0$.

## Why an uncorrected extension fails

In clockwise order $1,2,3,1$, take
\[
 \hat P=\tfrac18\begin{pmatrix}2&4&2\\2&2&4\\4&2&2\end{pmatrix},\qquad
 P=\tfrac18\begin{pmatrix}4&2&2\\1&3&4\\4&2&2\end{pmatrix}.
\]
Only the two directions of the first edge have been halved, with the freed mass put on the two diagonals. All entries are positive, and each row sums to one, so the support, irreducibility and aperiodicity requirements hold. In both chains all clockwise ratios are 2, all reverse ratios are $1/2$, and loops have ratio 1. Thus $c=1$ works, but neither chain is reversible: under detailed balance the ratios around the triangle would telescope to 1, not 8. The columns of $\hat P$ sum to one, so $d=(1,1,1)/3$.

Use the single nonzero feature $x=(9,8,8)^T$, $r=(1,1,1)^T$, and $\gamma=418/419<1=2/(1+c)$. Direct multiplication gives $x^Tx=209$ and $x^TPx=419/2$. Thus the scalar $A=(\gamma x^TPx-x^Tx)/3$ is zero, whereas $b=25/3$. Not only does strict negativity fail: there is **no** zero-PBE parameter.

In fact take $\alpha_t=1/(t+1)$ (harmonic sum divergent, squared sum finite). No finite limit is possible almost surely. To see this, put $H_N=\sum_{t<N}\alpha_t$. The pair chain on $E$ here is strictly positive, so by the finite-state ergodic theorem the ordinary sample means of $G_{ij},h_{ij}$ along it converge almost surely to $0,b$, respectively. The same holds for the means weighted by $\alpha_t/H_N$: if $s_k$ are partial sums of a centered sequence with $s_k=o(k)$, summation by parts gives the weighted sum $s_N/N+\sum_{k=1}^{N-1}s_k/[k(k+1)]$, which is $o(H_N)$ (on any tail with $|s_k|\le\epsilon k$ the tail sum is at most $\epsilon H_N$ in absolute value). On any such path with $w_t\to w$ finite, the weighted mean of $G_{ij}(w_t-w)$ tends to zero since $G$ is bounded, the summand tends to zero and the normalized weight of every finite prefix tends to zero. Summing the updates therefore gives $(w_N-w_0)/H_N\to 0\cdot w+b=b$, impossible for bounded $w_N$.

Three is minimal in number of states: one state satisfies detailed balance trivially, and on two states stationarity in the first coordinate gives $d_1\hat p_{12}=d_2\hat p_{21}$ after cancellation of $d_1\hat p_{11}$. Thus on smaller spaces the reversible-perturbation theorem still applies.

## Cycle correction

Define $D$ as the maximum of 1 and $\prod_{(i,j)\in C}\hat\rho_{ij}$ over directed simple cycles $C$ in $E$ (no repeated vertex before returning to the start). Loops and two-step reversals contribute 1. This finite quantity needs no stationary-distribution calculation. If $\hat P$ is reversible, $\hat\rho_{ij}=d_j/d_i$ so $D=1$.

**Stationary-flow bound.** For every $(i,j)\in E$, the two positive flows $F_{ij}=d_i\hat p_{ij}$ and $F_{ji}$ have ratio between $1/D$ and $D$. Indeed $F$ has equal total inflow and outflow at each vertex by stationarity. Hence the directed excess $J_{ij}=\max(F_{ij}-F_{ji},0)$ is also balanced, since $J_{ij}-J_{ji}=F_{ij}-F_{ji}$. If $F_{ij}>F_{ji}$, let $U$ be the vertices reachable from $j$ by positive excess, including $j$. No positive excess leaves $U$, so none enters (sum the balance equations over $U$). The positive edge $i\to j$ thus forces $i\in U$. A shortest such path from $j$ to $i$ has no repeated vertex; closing it by $i\to j$ makes a simple cycle. Every forward-to-backward flow ratio on it exceeds one, so their product bounds $F_{ij}/F_{ji}$ from above. In the product all factors $d_k$ cancel, leaving precisely a cycle product bounded by $D$. Reverse the edge for the case $F_{ij}<F_{ji}$; equality, including any loop, is immediate.

**Quadratic-form bound.** Set $L=cD$. For $M_{ij}=d_i p_{ij}$, on each positive edge
\[
 t=\frac{M_{ij}}{M_{ji}}=\frac{F_{ij}}{F_{ji}}\frac{\rho_{ij}}{\hat\rho_{ij}}\in[1/L,L].
\]
Consequently $(M_{ij}+M_{ji})/(2\sqrt{M_{ij}M_{ji}})\le (1+L)/(2\sqrt L)=:s$, since $\sqrt t+1/\sqrt t$ is invariant under inversion and increasing for $t\ge1$. For any real $x$, exchange indices in half the sum and use $2ab\le a^2+b^2$:
\[
 x^TQ_dPx\le\sum_{(i,j)\in E}\tfrac{M_{ij}+M_{ji}}2 |x_i x_j|
 \le s\sum_{(i,j)\in E}\tfrac{M_{ij}x_i^2+M_{ji}x_j^2}2
 =s x^T Q_dx.
\]
The omitted entries and their reverses are zero; the last equality uses the row sums of $P$. With $x=\Phi u$ and $u\ne0$, full column rank and $d_i>0$ give $x^TQ_dx>0$. Now $u^TAu\le(\gamma s-1)x^TQ_dx<0$ under the claimed strict bound. For $D=1$ this even gives $2\sqrt c/(1+c)$ rather than $2/(1+c)$.

For clarity, the cycle bound is **sufficient**, not asserted sharp. For a fixed pair of chains the exact condition for negativity *for every full-column-rank feature matrix* is $\gamma<1/\lambda$, where
\[
 \lambda=\max_{x^TQ_dx=1} x^T Q_d P x.
\]
Indeed this maximum exists by compactness and is at least 1 by taking the all-ones vector. The form bound proves $\lambda\le s$. Below $1/\lambda$ the defining inequality gives strict negativity, while at or above $1/\lambda$ a maximizing vector as a single feature gives $A\ge0$. This does not say that negativity is necessary for convergence with any particular set of features.

## From negativity to convergence

We apply the paper's stochastic approximation Theorem 1: for the stated steps, a Markov-driven affine update with a unique stationary law, finite stationary means $A,b$, and negative definite $A$ converges almost surely to the unique root of $Aw+b=0$ provided the conditional mean deviations of its two coefficients are summable uniformly in the initial state and its moment condition (20) holds (here one may take its bounding function identically one). These remaining conditions do not use reversibility; here are the checks.

After $t\ge1$ steps from $(i,j)$ the pair law at $(k,l)$ is $(\hat P^t)_{ik}p_{kl}$ by the kernel formula. Its stationary law is unique: its first marginal must be $d$ and the conditional successor law after one step is $P(k,\cdot)$. Let $m$ be the first positive power index for which $\hat P^m$ is strictly positive (finite irreducible aperiodic chain), and $\eta=n\min_{ik}(\hat P^m)_{ik}/2$. Each row of $\hat P^m$ is $\eta$ times the uniform row plus $1-\eta$ times a probability row. For any probability rows $u,v$, this decomposition gives $\|(u-v)\hat P^m\|_1\le(1-\eta)\|u-v\|_1$: the uniform part cancels and stochastic multiplication cannot increase that norm by the triangle inequality. Thus the distance from the stationary row at time $t$ is at most $2(1-\eta)^{\lfloor t/m\rfloor}$. The pair law has the same bound for $t\ge1$ by its conditional formula, and at $t=0$ the bound 2 holds for any two probability laws. For either coefficient $f=G,h$, the sum over $t\ge0$ of the norms of conditional mean deviations is therefore at most $2\max_E\|f\|\,m/\eta$, finite on the finite state space. Condition (20) with constant function one holds with $\mu_g=1$ for every $g>1$. Theorem 1 now applies, and negativity implies nonsingularity, so the limit is the unique zero-PBE parameter as claimed.

**Exact checks.** `check.py` checks the two explicit kernels, support, stationarity, cycle products, ratios, feature products, discount, and both affine coefficients from the pair law. It exhausts a small positive rational grid of kernels up to three states and checks the flow and quadratic-form bounds on that grid (the latter on a finite integer feature grid). It uses squared rational inequalities, not rounded roots. The general cycle, quadratic-form and convergence arguments above do not rely on enumeration.
