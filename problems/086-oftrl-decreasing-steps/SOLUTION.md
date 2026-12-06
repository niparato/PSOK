# A decreasing OFTRL step size with a game-independent last-iterate bound

**Question.** Cai et al., arXiv:2406.10631v2, §5, *Conclusion and Discussions*, unnumbered paragraph (line breaks normalized):

> Dynamic Step Sizes Our negative results hold for OFTRL with fixed step sizes. We conjecture that the slow last-iterate convergence of OFTRL persists even with dynamic step sizes. In particular, we believe our counterexamples still work for OFTRL with decreasing step sizes. This is because decreasing the step size makes the players move even slower, and they may be trapped in the wrong direction for a longer time due to the lack of forgetfulness. In Appendix E, we include numerical results for OMWU with adaptive stepsize akin to Adagrad [Duchi et al., 2011], which supports our intuition. We observe the same cycling behavior as for fixed step size. While the cycle is smaller than that of fixed step sizes, the dynamics take more steps to finish each cycle. Investigating the effect of dynamic step sizes on last-iterate convergence rates is an interesting future direction.

**Result.** The conjectured persistence of the paper's negative result is false: OFTRL with negative entropy or squared Euclidean norm and the strictly decreasing step size $\eta_t=H_t/(4t)$ (harmonic number $H_t$) has a last-iterate gap tending to zero uniformly over all matrices of fixed dimensions, and if the horizon is specified in advance another decreasing schedule gives a polynomial terminal-gap bound.

**What is being refuted.** Theorems 1–2 in §3 concern a constant positive gap at arbitrarily late iterates across a family of games, ruling out *any* game-independent rate tending to zero. It is this obstruction that we disprove, not an assertion about a specific AdaGrad rule or about matching OGDA's exponent. Checking the statements and proofs in §3 and Appendix B, the dimension reduction in §4 and Appendix D, and the appendix contents: A proves preliminary facts, C checks regularizer assumptions, and E (the final appendix) gives experiments, not a dynamic-step theorem. The matrix in `problem.md` is not (2): the paper has $A_\delta=((1/2+\delta,1/2),(0,1))$ (rows indicated by inner parentheses), $0<\delta<1/2$. Indeed $A_\delta y=(1/2+\delta y[1],1-y[1])$ for two actions. Our bound includes this matrix without using any gap or interior-equilibrium parameter. The paper's Theorem 1 needs one late bad iterate, not a whole interval of bad iterates.

## Update and bound

