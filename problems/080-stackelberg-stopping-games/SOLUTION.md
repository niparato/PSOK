# Nonexistence of a randomized feedback equilibrium

Source: Jingjie Zhang, Zhou Zhou, *Stackelberg stopping games*, arXiv:2507.19746v4.

**Question (unnumbered, Zhang–Zhou, §1, p. 3; see §3.4.1, Remark 3.31).**

> In the finite-state setting, we establish the existence of feedback equilibria (Proposition 3.29), but it remains an open question for the general Polish space.

**Result.** No: the discounted game constructed below has a Polish state space, bounded Borel rewards and even uniformly bounded transition densities, but no randomized feedback equilibrium of Definition 3.4.

**Source check.** This is v4 of *Stackelberg stopping games*. Remark 3.30 gives a finite-state fixed-point argument; Remark 3.31 explains the weak-* product obstruction; Remark 3.32 treats a particular finite game. I checked the equilibrium definitions in §3.2, the statements of §§3.3–3.4 and their proofs in §4 (the paper then ends with references, not a further appendix). Proposition 3.17 concerns the *earliest*-response requirement of Definition 3.5; Theorem 3.26 and Proposition 3.27 concern regularization and approximation. Proposition 3.29 requires finitely many states. Theorem 3.33 imposes a null indifference set for every leader policy, Proposition 3.34 gives an example, and §3.4.3 identifies payoffs for an application. None settles the quoted question.

## Equilibrium tests

In the paper's infinite-horizon game, a time-homogeneous Markov chain has Borel kernel on a Polish space. The leader uses a Borel state-dependent probability $p$ of stopping while the game is live. At a state the follower sees whether the leader stops, and uses a stop probability $r$ if she stops and $q(p)$ if she continues. These policies use fresh independent uniform randomizations at each date, independent of the chain. The feedback map assigns a Borel state policy to each stationary leader policy. At the first stop at date $j$, multiply player $i$'s reward by $\delta_i^j$; if neither ever stops the payoff is zero. Rewards when the leader alone, follower alone, or both stop are respectively $(f_1,g_2)$, $(g_1,f_2)$, $(h_1,h_2)$. Each $J_i$ is the expectation starting at the specified state.

Definition 3.4 requires a follower best response at **every** initial state to **every** stationary leader policy (against every other response), and no profitable leader deviation at **any** initial state to a different current stop probability with the future policy unchanged. The paper identifies the response on continuation in such a one-step deviation with the response to the unchanged future policy (immediately before Proposition 3.15, conditions (25)–(26)). Ties need not be resolved by stopping. We use only necessary tests, as follows.

In our game the two discounts are $1/2$. When the leader stops we give the same pair $S$ whether or not the follower stops, so $r$ never matters. Write $F$ for the pair when the follower alone stops. At a putative equilibrium let $(U,W)$ be the two state values and $b=(b_1,b_2)=\frac12\int (U,W)\,d\Pi$ the pair for continuing together. Then at every state, with $q$ the equilibrium response there,

* $(U,W)=pS+(1-p)[qF+(1-q)b]$;
* $p$ puts weight only on maximizing leader actions between $S_1$ and $qF_1+(1-q)b_1$;
* if $p<1$, $q$ puts weight only on maximizing follower actions between $F_2$ and $b_2$.

Indeed the first identity conditions on current actions and the second tests current deviations to 0 and 1. For the third, even on-policy follower optimality suffices: replace $q$ everywhere by the indicator of $F_2\ge b_2$. The new one-step evaluation with future value $W$ dominates $W$, strictly at any state violating the test. Iterating this new policy's evaluation preserves the order (the continuation weights are nonnegative) and converges uniformly to its value: the effect of a bounded terminal value difference is at most $2^{-j}$ times its sup norm after $j$ steps. Thus any strict improvement contradicts the first inequality of Definition 3.4. The values used here are bounded Borel functions by finite-step conditioning and uniform discounted tails. In particular the proof does **not** require conditional optimality of $q$ on a branch of probability zero when $p=1$.

## The game

