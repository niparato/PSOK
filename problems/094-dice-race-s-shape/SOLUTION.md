# The horizon S-shape in the limited-throws game

**Question.** Tijms and van der Wal, *A Real-World Stochastic Two-Person Game*, §3.2, “Limited Number of Throws,” p. 603, unnumbered conjecture (referring to Table 3). With the mathematical typography and punctuation restored from `paper.txt`:

> It can be noted from Table 3 that for fixed values of $i$ the maximal probability $p^{(l)}(i)$ as function of $l$ has an S-shaped form; that is, for each $i$, there is an $l(i)$ such that $p^{(l)}(i)$ is convex for $l < l(i)$ and concave for $l > l(i)$. Computations of $p^{(l)}(i)$ for larger values of $i$ and $l$ affirmed this behavior. It is our conjecture that, indeed, $p^{(l)}(i)$ is always S-shaped.

This is the **one-person** probability, not the win probability against an opponent. On the action set left uncertain by `problem.md`, §1 specifies buttons numbered $1,\ldots,D$, and §3.2 explicitly uses $D=10$ in Table 3. I checked the rest of §3.2 (observations on the optimal action), §4 (the two-person value, randomization, optimality equation and numerical strategies), and §5 (variants, followed immediately by references; no appendix). None settles this conjecture.

**Result (partial).** The S-shape holds at all horizons through target 5120 for $D=10$, through 512 for $D=2$, through 256 for every cap, and without a target bound for $D=1$; for each fixed cap we prove an S-shaped limiting transition profile and strict curvature signs on growing horizon meshes, not a single switch on the unit mesh.

## What counts as a reversal

Each throw uses a chosen number $d\in\{1,\ldots,D\}$ of fresh independent fair six-sided dice. Its score $Y_d$ is zero if any die shows one and is otherwise the sum. Write $p_n(i)=p^{(n)}(i)$ for the maximal probability of scoring at least $i$ in at most $n$ throws. Scores are nonnegative, so policies may be run for exactly $n$ throws, with arbitrary actions after reaching the goal. Define $F_n(i)=1-p_n(i)$, with $F_n(i)=0$ for $i\le0$, $F_0(i)=1$ for $i>0$. Given the first throw, one can optimize separately at every residual target. Thus, on any finite interval $1\le i\le I$,
\[
 F_{n+1}=TF_n,\qquad (Tf)(i)=\min_{1\le d\le D}\sum_{0\le s<i}q_s^{(d)} f(i-s),\qquad q_s^{(d)}=\Pr(Y_d=s).
\]
The minimum is attained; randomization cannot do better. Targets beyond $I$ are never needed. The nonnegative sums and the minimum preserve componentwise order, and $T(cf)=cTf$ for $c\ge0$. Also $F_n(i)$ is nondecreasing in $i$: one can use a larger target's policy for a smaller one. Since $q_0^{(d)}=1-(5/6)^d\ge1/6$, we have $F_{n+1}(i)\ge F_n(i)/6>0$ by induction for $i>0$.

For integer centers $n\ge1$ the curvature is
\[
 C_n(i)=p_{n+1}(i)-2p_n(i)+p_{n-1}(i)=2F_n(i)-F_{n-1}(i)-F_{n+1}(i).
\]
We test for a strictly negative curvature followed (at any later center) by a strictly positive one. If there is no such pair and some curvature is negative, the first negative center can serve as $l(i)$: the gains are nondecreasing up to that center and nonincreasing thereafter. Zeros, e.g. when the goal is unreachable, are allowed. For $i\le0$ the sequence is constant.

## Exact search and tail certificate

If $2F_{h+1}\le F_h$ on the interval, order preservation and homogeneity of $T$ propagate this inequality to each subsequent pair. For $n\ge h+1$ it follows that $C_n\le-F_{n+1}<0$ there. This is why a finite search, when it reaches this test, covers **every** horizon.