Let $K=\Delta_m\times\Delta_n$, where $\Delta_k$ consists of the nonnegative vectors summing to one. Write $z=(x,y)$ and $Gz=(Ay,-A^\top x)$ for a matrix $A\in[0,1]^{m\times n}$. Use the Euclidean inner product and norm on the product space. Put $D=m+n$ and $M=\sqrt D$. Then $G$ is skew-symmetric and $\|Gv\|\le M$ for $v\in K$ since each coordinate is in $[-1,1]$. The paper's duality gap is
\[
 g(z)=\max_{y'}x^\top A y'-\min_{x'}(x')^\top Ay=\max_{v\in K}-\langle Gz,v\rangle.
\]
It is $M$-Lipschitz on $K$: each linear form in the maximum has coefficient $Gv$ of norm at most $M$.

Use the sum $R$ of the two players' regularizers, so a joint minimization separates into the paper's two updates. We require only continuity on $K$, $0\le R\le B$ for a known $B$, and 1-strong convexity: $R((1-s)u+sv)\le(1-s)R(u)+sR(v)-s(1-s)\|u-v\|^2/2$ for $u,v\in K$, $0\le s\le1$. Both $R=\sum_j z_j^2/2$ and $R=\sum_j(1+z_j\log z_j)$ qualify with $B=D$, summing over all coordinates. For the second, the added constant does not affect play, $0\log0=0$, and $u-1\le u\log u\le0$ on $[0,1]$ (the lower bound is the tangent at one). Subtracting $u^2/2$ leaves a convex function in both examples, by second derivative $0$ or $1/u-1\ge0$ in the interior and continuity at the endpoints. This gives the stated strong convexity by expanding the square. In particular these are regularizers from the paper, not a change of algorithm.

Let $b_t=1/\eta_t>0$ for $t\ge1$. Choose $0\le b_0\le b_1$ for bookkeeping and assume $b_t$ nondecreasing. Start with $S_0=h_0=0$. Play precisely OFTRL:
\[
 z_t=\arg\min_{v\in K}\{\langle S_{t-1}+h_{t-1},v\rangle+b_tR(v)\},\qquad h_t=Gz_t,\quad S_t=S_{t-1}+h_t.
\]
Thus it is the regularizer coefficient at play time that changes; no past loss is discounted inside $S_t$. In the entropy case “OMWU” here means the entropy **OFTRL** parameterization; inserting variable rates inside the sum of losses would define a different algorithm.

For each $N\ge1$ put
\[
 J_N=\sum_{t=1}^N 1/b_t,\quad \beta_t=b_t-b_{t-1},\quad W_N=\frac1{b_N}\sum_{t=1}^N(b_N/N-\beta_t)_+,
 \quad a_+=\max(a,0).
\]
We prove the following explicit last-iterate estimate:
\[
 g(z_N)\le \frac{B b_N+4D J_N}{N}+\frac{2D}{b_N}
 +\sqrt{2D\big(4D J_N/b_N+B W_N\big)}. \tag{1}
\]
The important feature is $W_N$: it is small if the increments of inverse step size are nearly uniform relative to their scale, even though the step size tends to zero.

### Proof of (1)

Define $p_t$ to minimize $\langle S_t,v\rangle+b_t R(v)$, and let $V_t$ be the *negative* minimum. Define $V_0$ by the same formula ($V_0\le0$). All positive-time minima exist by compactness and continuity and are unique by strong convexity. For a $b$-strongly convex objective $F$ on $K$ with minimum at $p$, $F(v)-F(p)\ge b\|v-p\|^2/2$: compare $F(p)$ to $F((1-s)p+sv)$ using strong convexity, divide by $s>0$ and send $s$ to zero. For two objectives with the same $b R$, $b>0$, and respective linear coefficients $c,d$, adding these growth inequalities at the two minimizers $p,q$ gives $b\|p-q\|^2\le\langle c-d,q-p\rangle$. If $p=q$ there is nothing to bound; otherwise Cauchy–Schwarz and division give $\|p-q\|\le\|c-d\|/b$. In particular,
\[
 \|p_t-z_t\|\le \|h_t-h_{t-1}\|/b_t\le 2M/b_t. \tag{2}
\]
Evaluating the old maximization defining $V_{t-1}$ at $p_t$ yields
\[
 V_t-V_{t-1}\le-\langle h_t,p_t\rangle-\beta_t R(p_t)
 \le 2D/b_t-\beta_tR(p_t),
\]
since $\langle h_t,z_t\rangle=0$ by skew-symmetry. Summing,
\[
 V_N\le 2D J_N-\sum_{t=1}^N\beta_tR(p_t). \tag{3}
\]
Let $w=N^{-1}\sum z_t$ and $u=N^{-1}\sum p_t$, both in $K$ (all averages through $N$). By (2), $\|w-u\|\le2M J_N/N$. We have $S_N=NGw$, $\langle S_N,w\rangle=0$, hence $\langle S_N,u\rangle\le2D J_N$. For every $v\in K$, $-\langle S_N,v\rangle\le V_N+b_N B$, giving
\[
 g(w)\le (2D J_N+b_N B)/N \tag{4}
\]
by nonnegativity of $\beta_tR(p_t)$ in (3).

Now the excess of the objective minimized by $p_N$, evaluated at $u$ and divided by $b_N$, is
\[
 E=R(u)+(\langle S_N,u\rangle+V_N)/b_N.
\]
Convexity gives $R(u)\le N^{-1}\sum R(p_t)$, so (3) gives
\[
 \tfrac12\|p_N-u\|^2\le E\le 4D J_N/b_N+
 b_N^{-1}\sum_{t=1}^N(b_N/N-\beta_t)R(p_t)\le4D J_N/b_N+B W_N.
\]
Here the first inequality is the strong-convexity growth inequality and the last uses both bounds on $R$. This is the step that transfers average-iterate control to the current regularized leader. Apply Lipschitzness of $g$ along $w,u,p_N,z_N$, using (4), the bound on $\|w-u\|$, the displayed estimate and (2) at $N$. This gives (1).

### One schedule for all times

Set $H_t=\sum_{i=1}^t1/i$, $b_0=0$, $b_t=4t/H_t$. Since $H_t/t$ is the mean of the first $t$ terms of a strictly decreasing sequence it strictly decreases, so the schedule has the required monotonicity. We have $J_N\le H_N^2/4$. For $t=1$, $\beta_1=4\ge b_N/N$. For $t\ge2$, direct subtraction gives
\[
 \beta_t=\frac4{H_t}\left(1-\frac{t-1}{tH_{t-1}}\right)
 \ge \frac4{H_N}(1-1/H_{t-1}),
\]
where the latter parenthesis is nonnegative. Thus for $k=\lfloor\sqrt N\rfloor$,
\[
 W_N\le N^{-1}\sum_{t=2}^N 1/H_{t-1}\le k/N+1/H_k.
\]
For the last inequality use $1/H_{t-1}\le1$ through $t=k$ and $1/H_{t-1}\le1/H_k$ afterwards (empty sums allowed). Consequently the right side of (1) is a function only of $m,n,N$ for $B=D$, tending to zero: $b_N/N=4/H_N$, $J_N/b_N\le H_N^3/(16N)$, $1/b_N=H_N/(4N)$, $J_N/N\le H_N^2/(4N)$. Indeed $H_{2^j}\ge1+j/2$ for integer $j\ge0$ by dyadic grouping, and $H_N\le1+\int_1^N s^{-3/4}\,ds\le4N^{1/4}$ by monotonicity and $1/i\le i^{-3/4}$. In particular $H_N\to\infty$ while $H_N^3/N\le64N^{-1/4}\to0$, proving the asserted decay. In particular no sequence of $2\times2$ games (even chosen as a function of $N$) can maintain a positive lower bound on the gap along unbounded times for this decreasing schedule.

### If the terminal time is known

There is also a quantitative fast terminal-time alternative. Given an integer $T\ge1$, let $q=\lceil T^{1/4}\rceil$, and take $b_t=4+t/q$ for $0\le t\le T$. This is ordinary OFTRL with strictly decreasing steps, without a restart. At $N=T$, $\beta_t=1/q$ gives $W_T=4/b_T$. Since $T^{1/4}\le q\le2T^{1/4}$,
\[
 b_T/T\le4/T+T^{-1/4},\quad 1/b_T\le2T^{-3/4},\quad J_T\le qH_T\le2T^{1/4}H_T.
\]
Inserting these in (1), the terms outside the root are at most $B(4/T+T^{-1/4})+8D H_T T^{-3/4}+4D T^{-3/4}$. Inside the parentheses under the root we have at most $16D H_T T^{-1/2}+8B T^{-3/4}$. With $B=D$, $H_T\le4T^{1/4}$ and $T\ge1$, the outside terms are at most $41D T^{-1/4}$ and the root is at most $12D T^{-1/8}$. Thus $g(z_T)\le53D T^{-1/8}$. This polynomial estimate is for a horizon-tuned rule, **not** a polynomial rate claimed for the preceding anytime rule.

**Exact checks.** `check.py` checks the schedule identities and inequalities, including the harmonic estimates and terminal constants (integer powers or squaring for roots). It enumerates small two-action matrices and additional paper-family cases, computes the Euclidean OFTRL actions and regularized leaders as exact quadratic minima, checks their optimality, evaluates the duality gap from the pure responses, and checks (2), (3), (4), the excess estimates and (1). These finite checks are consistency tests; the uniform counterexample to the conjecture is the schedule plus the all-times proof, not an extrapolation from the tests. No numerical evaluation of entropy is needed.
