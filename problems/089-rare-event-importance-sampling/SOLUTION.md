# No general improvement in the consistency threshold

Source: Consistency considerations for rare-event importance sampling, arXiv:2611.10094v1.

**Question (unnumbered, Section 3.2, “Hyperplane case: consistency improvement”, immediately after Lemma 8).**

> This result therefore shows that, as far as consistency is concerned, $g_A$ considerably improves the situation compared to the standard Monte Carlo estimator where the consistency condition is $n\gg1/p$. Whether such an improvement holds for general sets $A$ represents in our view an interesting open question.

**Result.** No: for a family of rare unions of four sectors in the fixed standard Gaussian plane, $g_A=f$ exactly, and the estimator is consistent if and only if $n\gg 1/p$.

**Setting and scope.** In each row $r$, $Y\sim f=N(0,I_d)$, $A$ is measurable with $p=P_f(A)>0$, and $h=f\mathbf1_A/p$ is its conditional density. The optimal Gaussian $g_A$ minimizes $D(h,g)=\int h\log(h/g)$ over nonsingular Gaussian densities (integrate where $h>0$). With independent $X_i\sim g_A$, the estimator is $\hat p=n^{-1}\sum_{i=1}^n (f/g_A)(X_i)\mathbf1_A(X_i)$. Consistency in Section 1.2 means $\hat p/p\Rightarrow1$ as $r\to\infty$, equivalently $P(|\hat p/p-1|>\epsilon)\to0$ for every $\epsilon>0$; $a\gg b$ means $a/b\to\infty$. Section 3.2 asks about a *weaker sample-size requirement*, not just the implication “Monte Carlo consistent implies importance sampling consistent” (which allows equality).

`problem.md` identifies the question correctly, but its claim of strictly more probability mass in Section 3.1 is too strong: Lemma 6 and (6) give a non-strict bound. I checked the general criterion in Theorem 1 and the KL comparisons leading up to Section 3.2; they do not establish strict improvement for all $A$. After the question, Section 3.2 proves Lemma 8 and considers parameter errors for the hyperplane case (Lemma 9). Section 4 studies moments and speed of convergence and ends with a different conjecture; references follow, with no appendix resolving the question.

**Construction.** For each integer $r\ge1$, let $d=2$. Measure angle $u$ in turns in $[0,1)$ from the positive horizontal axis. Take $A_r$ to consist of the nonzero points with
\[
 u\in\bigcup_{j=0}^3 [j/4,\ j/4+1/(8r)).
\]
These are disjoint measurable sectors. In polar coordinates (radius $s>0$, angle $u$), the standard normal density times the area element is $s e^{-s^2/2}\,ds\,du$: the angular factor is uniform and independent of radius since $\int_0^\infty s e^{-s^2/2}\,ds=1$. The origin has zero probability. Hence $p=4/(8r)=1/(2r)\to0$ and the conditional squared radius still has its original mean $E|Y|^2=2$ (sum of two standard normal second moments).

**Why the optimal Gaussian does not move.** The quarter turn $Q(x,y)=(-y,x)$ preserves both the Gaussian law and the sectors as a union. Thus under $h$ the expectation of any linear or quadratic monomial equals the expectation of its average over the four quarter turns (all moments here are finite since $p>0$). The orbit is $(x,y),(-y,x),(-x,-y),(y,-x)$. Its coordinate averages and average product of coordinates vanish, and each average squared coordinate equals $(x^2+y^2)/2$. Using the conditional squared radius just computed, the conditional mean is zero and covariance is $I_2$.

For completeness, for any $g=N(m,S)$, $S$ positive definite, subtraction of the two KL integrals gives
\[
 D(h,g)-D(h,f)=E_h\log(f/g)=\tfrac12\big[\log\det S+\operatorname{tr}(S^{-1})+m^\top S^{-1}m-2\big].
\]
Indeed the Gaussian log densities are quadratics, and the moments above give $E_h[(Y-m)^\top S^{-1}(Y-m)]=\operatorname{tr}(S^{-1})+m^\top S^{-1}m$. The integrals are finite because $h/f=1/p$ on $A_r$. If $t$ ranges over the two positive eigenvalues of $S^{-1}$ with multiplicity, the bracket is $\sum_t(t-1-\log t)+m^\top S^{-1}m$. The function $t-1-\log t$ has its unique minimum zero at $1$ (derivative $1-1/t$). Thus equality requires and suffices that $S=I_2$ and $m=0$. This proves $g_A=f$, including uniqueness, directly from the minimization definition. In particular $P_{g_A}(A_r)=p$ and $D(h,g_A)=-\log p$, not a smaller order of divergence.

**Exact threshold.** For any positive integer sample size $n=n_r$, the weight $f/g_A$ is one everywhere, so $H=n\hat p$ counts independent Bernoulli hits of probability $p$. Thus $E[\hat p/p]=1$ and $\operatorname{Var}(\hat p/p)=(1-p)/(np)$. If $np\to\infty$, Chebyshev bounds the probability of relative error greater than $\epsilon>0$ by $(1-p)/(np\epsilon^2)\to0$.

Conversely if $np$ does not tend to infinity, then along an infinite subsequence $np\le M$ for a fixed positive integer $M$. The probability of no hit in $r$ draws is at least $1-rp=1/2$ by the union bound. Since $n\le 2rM$, independence gives
\[
 P(H=0)=(1-p)^n\ge [(1-p)^r]^{2M}\ge 4^{-M}.
\]
On no hit the relative error is one, excluding consistency along that subsequence. In particular $n=2r=1/p$ tends to infinity and yet has no-hit probability at least $1/4$. This same $n$ satisfies $n\gg\kappa$ for *every* positive $\kappa\ll1/p$, so none of those proposed weaker conditions suffices in general.

**Exact checks.** `check.py` counts equal angular cells from the defining intervals, checks their rotation symmetry, and sums coefficients of the linear and quadratic orbit polynomials. For small rows and sample sizes it enumerates all ordered samples of angular cell labels to check the no-hit probability, relative mean and variance, and the Chebyshev bound at relative error $1/2$. It also checks the block no-hit bounds by raising rational probabilities to integer powers. The polar change of variables, Gaussian minimization and limiting implications above are analytic, not numerical approximations.