All intervals below are separate copies of $[0,1]$ with Lebesgue probability. Write $I$ for the main interval, with coordinate $x$ and reward level
\[
 m(x)=1+(1+x)/100.
\]
There are two interval statespaces $G,H$, and countably many intervals $P_{n,s}$, $n\ge1$, $s=\pm1$, all with coordinate $z$. There are two singleton states $E_0,E_1$. Define
\[
 \beta_n=2^{-n},\qquad k_{n,s}(x)=1+s\big(x^n-1/(n+1)\big),\qquad
 A=-9/10,\quad B(x)=(16m(x)-3/2)/5.
\]
The terminal reward pairs are specified by the following table (so $S=(f_1,g_2)=(h_1,h_2)$ and $F=(g_1,f_2)$).

|current state|$S$|$F$|
|---|---|---|
|$x\in I$|$(0,0)$|$(m(x),m(x))$|
|$z\in P_{n,s}$|$(-1,0)$|$(3z,z)$|
|$z\in H$|$(-1,0)$|$(6z,z)$|
|$z\in G$|$(z,0)$|$(2,-1)$|
|$E_j$|$(A,B(j))$|$(A,B(j))$|

From $x\in I$ the probabilities of the next components are:

* $1/8$ each for $G,H$;
* $\beta_n k_{n,s}(x)/16$ for $P_{n,s}$;
* $5(1-x)/8,5x/8$ for $E_0,E_1$ respectively.

On entry to an interval in this list, draw $z$ uniformly. From $G,H$ return to $I$ uniformly, from $P_{n,s}$ return to $I$ with density $k_{n,s}(y)$, and $E_j$ goes to itself. This finishes the specification; in particular the transition on a joint continuation is independent of either private randomization.

The $k$'s lie in $[0,2]$, integrate to 1 by $\int_0^1 x^n dx=1/(n+1)$, and sum to 2 within each sign pair. Since $\sum_{n\ge1}\beta_n=1$, the component probabilities sum to 1. Use ordinary distance within an interval and distance 2 between components: a Cauchy sequence is eventually in one complete component, and the union of countably many countable dense sets is dense. All data are Borel. For a common reference probability use masses $1/4$ on $I$, $1/8$ each on $G,H,E_0,E_1$, and $\beta_n/8$ on each $P_{n,s}$, with uniform conditional laws on intervals. Dividing the transition probabilities/densities by the corresponding masses gives density at most 8 (including returns to $I$ and absorbing transitions). Thus Assumptions 3.1 and 3.2 hold, even the additional density bound of Assumption 3.4: all individual rewards have absolute value at most 6, so the six-term bound in 3.2 is at most 36.

## Values on the auxiliary intervals

Assume an equilibrium. Globally $U\le6$ and $W\le3$, since each discounted terminal reward satisfies those upper bounds ($3/2<B(0)\le B(1)<3$). At $E_j$, $b_2\le3/2<B(j)$, so either the leader stops or the follower stops on continuation. The values are exactly $(A,B(j))$. On $I$, $U\ge0$ by the option to stop and $W\ge0$ since the follower can stop immediately. The component weights and affine $B$ give the bounds on $I$
\[
 b_1\le(3\cdot6+5A)/16=27/32,
 \qquad b_2\le(3\cdot3+5B(1))/16<3/2 .
\]
Consequently $0\le U,W\le3/2$ on $I$ by the current-action identity and $m\le51/50$. On each auxiliary interval $W\ge0$: on leader stop it receives zero and on a reached continuation it can choose the nonnegative discounted next mean of $W$ on $I$. Hence on $I$
\[
 b_2\ge5B(0)/16\ge1-3/32>27/32\ge b_1.
\]
Since $S_1=S_2$ and $F_1=F_2$ there, **$U\le W$ on $I$**.

