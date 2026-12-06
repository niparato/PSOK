# A linear mixing factor for the last iterate

Source: Yunxiang Li, Mark Schmidt, Reza Babanezhad, Sharan Vaswani, *Towards Parameter-Free Temporal Difference Learning*, arXiv:2603.02577v1.

**Question (unnumbered conjecture, Section 4.2, discussion of Theorem 4.12, p. 8).** With line breaks and displayed fractions typeset, the paragraph reads:

> Compared to previous works, one limitation of Theorem 4.12 is the extra term $\exp\left(\frac{m}{\log(1/\rho)}\right)\approx\exp\left(\frac{m}{1-\rho}\right)\approx\exp(m\tau)$, which induces an exponential dependence on the mixing time. This dependence is therefore weaker than the linear dependence in prior works. We conjecture that this worse dependence is an artifact of our analysis, and improving this is an important direction for future work.

The supplied paper is v1. I checked the remainder of Section 4.2, Section 5, the appendix contents and the later occurrences of the theorem: E.2 proves the bound *with* the exponential factor, and F gives schedule estimates, not an improved mixing bound. A–D concern auxiliary inequalities, mean-path and i.i.d. sampling.

**Result.** For the very schedule of Theorem 4.12, its last-iterate squared-error bound holds with a noise term proportional to $\max(1,\tau_{1/4})\log^2(T)/T$ rather than $\exp(m/\log(1/\rho))\log^4(T)/T$, and a polynomial (not exponential) sufficient horizon in the mixing time suffices.

### Setting and explicit bound

