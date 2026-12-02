# A lower bound from two gap sizes

> **Conjecture 17.** The regret complexity of the $r$-BAR is $\Theta\left(\frac{(n-m)^2}{nr}\right)$.

**Result: disproved.** For integers $s\ge2$ and $b\ge s$, with $n=s^2$, $m=n-1$ and $r=1/(128nb)$, every $r$-BAR algorithm has worst-case expected regret at least $sb/128$, a factor at least $s/16384$ times the conjectured scale.

**Source and definitions.** The quote (math typesetting restored) is on p. 21 of Chen, He and Zhang, arXiv:2504.11866v1, at the end of §4.3, “Difference between Sample Complexity and Regret Minimization,” not §4.2 as reported in `problem.md`. Theorem 4's upper bound has multiplier $1+\sqrt{m/(n-m)}$ over the conjectured scale, not $1+m/(n-m)$. I checked §4.2's bounds, §4.3's argument (its stronger lower bound concerns algorithms that run for a prescribed number of rounds on all instances), and the remainder of `paper.txt`: §5 reiterates the conjecture and is followed only by references, with no appendix.

In §§2.1 and 2.3 an instance has $n$ arms with unknown reward distributions and means $\mu_i$. Pulling arm $a_t$ gives a fresh independent draw from that arm. Write $\mu_* = \max_i\mu_i$. The algorithm may randomize, choose pulls using the history, and at a stopping time $T$ return a set $S_T$ of size $m$. The displayed $r$-BAR condition is $\mathbb E[\mu_* - \max_{i\in S_T}\mu_i]<r$ on every instance. Regret is $\mathbb E[\sum_{t=1}^T (\mu_*-\mu_{a_t})]$ (the expected pull-count times gap formula); regret complexity is the infimum, over algorithms satisfying the condition, of their worst-case regret. For a lower bound we only need Bernoulli rewards. We only charge pulls up to a finite horizon, so we do not require a bound on the stopping time or its expectation.

## Experiments up to a cutoff

Fix the parameters in the result, and put
\[
 L=b^2,\qquad e=1/(16b),\qquad d=s/(32b).
\]
Write $P_0$ for the reference instance with independent Bernoulli means all $1/2$, and $P_i^h$ for the instance with just arm $i$ raised to $1/2+h$. We use $h=e,d$, both positive and at most $1/4$ since $b\ge s\ge2$. Expectations carry the same subscripts and superscripts. Fix any algorithm. Record its transcript up to $\tau=\min(T,L)$, including its private random seed and, if $T<L$, its output. For arm $i$ let $N_i$ count its pulls in that transcript and $Z_i$ be the sum over those pulls of $+1$ for a success, $-1$ for a failure.

We need two facts about this finite experiment. First,
\[
 \sum_i N_i=\tau,\qquad \sum_i E_0 Z_i^2=E_0\tau\le L. \tag{1}
\]
Indeed, under $P_0$, conditional on the seed and past, the next signed reward on a selected arm has mean zero and square one. For each arm, extend its signed increments to all $L$ rounds with zeros when not pulled or already stopped. When the square of their sum is expanded, cross terms have zero expectation by conditioning just before the later reward, and the squared terms sum to $N_i$.

Second, for any transcript function $0\le f\le1$ and $0<h\le1/4$,
\[
 E_i^h f\ \ge\ E_0 f-2h E_0[f |Z_i|]-4h^2 E_0[f N_i]. \tag{2}
\]
With the seed fixed, each path has probability ratio (tilted to reference) equal to the product of $1+2h$ for successes and $1-2h$ for failures on $i$: these are the only changed conditional probabilities. This applies also at early leaves, since the action and stopping rules are the same. For $|u|\le1/2$, $\log(1+u)\ge u-u^2$: the difference has value zero at zero and derivative $u(1+2u)/(1+u)$, nonpositive to the left and nonnegative to the right. The log ratio is thus at least $2h Z_i-4h^2 N_i$. Exponentiating and using $\exp(x)\ge1+x$ (convexity at zero), the ratio is at least $1-2h|Z_i|-4h^2N_i$. Multiply by $f$ and average over reference paths and the unchanged seed law to obtain (2).

## Early decisions versus the cost of continuing

Let $A_i$ be the event that $T<L$ and arm $i$ is discarded. Because $m=n-1$, these events partition $\{T<L\}$; put $p=P_0(T<L)$. Define the total early error across the small-gap alternatives by $U=\sum_i P_i^e(A_i)$. Applying (2) to the indicators and summing gives
\[
 U\ge p-2e\sqrt L-4e^2 L=p-9/64. \tag{3}
\]
In fact, on each path at most one $|Z_i|$ is charged, hence the charge is bounded by $(\sum_i Z_i^2)^{1/2}$. Its expectation is at most $\sqrt L$ by Cauchy–Schwarz and (1). The count charged is at most $L$. This control of the **selected** arm is needed: it would not be valid simply to treat the discarded arm as independent of its observations.

On $P_i^d$ every pull except one of arm $i$ incurs gap $d$. Let $f_i=(\tau-N_i)/L$ and $V=n^{-1}\sum_i E_i^d f_i$, the average capped regret in units of $dL$. Each $f_i$ lies in $[0,1]$. By (2),
\[
 V\ge (1-1/n) E_0[\tau/L]-2d\sqrt{L/n}-4d^2 L/n
 \ge \tfrac34(1-p)-17/256. \tag{4}
\]
For the first term use $\sum_i f_i=(n-1)\tau/L$. In the subtracted terms drop the factors $f_i\le1$ and use $\sum_i E_0 |Z_i|/n\le(\sum_i E_0 Z_i^2/n)^{1/2}$ by Cauchy–Schwarz, and $\sum_i E_0 N_i/n\le L/n$. The last inequality uses $n\ge4$, $\tau=L$ whenever $T\ge L$, and $d\sqrt{L/n}=1/32$.

Adding (3) and (4), and using $p\ge0$, gives the tradeoff $U+V\ge139/256$. This inequality so far applies to *every* policy, whether or not it solves retention. For an $r$-BAR policy, however, on $P_i^e$ the loss in retained mean on $A_i$ is exactly $e$, since the sole better arm is discarded. Loss elsewhere is nonnegative, so $P_i^e(A_i)\le r/e$ and $U\le nr/e=1/8$. Consequently $V\ge107/256>1/4$. Some $P_i^d$ therefore incurs regret at least $dL/4=sb/128$ even just through $\tau$. Further pulls cannot reduce expected cumulative gap.

Here $(n-m)^2/(nr)=128b$, so the ratio to this scale is at least $s/16384$, unbounded as $s$ increases (for example take $b=s^2$). Also $b$ can grow arbitrarily for each $s$, so the obstruction is not a large-$r$ or zero-sampling boundary case. No uniform constant in the conjectured upper bound can exist.

**Exact checks.** `check.py` checks the parameter and constant arithmetic, tests the path probability-ratio bound by enumerating small success/failure counts, and brute-forces the finite experiment for $s=b=2$. The latter minimizes $U+V$ over all action and stop choices by backwards induction from Bernoulli branch probabilities, independently of (1)–(4), and checks the tradeoff and the resulting regret bound. The argument for all sizes and stopping rules is the proof above, not an extrapolation from the computation.