For a density $k$ on $I$ write $u_k=\frac12\int kU$, $w_k=\frac12\int kW$ (all integrals on $I$ use Lebesgue measure). Write $u,w$ with no subscript for $k=1$. These discounted means lie in $[0,3/4]$, and $u_k\le w_k$. At $P_{n,s}$ use the pair for $k=k_{n,s}$ and at $G,H$ the uniform pair. The next table gives the values **averaged over entry coordinate** $z$, using $v,d$ for the relevant $u_k,w_k$.

|interval|mean leader value|mean follower value|
|---|---|---|
|$P$|$dv+3(1-d^2)/2$|$(1+d^2)/2$|
|$H$|$dv+3(1-d^2)$|$(1+d^2)/2$|
|$G$|$(1+v^2)/2$|$vd$|

To verify the first two rows, continuation for the leader gives at least 0 even under arbitrary $q$, whereas stopping gives $-1$. The follower then stops for $z>d$, continues for $z<d$, and may mix at equality. Integrate $(v,d)$ below $d$ and $(3z,z)$ or $(6z,z)$ above it. At $G$, on a reached leader continuation the follower continues ($d\ge0>-1$). For $z<v$, even an unreached continuation offers the leader at least $\min(2,v)=v>z$, so she continues. For $z>v$ she must stop, since any reached continuation gives her only $v$. Integrate $(v,d)$ below $v$ and $(z,0)$ above it. All threshold equalities are singletons of zero entry probability, irrespective of mixing.

Write $L_P(v,d),T_P(v,d)$ for the two entries of the $P$ row and similarly for $G,H$. Use angle brackets $\langle Y\rangle_x=\sum_{n,s}(\beta_n/2) k_{n,s}(x)Y_{n,s}$ (weights sum to 1), evaluating the $P$ row at its own means in each summand. Other rows are evaluated at $u,w$. At the reference means $v=d=1/2$, the three leader entries $P,H,G$ sum to $9/2$ and their follower entries sum to $3/2$. Thus the baseline states were chosen to give $b_1=0,b_2=m(x)$ at those means. Define the actual follower gap on $I$ by
\[
 D(x)=b_2(x)-m(x)=\big[\langle T_P\rangle_x+T_H+T_G-3/2\big]/16.
\]
From the table the sum of the two $P$ entries minus 2 is $d(v-d)$; the sum of all four $H,G$ entries minus 4 is $(v-d)((v+d)/2+2d)$. The baselines cancel these reference sums in $b_1+D$, hence
\[
 16(b_1(x)+D(x))=\langle d(v-d)\rangle_x+(u-w)((u+w)/2+2w)\le0. \tag{1}
\]
Equality holds at every $x$ if $U=W$ almost everywhere on $I$. This relation is the reason for the three different auxiliary reward rows.

## The two possible gap functions

$D$ is real analytic on $(-2,2)$ by its displayed series: each summand uses a constant and a monomial $x^n$ with coefficient bounded in absolute value by $2^{-n}$ (use $0\le T_P\le1$, both signs and the prefactors); the constants converge absolutely as well. In particular it is either identically zero on $I$ or has a zero set of measure zero there. Indeed at an accumulation point of zeros in this open interval the power series about the point can have no first nonzero coefficient. Vanishing on a neighborhood then propagates along the interval (the set where all derivatives vanish is both open and closed). Otherwise the zeros on the compact $I$ cannot accumulate and are finite.

**Case 1: $D$ is not identically zero.** If $D>0$, (1) gives $b_1<0$. Any reached leader continuation induces follower continuation, so would give $b_1$ rather than the attainable 0. Thus $p=1$ and $U=W=0$. If $D<0$, on a reached leader continuation the follower stops, so $U=W$ whether or not the leader stops. Ties form a null set, hence $U=W$ almost everywhere. Now (1) gives $b_1=-D$ everywhere. Where $D<0$ both possible follower actions after continuation give the leader strictly positive rewards ($m$ or $b_1$). Thus $p=0$ and $U=W=m$ there. Since $m>1$, both strict-sign regions give $(W-1)D<0$. It follows that $\int(W-1)D<0$ (a bounded measurable function strictly negative almost everywhere on a probability interval has negative integral).