Write $P$ for the finite-state transition matrix of the fixed policy, $\mu$ for its stationary distribution. The chain is irreducible and aperiodic; the starting law is arbitrary. Equation (2) bounds the TV distance to $\mu$ at time $j$ from every starting law by $m\rho^j$, $m>0$, $0<\rho<1$. TV is half the sum of absolute probability differences. Definition 4.1 is $\tau_\delta=\min\{j\ge0:m\rho^j\le\delta\}$ (integer times); Eq. (3) uses $\tau_{\rm mix}=\tau_{\eta_0/[2(2+\lambda)T]}$. We only need $q=\max(1,\tau_{1/4})$. The feature matrix has rows $\phi(s)^\top$, full column rank, and $\|\phi(s)\|\le1$ (all norms Euclidean or induced). Put $\Sigma=\mathbb E_\mu[\phi\phi^\top]$, $\omega=\lambda_{\min}(\Sigma)>0$ by full rank and positivity of $\mu$. In stationary expectations of a pair, draw $s\sim\mu$, $s'\sim P(s,\cdot)$. Write $\phi=\phi(s),\ \phi'=\phi(s')$ and set
\[
 D(s,s')=\phi(\phi-\gamma\phi')^\top,\quad b(s)=r(s)\phi,\quad A=\mathbb E_\mu D,\quad b=\mathbb E_\mu b(s).
\]
Here $0\le r(s)\le1$ is the reward in the paper's update. The unregularized and regularized roots are $Aw^*=b$ and $(A+\lambda I)\theta=b$ ($\theta=w_r^*$). With deterministic $w_1$, for $t=1,\ldots,T$ use the successive states of one trajectory:
\[
 w_{t+1}=w_t+\eta_t[b(s_t)-(D(s_t,s_{t+1})+\lambda I)w_t],\quad
 \lambda=T^{-1/2},\quad \eta_t=\eta_0\alpha^t,\quad \alpha=T^{-1/T}.
\]
In the theorem $\eta_0=\lambda/[C\log^2 T+C'+8+2\lambda^2]$ ($C,C'$ of Lemmas 4.7–4.8). Nothing in the update uses $q$ or $\omega$.

Let $k=\min_{\|v\|=1} v^\top Av$, $K=k+\lambda$. For $x=v^\top\phi,y=v^\top\phi'$, stationarity gives
\[
 v^\top Av=(1-\gamma)\mathbb E x^2+(\gamma/2)\mathbb E(x-y)^2.
\]
Thus for discount $0<\gamma<1$, $k\ge(1-\gamma)\omega>0$. We use $k>0$; this also covers $\gamma=1$ whenever the paper's unique $w^*$ exists. Indeed zero quadratic form at a unit vector then forces equal predictions on every positive-probability edge, so $Dv=0$ there and $Av=0$, precluding uniqueness. Without a unique root the paper's target is not well-defined in general at discount one (e.g. constant feature and constant positive reward). Since $\|D\|\le2$, $K\le3$. Cauchy–Schwarz gives $\|(A+\lambda I)v\|\ge K\|v\|$, and likewise $\|Av\|\ge k\|v\|$, so both matrices are invertible and $\|\theta-w^*\|\le\lambda\|w^*\|/K$ by subtracting the equations. In particular $\|\theta\|\le2\|w^*\|$.

Define $Z=1+3\|\theta\|$, $R=\max\{Z^2,\|w_1-\theta\|^2\}$, $B=4R$. These contain no mixing estimate: in particular $\|w^*\|\le1/k$ since $\|b\|\le1$, so $R\le\max\{(1+6/k)^2,(\|w_1\|+2/k)^2\}$ if a root-free constant is preferred. We prove for any $T\ge3$, any $\eta_0>0$ satisfying the **analysis conditions**
\[
 q\log T/T\le1/4,\qquad 464q\eta_0\le K, \tag{1}
\]
that
\[
 \mathbb E\|w_{T+1}-w^*\|^2\le
 4R\exp\!\left(-\frac{K\eta_0 T}{2\log T}\right)
 +\frac{3712 q B\log^2 T+2\|w^*\|^2}{K^2 T}. \tag{2}
\]
For the paper's $\eta_0$, (1) holds, for example, when $\sqrt T\ge\max\{4q,464q/k\}$: use $\eta_0\le1/\sqrt T$ and $\log T\le\sqrt T$ (the maximum of $\log x/\sqrt x$ for $x\ge1$ is $2/e<1$). This is only a sufficient horizon, not a prescription for selecting a step. In particular, the mixing factor in the noise term is linear in a **constant-accuracy** mixing time. We are not claiming an optimal horizon threshold.

For comparison, (1) also holds throughout Theorem 4.12's own large-horizon regime. Here are details about the paper constants: in the stated Lemma 4.7, $C=c_1/2+3+c_1 c_2$, $c_1=2560(2+\lambda)^2$, $c_2=6(2+\lambda)^2+4(3+\lambda)^2$; $C'=10(3+\lambda)^2$. In particular $C\ge1024$, and $C+C'+10\le3000000$ by substituting $\lambda=1$ in the increasing polynomials. Only these loose estimates and positivity are needed. Write $L=\log T\ge1$. The theorem requires $T\ge1/\eta_0$, hence $\sqrt T\ge C L^2$, and $L\ge \log(2(2+\lambda)m)/\log(1/\rho)$. Thus $q\le 1+\max(0,\log(4m)/\log(1/\rho))\le1+L\le2L$, including the integer rounding. Consequently $qL/T\le 2/C\le1/4$ and $464q\eta_0\le928\lambda/(CL)\le K$. Also $\eta_0\ge 1/(3000000\sqrt T L^2)$, giving a bias exponent in (2) at most $-k\sqrt T/(6000000 L^3)$. No exponential in the mixing parameters was absorbed in a rate constant.

### Proof of (2)

**Mixing a past increment.** Put $d_j=2^{-\lfloor j/q\rfloor}$. Each row of $P^q$ is within $1/4$ of $\mu$, so two such rows are within $1/2$. Any zero-mass signed vector is its TV norm times a difference of two probability vectors (the zero vector is trivial). Applying $P^q$ gives that same multiple of a difference of two convex combinations of rows; by averaging pairwise row differences its TV norm contracts by at least a factor of two. Any remaining steps are nonexpansive by the same argument with row distance at most one. Thus $\|P^j(s,\cdot)-\mu\|_{\rm TV}\le d_j$; this estimate applies also to the law of $(s_t,s_{t+1})$ after $j$ steps because adjoining a transition uses the same kernel. In particular $\sum_{j\ge0}d_j=2q$.

Write $e_t=w_t-\theta$, $x_t=\mathbb E\|e_t\|^2$, and $F_t(v)=b(s_t)-(D_t+\lambda I)(\theta+v)$ with $D_t=D(s_t,s_{t+1})$. Then $\|F_t(v)\|\le Z+3\|v\|$, its Lipschitz constant is at most 3, and its stationary mean is $-(A+\lambda I)v$. Define $f_t(v)=\langle v,F_t(v)\rangle$ and $Q_t(v)=f_t(v)-\bar f(v)$, where the bar averages the transition in stationarity holding the argument fixed. For fixed $v,u$,
\[
 |f_t(v)-f_t(u)|\le \|v-u\|(Z+3\|v\|+3\|u\|).
\]
This follows by changing first the outer vector and then the argument of $F_t$. For $v,u$ measurable from states through $s_j$, $j\le t$, the conditional expectation of $Q_t(v)-Q_t(u)$ is therefore bounded in absolute value by $2d_{t-j}$ times the right side. Indeed conditioning fixes the arguments and the Markov property supplies the transition law just bounded; differences of expectations are bounded by twice TV times the supremum of the absolute integrand.

Suppose $x_i\le B$ for $1\le i\le t$. The increment $e_{i+1}-e_i=\eta_i F_i(e_i)$ has root mean square norm at most $4\eta_i\sqrt B$ by the triangle inequality in $L^2$. Telescope **in the argument of the same $Q_t$** from $e_1$ to $e_t$. For increment $i<t$ condition through $s_{i+1}$, not through $s_i$; taking expectations and Cauchy–Schwarz in the preceding difference estimate costs at most $2d_{t-i-1}\cdot4\eta_i\sqrt B\cdot7\sqrt B$. For $Q_t(e_1)$ use the estimate on $f_t(e_1)$ alone, bounded by $4R$. Hence
\[
 |\mathbb E Q_t(e_t)|\le8R d_{t-1}+56B\sum_{i=1}^{t-1}\eta_i d_{t-1-i}.
\]
This includes $t=1$ with empty sum. Since $\alpha^{-q}\le e^{1/4}\le4/3$ by (1) (use $e^z\le1/(1-z)$ for $0\le z<1$ from the series), division of the sum by $\eta_t$ bounds it by $\sum_{j\ge0}\alpha^{-(j+1)}d_j\le q\sum_{n\ge0}(4/3)^{n+1}2^{-n}=4q$, grouping blocks of length $q$.

**Moment induction.** Square the update and take expectations. Use $\bar f(e_t)\le-K\|e_t\|^2$ and $\mathbb E\|F_t(e_t)\|^2\le16 B$. The preceding estimate gives, as long as the induction hypothesis holds,
\[
 x_{t+1}\le p_t x_t+464 q B\eta_t^2+16R\eta_t d_{t-1},\qquad p_t=1-2K\eta_t. \tag{3}
\]
Here $2\cdot56\cdot4q+16\le464q$, and $0\le p_t\le1$ since $2K\eta_0\le18/464$. In fact $x_t\le B/2+16R\sum_{i<t}\eta_i d_{i-1}\le B$: the second inequality uses $32q\eta_0\le96/464<1$. The first is true initially; given it through $t$, (3) preserves it because $464q\eta_t^2 B\le K\eta_t B=(1-p_t)B/2$. This closes the induction on *expectations*, without asserting a trajectory-wise stationary drift.

**Unrolling.** Write $S=\sum_{i=1}^T\eta_i$, $S_{>t}=\sum_{i=t+1}^T\eta_i$. Products of $p_i$ are at most the exponential of $-2K$ times the corresponding step sum, by $1-z\le e^{-z}$. The initial condition and the last term of (3) together contribute at most
\[
 R e^{-2KS}\left[1+16\eta_0\sum_{t=1}^T d_{t-1}e^{2K\eta_0 t}\right]\le 2R e^{-2KS}.
\]
Indeed $2Kq\eta_0\le18/464<1/4$, so the same block sum as above is at most $4q$, and $64q\eta_0\le192/464<1$.

Set $d=L/T$. By (1), $\alpha\ge 1/2$ and $1-\alpha\le d$. Thus $S=\eta_0\alpha(1-1/T)/(1-\alpha)\ge\eta_0/(4d)$. Also $2KS_{>t}=u(\eta_t-\eta_T)$ where $u=2K\alpha/(1-\alpha)$. Since $e^d-1\ge d$, $u\eta_T\le2K\eta_0/L\le18/464<1/4$. Using $e^z\ge z^2/2$ for $z>0$ and $e^{u\eta_T}\le2$, we get
\[
 \sum_{t=1}^T \eta_t^2 e^{-2KS_{>t}}\le 4T/u^2\le4L^2/(K^2T).
\]
The bound for $x_{T+1}$ follows by multiplying this sum by $464 qB$ and adding the initial contribution. Finally $\|w_{T+1}-w^*\|^2\le2\|e_{T+1}\|^2+2\|\theta-w^*\|^2$. Using the root-displacement estimate and $\lambda^2=1/T$ proves (2).

### Exact checks

`check.py` checks the numerical constant arithmetic (including the two block sums and schedule-constant comparisons), enumerates small two-state trajectories to check the centered-increment calculation and (3) with rational geometric steps, and separately encloses the actual theorem schedule by rational intervals on a small admissible horizon and checks (2) by exhaustive trajectory summation. No finite test is used as a substitute for the mixing, induction or schedule arguments above.

## Independent verification and scope

The independent checker `indep_check.py` was written from the source definitions and agrees with the stated finite checks; its recorded output is `results/indep_check.txt`. The first checker output is `results/check.txt`. Neither finite computation replaces the general proof above.

The result is subject to the assumptions and analysis conditions above. It does not determine optimal constants or the minimum sufficient horizon.
