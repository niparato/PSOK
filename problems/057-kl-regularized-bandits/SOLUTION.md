# One logarithm suffices in expectation

Source: arXiv:2603.02155v2.

**Question.** The general question in §1 of Ji et al., arXiv:2603.02155v2, is “What is the exact regret of online learning with KL-regularized objectives?” The specific open direction here is **unnumbered**, §5, p. 10 (after Remark 5.4). Verbatim, restoring math spacing and line wraps:

> Remarkably, a $\log T$ gap remains between the upper bound in Theorem 4.2 and the lower bound in Theorem 5.3. We conjecture that this gap primarily arises from the high-probability nature of Theorem 4.2: the analysis requires a union bound over all $T$ rounds, which introduces an additional $\log T$ factor. Closing this gap, potentially through an expected-regret analysis of minimax-optimal bandit algorithms such as MOSS (Audibert and Bubeck, 2009) in the KL-regularized setting, remains an interesting direction for future work.

The precise lower-bound logarithm in Theorem 5.3 is $\log(T/(\eta^2 K))$, not uniformly $\log T$ as suggested by the supplied problem summary. Theorem 4.2 is a high-probability bound. I checked the later material in the supplied paper text: §6 explains the lower bounds, §7 and Appendix A give simulations, §8 explicitly lists the gap as open, Appendices B and C prove the stated bounds, and D collects auxiliary lemmas. In particular (B.1) charges a squared confidence radius even at high counts; (C.7) sums inverse time steps. Neither is the expected upper bound below.

**Result.** A bonus that switches off at high pull counts gives expected KL-regularized regret at most $\eta K(19+26\log_2 T)$, closing the extra $\log T$ in the expected upper rate throughout $0<\eta\le\sqrt{T/K}$.

### Model and algorithm

Let $T,K\ge1$ be integers, $r_a\in[0,1]$ the unknown means, $q=\pi_{\rm ref}$ any known probability vector on the $K$ arms, and $\eta>0$. At each round the learner chooses a history-dependent policy $p$, draws $A\sim p$, and sees $r_A+\epsilon$. We use the stochastic bandit meaning of the paper's centered 1-sub-Gaussian noise: given the past and the current action, $\mathbb E e^{\lambda\epsilon}\le e^{\lambda^2/2}$ for every real $\lambda$ (in particular, independent arm reward draws with this noise law suffice). The objective is $J(p)=\sum_a p_a r_a-\eta^{-1}\mathrm{KL}(p\|q)$, where $\mathrm{KL}(p\|q)=\sum_{a:p_a>0}p_a\log(p_a/q_a)$, infinite for positive mass outside the support of $q$. All policies below are supported on that support. Write $p_v(a)=q_a e^{\eta v_a}/Z_v$, $Z_v=\sum_a q_a e^{\eta v_a}$. Substitution gives $J(p)=\eta^{-1}(\log Z_r-\mathrm{KL}(p\|p_r))$. KL is nonnegative by $-\log z\ge 1-z$ applied to $p_r(a)/p_a$ on the positive entries of $p$. Thus $p_r$ is optimal. The random pseudo-regret is $R_T=\sum_{t=1}^T[J(p_r)-J(p_t)]$. Logs without a base are natural.

Set $L=\lceil\log_2(2KT^2)\rceil$. At the start of each round form one index $u_a$ per arm using its number $n$ of **past** pulls and, for $n>0$, its empirical mean $m$. Write $[z]=\max(0,\min(1,z))$ and $b_n=\sqrt{2L/n}$. Play $p_u$, with indices as follows:

* $n=0$: use $u_a=1$.
* $0<n<2L\eta^2$ (early): use $u_a=[m+b_n]$.
* $n>0$, $n\ge 2L\eta^2$ (late): use $u_a=[m]$.

Late play needs **accuracy only to within $1/\eta$** to convert its actual squared error into a regret bound. Retaining the optimism bonus there would charge $L/n$ even on histories where the empirical squared error is much smaller.

### Two estimates for the policy loss

For any $u\in[0,1]^K$, let $d_a=u_a-r_a$, $x_a=\eta d_a$ and write $P f=\sum_a p_u(a)f_a$. The exact loss $D=J(p_r)-J(p_u)$ satisfies
\[
 \eta D=P x+\log P e^{-x}\le P g(x),\qquad g(x)=x+e^{-x}-1.
\]
Indeed $P e^{-x}=Z_r/Z_u$ and the inequality is $\log y\le y-1$. For $x\ge0$, $g(x)\le x$ and $g(x)\le x^2/2$; the latter follows from $g(0)=g'(0)=0$ and $g''(s)=e^{-s}\le1$ on $[0,x]$. For $|x|\le1$, the same second-derivative argument yields $g(x)\le 2x^2$ since $e\le 3<4$ (sum the exponential series using $j!\ge 2^{j-1}$ for $j\ge1$).

We will also need a loss cap **without** any accuracy condition: $D\le\eta/2$. Indeed $f(s)=\log P e^{-s d}$ has $f(0)=0$, $f'(0)=-P d$, and by twice differentiating its finite sum, $f''(s)$ is the variance of $d$ with probabilities proportional to $p_u e^{-s d}$. Since $|d|\le1$ by clipping and bounded means, that variance is at most $1$. Integrating twice to $s=\eta$ gives the cap by the exact loss identity.

