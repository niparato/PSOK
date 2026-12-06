# Large complexity ratios in Gaussian best-arm identification

Source: Marc Jourdan, Rémy Degenne, Emilie Kaufmann, *Dealing with Unknown Variances in Best-Arm Identification*, arXiv:2210.00974v2.

**Question.** Jourdan, Degenne and Kaufmann, *Dealing with Unknown Variances in Best-Arm Identification*, §2.2, “Comparing the Complexities”, p. 5, unnumbered conjecture after Lemma 4 (mathematical typography restored):

> Still, there exist instances with an arbitrarily large complexity ratio $T^\star(\mu,\sigma^2)/T^\star_{\sigma^2}(\mu)$ (Lemma 12). We conjecture that they always correspond to easy problems, for which both $T^\star_{\sigma^2}(\mu)$ and $T^\star(\mu,\sigma^2)$ are small.

**Result.** For each fixed number $K$ of arms, a ratio tending to infinity forces both times to tend to zero; the assertion is false uniformly over unbounded $K$, where both times and the ratio can tend to infinity together.

The paper does not assign a numerical cutoff to “small”. We use the sequence formulation stated below, with an explicit bound. Lemma 12 quantifies first over $K$ and then over sequences of $K$-arm instances, so we take fixed $K$ as the primary reading. The distinction matters if “always” is read without fixing the number of arms. In checking the source we traced the references to Lemma 12 and the conjecture through the later sections and appendices: Appendix C.1 proves (2) in terms of the largest standardized gap and gives a large-gap example, C.2 concerns computation of the allocations, §4 and Appendix H use unbounded ratios for impossibility results, and J.2.1 gives simulations. None gives the converse about all large-ratio sequences. The fixed-budget question in §5 is different.

## Definitions and a comparison valid on every instance

There are $K\ge2$ Gaussian arms $N(\mu_a,v_a)$ with real means, variances $v_a=\sigma_a^2>0$, and a unique largest mean at $b$. Write $A=\{\lambda\in\mathbb R^K:\exists j\ne b,\ \lambda_j>\lambda_b\}$. The known-variance alternatives in §2.1 have means in $A$ and unchanged variances; the unknown-variance alternatives have means in $A$ and arbitrary positive variances $s_a$. In either model the reciprocal characteristic time is the supremum, over $w_a\ge0$, $\sum_a w_a=1$, of the infimum over alternatives of the sum of the per-arm KL divergences weighted by $w_a$. Write $I=1/T^\star_{\sigma^2}(\mu)$, $J=1/T^\star(\mu,\sigma^2)$, so the ratio of interest is $I/J$.

Put $q_a=(\mu_a-\lambda_a)^2/v_a$. Twice the KL divergence from $N(\mu_a,v_a)$ to $N(\lambda_a,s_a)$ is
\[
\log(s_a/v_a)+(v_a+(\mu_a-\lambda_a)^2)/s_a-1:
\]
indeed the KL is the expectation under the first law of the log density ratio, and the expected squared deviations from the two means are $v_a$ and $v_a+(\mu_a-\lambda_a)^2$, respectively. At $s_a=v_a$ the displayed cost is $q_a$. As a function of $s_a>0$ its derivative is $(s_a-v_a(1+q_a))/s_a^2$, negative below $v_a(1+q_a)$ and positive above. Thus its minimum is $\log(1+q_a)$. These minimizing variances can be chosen simultaneously, even for zero-weight arms. Consequently
\[
2I=\sup_w\inf_{\lambda\in A}\sum_a w_a q_a,\qquad
2J=\sup_w\inf_{\lambda\in A}\sum_a w_a\log(1+q_a).
\]
All logarithms are natural. Both rates are finite: fixing any strict alternative (for example, raise one rival's mean to $\mu_b+1$) bounds either infimum above by the largest per-arm cost of that alternative. Also $I>0$: if $g=\min_{j\ne b}(\mu_b-\mu_j)>0$, a strict reversal requires at least one displacement of magnitude at least $g/2$ (otherwise the two means cannot reverse order). Uniform weights therefore give $2I\ge g^2/(4K\max_a v_a)>0$.

The key is to **test the unknown-variance rate at uniform weights**, without requiring that allocation to be optimal. For *each* $\lambda\in A$, any weighted average of its $q_a$ is at most $\sum_a q_a$ by nonnegativity. The known-variance infimum for any $w$ is no larger than that average, so $2I\le\sum_a q_a$ for this same $\lambda$, even after optimizing $w$. Expanding the product of nonnegative factors gives
\[
\prod_a(1+q_a)\ \ge\ 1+\sum_a q_a\ \ge\ 1+2I.
\]
Taking logs, dividing by $2K$, and infimizing over $A$ gives a lower bound on the rate at uniform weights, hence
\[
J\ge\frac{\log(1+2I)}{2K}>0. \tag{1}
\]
In particular the unknown time is at most $2K/\log(1+2I)$. For $t\ge0$, integration of $1/(1+x)$ on $[0,t]$ gives $t/(1+t)\le\log(1+t)\le t$. Thus
\[
\frac{I}{J}\le\frac{2KI}{\log(1+2I)}\le K(1+2I). \tag{2}
\]
If $I/J\to\infty$ for fixed (or bounded) $K$, (2) implies $I\to\infty$. Then (1) implies $J\to\infty$. This proves the stated smallness of *both* times, not just the absence of examples with diverging known time.

## Why the dependence on the arm count matters

For integer $n\ge1$ take one arm of mean zero, $m=n^3$ arms of mean $-n$, and all variances one. Here $K=m+1$ and the best arm is unique; equal suboptimal means are allowed. For each allocation there is a rival of weight at most $1/m$ since the rival weights sum to at most one. Move only that rival to $+n$, a strict alternative. Its squared displacement is $4n^2$, so by the per-arm formulas,
\[
I\le 2n^2/m,\qquad J\le \log(1+4n^2)/(2m)\le 2n/m.
\]
The last inequality uses $1+4n^2\le(1+2n)^2$ and $\log(1+2n)\le 2n$. Conversely, at any alternative, choose a rival $j$ beating $b$; write $u=\lambda_j+n$ and $z=\lambda_b$. Then $u-z>n$, and $2(u^2+z^2)=(u-z)^2+(u+z)^2\ge n^2$. Taking uniform weights in the known-variance definition gives $I\ge n^2/(4K)$. Together the bounds yield
\[
1/I\ge n/2,\qquad 1/J\ge n^2/2,\qquad I/J\ge nm/(8K)\ge n/16
\]
since $m\ge1$ implies $K\le2m$. This refutes the dimension-free reading directly from the strict alternative sets.

## Exact checks

`check.py` brute-forces small finite mean, variance, alternative-mean and allocation grids, comparing the two max-inf rates on the grids by exponentiating log costs to rational products; it checks the pointwise product certificate as well. For the growing-arm construction it generates the instances and strict alternatives, checks their known costs and optimized variance factors, checks the reversal inequality on a mean grid, and verifies the rational certificates and final bounds above. The integrations, optimization over continuous variables and limits are proved here, not inferred from finite tests.

## Independent verification and scope

The independent checker `indep_check.py` was written from the source definitions and agrees with the stated finite checks; its recorded output is `results/indep_check.txt`. The first checker output is `results/check.txt`. Neither finite computation replaces the general proof above.

The result gives an asymptotic interpretation of “small”; the source does not supply a numerical cutoff. It does not resolve the separate fixed-budget question.