Here is the finite calculation in `check.py`. Start with $M=6^D$, $B_n=M^n F_n$. Define $Lx(i)=\sum_{a=2}^6 x(i-a)$ with zero extension to nonpositive targets. The unscaled count-weighted continuation on throws without ones is $L^dB_n$: each application selects another face. Therefore, exactly,
\[
 B_{n+1}(i)=\min_{1\le d\le D}\big[(M-5^d6^{D-d})B_n(i)+6^{D-d}(L^d B_n)(i)\big].
\]
The search computes these integer vectors one horizon at a time from $B_0(i)=1$, using prefix sums for the five shifted entries. For each $i$ it remembers whether any center has been negative, rejecting a later positive center. The tested integer is $2MB_n-M^2B_{n-1}-B_{n+1}=M^{n+1}C_n$. At the end of the row the certificate test is $2B_{n+1}\le MB_n$ on all positive coordinates. Outcomes:

| Caps searched | All targets searched | Last center checked ($h$, maximum across listed caps) | Negative then positive? |
|---|---:|---:|---|
| 10 | 1–4096 | 1552 | no |
| 10 | 1–5120 | 1939 | no |
| 2 | 1–512 | 176 | no |
| 1 through 70, separately | 1–256 | 107 | no |

In particular the first search includes every previously uncovered target starting at 101 up to its stated endpoint. As an independent check for $D=10$, the script enumerates face multisets, weighting each by $d!/\prod_{a=1}^6 m_a!$ for face multiplicities $m_a$. It checks the total and bust counts, and enumerates ordered throws as well for $d\le4$. Direct summation with the multiset counts agrees at every target through 100 and horizon through 38. The old strict-sign check is retained: at targets ending at $32,37,47,56,63,70,80,89,97,100$ respectively (consecutive intervals starting at 1), the first negative centers are $1,3,4,5,6,7,8,9,10,11$. The signs before them are positive, and the simultaneous tail test on these targets holds at $h=37$.

The second row covers *all* larger caps too. Let $N$ be the number of ordered $70$-tuples from $2,\ldots,6$ with sum at least 256. The checker forms the coefficients of $(x^2+\cdots+x^6)^{70}$ by the same shifts but starting with mass one at index zero, and verifies $6N\ge5^{71}$. Thus for any $d\ge71$,
\[
 \Pr(Y_{70}\ge256)=N/6^{70}\ \ge\ (5/6)^{71}\ \ge\ \Pr(Y_d>0).
\]
At $i\le256$ the entire expected failure after 70 dice is at most $(1-N/6^{70})F_n(i)$, by target monotonicity and the zero payoff after success. The bust term alone after $d$ dice is at least this large. Thus extra buttons cannot improve the minimum, at any horizon.

## Two curvature bounds for arbitrarily large targets

**Early centers.** Put $A=6D$, $\mu=\max_{1\le d\le D}4d(5/6)^d$ (the conditional mean of a face given no one is four). For $i>0$, $n\ge1$,
\[
  2i\ge(n+1)(A+\mu)\quad\Longrightarrow\quad C_n(i)\ge0.
\]
If $i>An$, then $p_{n-1}=p_n=0$. Otherwise set $H=A(n+1)-i>0$. We prove the amplification inequality
\[
 H p_{n+1}(i)\ \ge\ (n+1)(A-\mu)p_n(i).
\]
Fix a deterministic optimal $n$-throw policy, padded to throw even after success, with an arbitrary dummy action specified after the $n$th simulated throw. On $n+1$ real throws follow that policy, except for ignoring one score in its simulated history as follows. Independently choose an integer $k$ uniformly from $1,\ldots,H$. For an actual score $s$, count $A-s$ tokens; ignore the throw containing the $k$th token, if reached. All scores still count towards the real goal. This is a feasible randomized strategy; its probability cannot exceed the optimum.

For each successful $n$-score history of the original policy, insert a throw in any position $r=1,\ldots,n+1$, using the action $d_r$ specified after its first $r-1$ scores. For each possible inserted score $s$, the augmented history has at most $H$ tokens, since its total score is at least $i$. Exactly $A-s$ choices of $k$ lie in the inserted throw. For each such choice, deletion reproduces the specified policy history, so the probability of that history with the insertion and that $k$ is its original probability times $q_s^{(d_r)}/H$. These events are disjoint even for repeated equal scores: the token index and augmented scores recover the deleted position and original history. Every counted history succeeds. Summing first on $k,s$ contributes $(A-\mathbb E Y_{d_r})/H\ge(A-\mu)/H$ per position, proving the inequality. Under the displayed early-center condition its right side is at least $2H p_n(i)$, proving convexity since $p_{n-1}(i)\ge0$.