### Counts under adaptive sampling

Fix an arm $a$ and integer $1\le n\le T$. Include the noise of a round only if the action is $a$ and its past count is less than $n$. Let $S,C$ be the sum of included noises and their count at the horizon. Then $C\le n$ and
\[
 \mathbb E S^2\le n,\qquad \Pr(C=n,\ |S|>\sqrt{2Ln})\le 2e^{-L}.
\]
For the first inequality the conditional mean noise is zero (Jensen and the mgf bounds for both signs as $\lambda\to0$). Its conditional second moment is at most one: use $1+\lambda^2\epsilon^2/2\le\cosh(\lambda\epsilon)$ and the two mgf bounds, then let $\lambda\to0$. The inclusion indicator is known after choosing the action and before seeing that noise. Thus in expanding the square the cross terms have zero expectation by conditioning there; the diagonal terms sum to at most $\mathbb EC$. For the second inequality the process $\exp(\lambda S_s-\lambda^2 C_s/2)$, with partial sum and count through round $s$, has final expectation at most its starting value $1$ by iterating the same conditioning and the mgf bound. Use $\lambda=\pm\sqrt{2L/n}$; on the indicated upper or lower tail with $C=n$ the respective exponential exceeds $e^L$. This argument does not treat an adaptively selected sample size as independent of its empirical mean.

Let $G$ be the event that every reached positive count of every arm has $|m-r_a|\le b_n$. At count $n$ the sum of the first $n$ noises, if reached, is exactly the $S$ just analyzed. A union bound gives $\Pr(G^c)\le 2KT e^{-L}\le 1/T$ since $e\ge2$ and $2^L\ge2KT^2$.

### Summing the charges

On $G$, at each round $D\le P h$ with the following nonnegative charges $h_a$, defined from pre-action history even off $G$:

* At zero count take $h_a=\eta/2$: $0\le d_a\le1$ and $g(x_a)\le x_a^2/2$.
* At an early count take $h_a=2b_n$: optimism and clipping give $0\le d_a\le2b_n$ on $G$, and $g(x_a)\le x_a$.
* At a late count take $h_a=2\eta(m-r_a)^2$: projection cannot increase distance to $r_a$, so on $G$, $|x_a|\le\eta b_n\le1$. Now use the two-sided quadratic bound for $g$.

By the cap on $G^c$, dropping the good-event indicator from the nonnegative charges, and then conditioning on the past **without** conditioning on $G$, we get
\[
 \mathbb E R_T\le \eta/2+\mathbb E\sum_{t=1}^T h_{A_t}.
\]
Here $h$ is recomputed before each draw; $P h$ is precisely its conditional mean on that draw.

Each arm is charged at most once at each realized past count. Thus its zero-count charge is at most $\eta/2$. If the largest possible early count up to $T$ is $M$ (set $M=0$ if none), then $M\le2L\eta^2$. The total early charge per arm is at most
\[
 2\sqrt{2L}\sum_{n=1}^M n^{-1/2}\le 4\sqrt{2LM}\le 8L\eta,
\]
using the integral of $s^{-1/2}$ from $0$ to $M$; the empty sum also satisfies the bound. For a particular late count $n$, the charge is zero if pull $n+1$ never occurs and otherwise equals $2\eta S^2/n^2$. Its expectation is at most $2\eta/n$ by the stopped second-moment estimate, with no independence assumption about the next pull. Summing to $T$ only enlarges this bound. Put $H_T=\sum_{n=1}^T 1/n\le1+\log T$ by integration from $1$ to $T$. Combining the three charges and the failure cost gives
\[
 \mathbb E R_T\le \eta K(1+8L+2H_T).
\]
For $K\le T$, $L\le 2+3\log_2 T$ and $H_T\le1+\log_2 T$, proving the stated constants. For $K>T$ the cap already gives $\mathbb E R_T\le\eta T/2\le\eta K/2$. This includes $T=1$; zero reference probabilities require no exploration or charges. No step needs the regime restriction on $\eta$, so in particular the bound applies throughout the requested regime.

**Scope.** In comparison with Theorem 5.3, this gives the single-logarithmic minimax dependence on $T$ for fixed $K\ge2,\eta>0$. It is an expected upper bound for a modified algorithm, not a high-probability theorem at arbitrary confidence for the original Algorithm 1. It does not assert that $\log T$ and $\log(T/(\eta^2K))$ are comparable for parameters varying all the way to the regime boundary.

**Checks.** `check.py` enumerates finite bandit histories, forms the indices and Gibbs probabilities, bounds the exact loss identity from above using its log-tangent inequality, checks the three charges, stopped second moments and cumulative bound. It also checks the confidence budget, early sum and harmonic accounting on small parameter grids. All computations use integers or rational bounds, including for the few logarithms needed to specify the test temperatures. The analytic inequalities and the conditioning argument above, not finite enumeration, establish the theorem for arbitrary instances.