But with $U=W$ almost everywhere we have $v=d$ in every row. Put $t(d)=(1+d^2)/2$ and $h(d)=t(d)+d^2$ (the latter is the uniform rows' combined follower value on this diagonal). Then
\[
 16\int(W-1)D=
 \sum_{n,s}(\beta_n/2)(2w_{k_{n,s}}-1)[t(w_{k_{n,s}})-t(1/2)]
 +(2w-1)[h(w)-h(1/2)]\ge0.
\]
This uses the normalization of each density, $t(1/2)+h(1/2)=3/2$, and monotonicity of both functions for nonnegative arguments. Bounded entries, bounded $W$ and summable weights justify termwise integration. This contradicts the strict negative sign.

**Case 2: $D$ is identically zero.** Here we do not assume equal player values. Pair $16D$ with $W-2w$, which has mean zero. All uniform terms drop out. In the probe terms subtract $t(w)$ since the weights sum to 1. We get
\[
 0=\sum_{n,s}(\beta_n/2)\,2(w_{k_{n,s}}-w)[t(w_{k_{n,s}})-t(w)].
\]
As $t$ is strictly increasing on $[0,3/4]$, all summands are nonnegative and every coefficient is positive. Thus every $w_{k_{n,s}}=w$. In particular $a=W-2w$ integrates to zero against 1 and against every $x^n$, by the formula for $k_{n,+}$. It follows that $a=0$ almost everywhere. For detail, linearity gives zero against polynomials. For any closed interval $J\subset I$ and integer $l\ge1$, the ramp $g(x)=\max(0,1-l\,\mathrm{dist}(x,J))$ is $l$-Lipschitz. Its Bernstein polynomial $\mathbb E[g(K/N)]$ with $K$ a sum of $N$ independent Bernoulli variables of mean $x$ is a polynomial in $x$ by the binomial formula. Its pointwise error is at most $l\sqrt{x(1-x)/N}\le l/(2\sqrt N)$, by Cauchy–Schwarz and the variance of the sum. Taking $N\to\infty$ gives $\int ag=0$ since the integration error is bounded by $\|a\|_\infty$ times the uniform error. Taking $l\to\infty$ gives zero integral on $J$ by dominated convergence. The finite measures with densities $\max(a,0)$ and $\max(-a,0)$ thus agree on all closed intervals, a generating intersection-stable family (including the empty set), hence agree on Borel sets. Applying this to $\{a>0\}$ and $\{a<0\}$ proves the assertion.

The main follower value is now the constant $2w$ almost everywhere. At **every** main state the tie $b_2=m(x)$ gives $W=(1-p)m(x)$. Since the strictly increasing $m$ takes value $2w$ at most once, $p>0$ almost everywhere. Whenever $p>0$ the leader uses a maximizing stop action, so her value equals its payoff 0. Hence $u=0$. Also $2w\le51/50$. Substitution in the gap gives
\[
 16D=2t(w)+uw-3/2=1+w^2-3/2\le 1+(51/100)^2-3/2<0,
\]
contradicting $D=0$. This exhausts the cases and rules out even a tie-randomizing feedback equilibrium. The nonconstant level $m$ matters here: a constant follower value cannot coincide with it on a positive-measure set.

## Exact checks

`check.py` checks the component masses and density bounds, reward and value estimates, both endpoint calibrations, threshold integrations, the sum factorization (1), the diagonal and centered integral identities and the final strict gap. It enumerates local mixed-policy cases on small rational grids using the action tests directly, and exhausts small discrete value profiles for finite moment probes, including equal values and unequal ones. These are exact checks on the arithmetic and sign arguments, not an inference of nonexistence from a finite approximation. Analyticity, moment uniqueness and the two-case contradiction for arbitrary measurable policies are proved above.

## Independent verification and scope

The independent checker `indep_check.py` was written from the source definitions and agrees with the stated finite checks; its recorded output is `results/indep_check.txt`. The first checker output is `results/check.txt`. Neither finite computation replaces the general proof above.

The counterexample concerns Definition 3.4 under the source's specified deviation convention. It does not resolve existence under additional assumptions.