**Late centers.** Uniformly for every cap and every $i>0$,
\[
   n\ge1,\quad 15n\ge13(i-1)\quad\Longrightarrow\quad C_n(i)<0.
\]
The key is a pointwise ratio bound. Let $R_j(i)=F_{j+1}(i)/F_j(i)$. For $j\ge1$ take a minimizing action for $F_j(i)$ and use it as a candidate for $F_{j+1}(i)$. Dividing shows that $R_j(i)$ is at most a weighted average of the $R_{j-1}(i-s)$, with weights proportional to $q_s^{(d)}F_{j-1}(i-s)$ for $s<i$. There is at least one positive weight (the bust). Starting at $i_{n-1}=i$ one can therefore go backwards, choosing $1\le i_{j-1}\le i_j$ with $R_{j-1}(i_{j-1})\ge R_j(i_j)$. Consequently
\[
 R_{n-1}(i)^n\le\prod_{j=0}^{n-1}R_j(i_j)\le F_n(i).
\]
For the last inequality telescope, using $F_j(i_{j-1})\le F_j(i_j)$ between successive factors and $F_0(i_0)=1$. This also handles $n=1$.

Always playing one die gives an upper bound on $F_n(i)$. For $0<z<1$ put $g(z)=(1+\sum_{a=2}^6 z^a)/6$. If the sum $S$ of the $n$ scores is less than $i$, then $z^S\ge z^{i-1}$; independence gives $F_n(i)\le z^{1-i}g(z)^n$. At $z=6/11$ the rational inequality $g(z)^{13}<z^{28}$ holds (checked by integer powers in the script). For $15n\ge13(i-1)$ we thus have
\[
 R_{n-1}(i)\le g(z) z^{-(i-1)/n}\le g(z)z^{-15/13}<6/11.
\]
Since $F_{n+1}\ge F_n/6$, this gives $C_n\le(11/6)F_n-F_{n-1}<0$ as asserted. Also for fixed $i$ the same ratio bound at arbitrary $z$ gives $\limsup_n R_{n-1}(i)\le g(z)$. Sending $z$ down to zero and using the bust lower bound proves $R_n(i)\to1/6$. In particular eventually **only one die** is optimal at that target: an action with $d\ge2$ has failure at least $(11/36)F_n(i)$ from its bust mass alone.

## An unbounded-target S-shape theorem when $D=1$

First count only the positive throws. Their scores are independent with law $u$ uniform on $2,\ldots,6$. Let $f_r(i)$ be the probability the target $i>0$ is first reached on positive throw $r\ge1$; extend by zero to $i\le0$. Then $f_1(i)=\Pr(Y\ge i)$ for $i>0$, $Y\sim u$, and $f_{r+1}=u*f_r$ (convolution in the target index). The support of $f_r$ is the entire interval $[2(r-1)+1,6r]$ of integers by induction, adding supports of two positive intervals at each convolution.

We give the log-concavity argument because unimodality in the number of positive throws must not simply be assumed. A nonnegative finite sequence $v$ positive on an interval and log-concave there ($v(j)^2\ge v(j-1)v(j+1)$) has all order-two minors of the matrix $(v(a-b))_{a,b\in\mathbb Z}$ nonnegative, with rows and columns taken in increasing order. Indeed the diagonal pair of indices is interior to the off-diagonal pair and has equal sum. Moving the extremes one step inward cannot decrease their product, by the nonincreasing adjacent ratios on the support; a zero off-diagonal product needs no comparison. Conversely the adjacent minors give log-concavity. Convolution preserves this property: the matrix for the convolution is the product of the two matrices, and each order-two minor of the product is the sum over intermediate index pairs $j<k$ of the corresponding products of minors (expand both terms of its determinant and pair the swapped indices). The sums are finite. Convolution also preserves interval support. Both $u$ and $f_1$ are log-concave in the target: $u$ is constant on its interval, and $5f_1$ has entries $5,5,4,3,2,1$ on $1,\ldots,6$. Hence every $f_r$ has these properties.

For $a\le b$ and $s>0$ the same interior-pair comparison gives $f_r(a-s)f_r(b)\le f_r(a)f_r(b-s)$. Summing with weights $u(s)$ yields $f_{r+1}(a)f_r(b)\le f_r(a)f_{r+1}(b)$. Apply this last inequality at $a=i-t,b=i$ and sum with weights $u(t)$ to obtain
\[
   f_{r+2}(i) f_r(i)\le f_{r+1}(i)^2.
\]
Thus for fixed $i$ the hitting probabilities are log-concave in $r$ as well. Their support in $r$ is an interval by the explicit support in $i$. It follows from adjacent ratios (and zeros outside the support) that $e_r=f_{r+1}(i)-f_r(i)$ never goes from strictly negative back to positive.

Finally restore the busts. The single-die outcomes can be generated by independent Bernoulli trials of parameter $p=5/6$, assigning successive independent $u$ scores at the successes. Write $w_n(k)=\binom{n-1}{k}p^k(1-p)^{n-1-k}$ for $0\le k<n$. The gain on throw $n$ is $p\sum_k w_n(k) f_{k+1}(i)$, by requiring that last throw to be positive. Adding one independent Bernoulli trial to the count in the sum shows $C_n(i)=p^2\sum_k w_n(k)e_{k+1}$. If the latter sum is negative, let $j$ be the first index $k$ in it with $e_{k+1}<0$. In passing to $w_{n+1}$ the old weights get multiplied by $(1-p)n/(n-k)$, nondecreasing in $k$. Therefore the new sum on the old indices is at most the old sum times the positive multiplier at $j$: the terms before $j$ are nonnegative and those from $j$ on nonpositive. The extra term at $k=n$ is nonpositive too. Negativity persists, so together with strict late concavity this proves the S-shape for every target at this cap.

The analytic proofs do not require empirical sign assumptions. As checks, the program compares the token and linear tail bounds to the exact searched rows, checks the ratio-path inequality and one-die optimizer criterion on the small direct Bellman grid, and verifies the positive-throw log-concavity and Bernoulli gain formula there for the one-button case (targets through 100, gain formula through throw 20).

## The limiting S-shape in the transition region (round 2)

Fix any finite $D$. Use $A,\mu$ as above, and let $J$ be the set of actions with mean $\mu$. Write $Z_d=Y_d-\mu$, $V_d=\mathbb E Z_d^2$, $a=\min_{d\in J}V_d$, $b=\max_{d\in J}V_d$. Both are positive (the scores are nonconstant), and $|Z_d|\le A$. Successive means have ratio $5(d+1)/(6d)$, so $J=\{D\}$ for $D\le5$ and $J=\{5,6\}$ for $D\ge6$. Given no bust, the sum has mean $4d$ and variance $2d$ by independence of the uniform faces. Hence $\mathbb E Y_d^2=(16d^2+2d)(5/6)^d$. In the ten-button case (indeed for $D\ge6$),
\[
 (\mu,a,b)=\left(15625/1944,\ 378546875/3779136,\ 500046875/3779136\right).
\]

**Profile theorem.** Define $v(u)=b$ for $u<0$ and $v(u)=a$ otherwise. Let $h$ be the distribution function on the line with density
\[
 h'(u)=c\exp[-u^2/(2v(u))],\qquad c=\left(\int_{\mathbb R}\exp[-s^2/(2v(s))]\,ds\right)^{-1}.
\]
Uniformly in integer $i$ and $n\ge1$,
\[
 \left|p_n(i)-h\left((\mu n-i)/\sqrt n\right)\right|\le B\left(\log(en)/n\right)^{1/4}
\]
with a cap-dependent constant $B$ given below. Thus the transition, viewed on the scale of $\sqrt n$ throws, has a strictly convex left side and strictly concave right side in the limit. In particular using the variance of just one fixed mean-maximizing button would give the wrong profile for ten buttons.

*One-step comparison.* Put $H(t,x)=h(x/\sqrt t)$ for $t\ge1$, $u=x/\sqrt t$. Because $h''=-u h'/v(u)$ (also at zero), $H_t=v(u)H_{xx}/2$. This coefficient is exactly the one which **maximizes** $V_d H_{xx}$ over $d\in J$. This observation gives a comparison with the adaptive maximum, rather than a normal approximation assuming a fixed policy.

Here are uniform error bounds for the comparison. We have $|u h'|\le c\sqrt b$, $|u h''|\le2c$, and $h''$ is Lipschitz with constant $3c/a$: differentiate on each half-line, obtaining $h'''=(u^2/v-1)h'/v$, and use continuity of $h''$ at zero. Also $H_{tt}=(3u h'+u^2 h'')/(4t^2)$, so $|H_{tt}|\le9c\sqrt b/(4t^2)$. These estimates use $s^j e^{-s^2/2}\le1,2,6$ for $s\ge0$ and $j=1,2,3$, respectively (each maximum is at $s=\sqrt j$). Taylor expansion in space with Lipschitz second derivative, and separately in time, now give
\[
 \mathbb E H(t,x+Z_d)-H(t+1,x)
 =-\delta_d h'/\sqrt t+(V_d-v)h''/(2t)+E_d,
 \quad |E_d|\le K_0 t^{-3/2},
\]
where $\delta_d=\mu-\mathbb E Y_d\ge0$, $K_0=cA^3/(2a)+9c\sqrt b/8$, and the derivatives on the right are at $u$. Indeed the spatial remainder is bounded by the Lipschitz constant times $|Z_d|^3/(6t^{3/2})$, and the time remainder by half the bound on $|H_{tt}|$.

Among $d\in J$ the maximum of the two displayed principal terms is zero. If $d\notin J$, their sum is nonpositive when $|u|\le 2a\delta_d\sqrt t/A^2$, by $|V_d-v|\le A^2$ and the formula for $h''$. Outside that interval discard the nonpositive drift term and use $|h''|\le2c/|u|$: the possible excess is at most $c A^4/(2a\delta_d t^{3/2})$. Consequently
\[
 \left|\max_d\mathbb E H(t,x+Z_d)-H(t+1,x)\right|\le K t^{-3/2},
\]
where $K=K_0+\max_{d\notin J} cA^4/(2a\delta_d)$ with the last term taken as zero if the set is empty.

*From a smooth profile to the exact target boundary.* For any positive integer $m$ and $L>0$, put $\eta=\max(h(-L/\sqrt m),1-h(L/\sqrt m))$. At horizon zero, $H(m,-i-L)-\eta\le {\bf1}_{i\le0}\le H(m,-i+L)+\eta$, separately by monotonicity on either side of zero. On all integer targets the success Bellman operator $f\mapsto\max_d\mathbb E f(i-Y_d)$ preserves order and commutes with addition of constants. In the comparison at step $j+1$, take $x=\mu(j+1)-i\pm L$; then $x+Z_d=\mu j-(i-Y_d)\pm L$. Induction using the one-step bound yields
\[
 H(n+m,\mu n-i-L)-\eta-3K/\sqrt m\le p_n(i)\le H(n+m,\mu n-i+L)+\eta+3K/\sqrt m,
\]
since $\sum_{j\ge0}(m+j)^{-3/2}\le m^{-3/2}+2/\sqrt m$ by integration.

Take $q=\log(en)$, $m=\lfloor\sqrt{n/q}\rfloor$, $L=\sqrt m(1+\sqrt{bq})$. Since $1\le q\le n$, $m\ge\tfrac12\sqrt{n/q}$. For $w=L/\sqrt m\ge1$ the tail integral on either side is at most $cb e^{-w^2/(2b)}/w$ (replace the integrand at $s\ge w$ by $s/w$ times the larger-variance density). Hence $\eta\le cb/\sqrt n$. Translating in $x$ costs at most $cL/\sqrt n$, and changing $t$ from $n$ to $n+m$ costs at most $c\sqrt b\,m/(2n)$ by $|u h'|\le c\sqrt b$. Substitution gives the asserted bound with $B=cb+6K+c(1+\sqrt b)+c\sqrt b/2$.

**Horizon curvature consequence.** Let $i=i_n$ with $u_n=(\mu n-i_n)/\sqrt n\to u_0\ne0$. For positive integer meshes $k=k_n$ satisfying
\[
 k/[n^{3/8}(\log(en))^{1/8}]\to\infty,\qquad k/\sqrt n\to0,
\]
we have
\[
 \frac n{k^2}\big[p_{n+k}(i_n)-2p_n(i_n)+p_{n-k}(i_n)\big]\ \longrightarrow\ \mu^2 h''(u_0).
\]
To see this, the three profile errors together are at most $8B(q/n)^{1/4}$ once $k\le n/2$ (use $n\pm k\ge n/2$ and $\log(e(n+k))\le2q$). This is negligible after multiplication by $n/k^2$. At $n\pm k$ the arguments of $h$ are $(u_n\pm\mu k/\sqrt n)(1\pm k/n)^{-1/2}$. Removing the last factor changes each value of $h$ by at most $2c(|u_n|+\mu)k/n$ for $k\le\sqrt n$, $k\le n/2$, by the mean value theorem. This too is negligible. The ordinary centered second difference of $h$ with step $\mu k/\sqrt n$, divided by the square of that step, converges to $h''(u_0)$ by continuity (integrate $h''$ against the triangular weight of unit mass). Thus these horizon differences are strictly positive on the early side $u_0<0$ and strictly negative on the late side $u_0>0$ for all sufficiently large $n$.

**Localizing an actual turn.** For all sufficiently large targets there is an ordinary strictly positive curvature to the left of $N=\lfloor i/\mu\rfloor$ and an ordinary strictly negative one to its right, *both within $3k$ of $N$*, where
\[
 k=\left\lceil T N^{5/12}(\log(eN))^{1/12}\right\rceil,\qquad T=\left(128bB/(c\mu^3)\right)^{1/3}.
\]
Thus **if** the target has a single switching center, it must be within this same band, narrower than the transition profile's width of order $\sqrt N$. This conclusion uses the profile error near the inflection, not just convergence at fixed nonzero $u$.

Indeed, approximate the probabilities at horizons $N+m$, $|m|\le3k$, by $h(\xi_m)$ with *common* denominator, $\xi_m=(\mu(N+m)-i)/\sqrt N$. Here $k\to\infty$, $k/\sqrt N\to0$. Take $N$ large enough that $3k\le N/2$, $4\mu k/\sqrt N\le\sqrt a$, $k\ge\max(2,1536 b/\mu^2)$. Replacing the true argument by $\xi_m$ costs at most $24c\mu k^2/N^{3/2}$: $|\xi_m|\le4\mu k/\sqrt N$ and $|(1+m/N)^{-1/2}-1|\le 2|m|/N$. The error of either $k$-step second difference at $m=\pm2k$, including the profile error as above, is at most
\[
 96c\mu k^2/N^{3/2}+8B(\log(eN)/N)^{1/4}\ \le\ c\mu^3 k^3/(8b N^{3/2}).
\]
For the common-denominator profile, the early interval $[-3k,-k]$ has $\xi_m<0$ throughout and the late interval $[k,3k]$ has $\xi_m>0$, even for real $m$. On both, $\mu k/(2\sqrt N)\le |\xi_m|\le\sqrt a$ because $0\le i-\mu N<\mu$. Hence $|h''(\xi_m)|\ge c\mu k/(4b\sqrt N)$ by the density formula. Integration against the triangular weight for a second difference with argument step $\mu k/\sqrt N$ gives magnitude at least $c\mu^3 k^3/(4bN^{3/2})$, more than the error. Finally the exact $k$-step difference at center $n$ is the sum of $C_{n+j}$ with weights $k-|j|$ for $|j|<k$ (telescope the gains). Its early positive and late negative signs give the two unit-mesh witnesses claimed. There may be other turns.

The checker compares the transition moments to direct face counts at every cap through ten and checks the variance choice on a signed grid. As a finite curvature check it takes the exact $D=10$ rows at $n=256$ with mesh 8: the two centered differences are respectively positive and negative at $i=\lfloor256\mu\rfloor+160$ and $i=\lfloor256\mu\rfloor-160$. The limit and error estimates are proved by comparison above, not fitted to these differences.

**Scope.** The paper reported numerical observations. Relative to the preceding all-horizon certificates, this round adds targets 4097–5120 for ten buttons and 257–512 for two. The profile theorem covers unbounded targets and locates curvature on scales strictly inside the gap between the previous early and late bounds. Its error controls growing-mesh differences, not consecutive gains: a unit-mesh reversal beyond the certified targets remains neither excluded nor exhibited.
