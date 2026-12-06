# A counterexample with two time scales

Source: When and Why is Optimistic Multiplicative Weights Slow? The Geometry of Energy Dissipation, arXiv:2605.13242v1.

**Question (unnumbered conjecture, Section 5, after Theorem 5.2).** “While we prove the result only for this low-dimensional regime, we conjecture that the same bound holds in higher dimensions. We expect our techniques will be useful for obtaining such a result, but we leave this for future work.” The explicit formulation, in **Remark L.2 (On Generalizing to Higher Dimensions)**, is: “We conjecture that OMWU still obtains a $\widetilde O(T^{-1/2})$ uniform best-iterate convergence rate in the general-dimension setting, and we leave this for future work.” Thus `problem.md` quotes the appendix wording, not the wording of Section 5; there is no numbered Conjecture. The bound being generalized is Theorem 5.2's $O(T^{-1/2}\sqrt{\log T})$ best-iterate duality gap for a $2\times2$ game with joint uniform initialization and an interior equilibrium. I checked Section 5 through the conclusion and the best-iterate statements and proofs in the appendices: K.1's gap obstruction uses nonuniform initialization, and L.1–L.3 prove the upper bound for two actions per player. Neither settles the conjecture.

**Result.** At one fixed admissible stepsize there are $4\times4$ games with unique interior equilibria for which the best duality gap up to $T$ is $\Omega(T^{-2/5})$ along an unbounded sequence of horizons, disproving the conjecture.

## Definitions and instance

$\Delta^m$ is the simplex of probability vectors on $m$ actions. The row distribution $p$ minimizes and the column distribution $q$ maximizes $p^TAq$. Their duality gap is
\[
 D_A(p,q)=\max_j(A^Tp)_j-\min_i(Aq)_i.
\]
Indeed linear optimization on a simplex takes an extremum at a pure action. A Nash equilibrium is a pair of mutual best responses, equivalently a zero of this gap; interior means all probabilities are positive. OMWU starts with $p_{-1}=p_0,q_{-1}=q_0$ both uniform. For $t\ge0$ multiply the probabilities coordinatewise by $\exp[-\eta A(2q_t-q_{t-1})]$ and $\exp[\eta A^T(2p_t-p_{t-1})]$ respectively and renormalize each vector to sum to one. Assumption 1 is $0<\eta\le1/[4(54\|A\|_2+9)]$ (spectral norm). The best iterate minimizes $D_A(p_t,q_t)$ over $1\le t\le T$. Uniformity at fixed dimensions forbids constants depending on the particular matrix, including its equilibrium coordinates; a tilde permits logarithmic factors in $T$.

Take any integer $k\ge1024$, and put
\[
 a=k^{-3},\quad b=k^{-2},\quad c=1/4,\quad e_0=k^{-12},\quad \eta=1/1024,\quad h=\eta/4,\quad s=hb.
\]
Each player chooses two bits: $(i,r)$ for row, $(j,l)$ for column. Use the following **single** payoff matrix:
\[
 4A_{ir,jl}=(i-a)(j-b)+ b(r-c)(l-c)
       +e_0(i-a)(r-c)(j-b)(l-c).\tag{1}
\]
All three unweighted terms have absolute value at most one, so $|A_{ir,jl}|\le3/4$ and $\|A\|_2\le\|A\|_F\le4$. Thus $\eta$ meets Assumption 1. The product Bernoulli laws of means $(a,c)$ and $(b,c)$ are fully mixed and equalize all opponent payoffs to zero, so they form a saddle of value zero. Any optimal column law must equalize all row payoffs: they are nonnegative with average zero against the fully mixed optimal row law (and conversely for row laws, with signs reversed). The three row functions $i-a,r-c,(i-a)(r-c)$ are linearly independent: taking the mixed finite difference isolates the product coefficient, then single differences isolate each remaining coefficient. The column functions have the same property. Since all three coefficients in (1) are nonzero, equalizing to zero forces the two centered means and their centered mixed moment to vanish. This fixes both Bernoulli means and the joint probability of two ones to the product of the means, hence fixes the full law. This proves uniqueness as well.

Use integer times
\[
 N=1/(ha),\qquad S=k^4/h,\qquad T=k^5/(64h)=64k^5.
\]
Here $N<S<T$. We show the second bit keeps the gap large through $S$, while the first bit keeps it large from $S$ through $T$.

## Marginal equations

Write $(u_t,U_t)$ and $(v_t,V_t)$ for the two marginal probabilities of one for row and column. Define $B_t(f)=\sum_{d=0}^{t-1} f_d+f_{t-1}-f_0$ for $t\ge1$, and $B_0(f)=0$. This is the sum of $2f_d-f_{d-1}$ for $0\le d<t$ since $f_{-1}=f_0$. With $\sigma(z)=1/(1+\exp(-z))$, define scores
\[
 x_t=-hB_t(v-b),\quad y_t=hB_t(u-a),\quad X_t=-sB_t(V-c),\quad Y_t=sB_t(U-c).
\]
Their sigmoids approximate the corresponding marginals in the following precise sense: the log odds of $u_t,v_t,U_t,V_t$ differ from $x_t,y_t,X_t,Y_t$, respectively, by at most $s$ for $0\le t\le T$. In fact, summing log updates from the uniform law, the row log probabilities up to a common constant are
\[
 (i-a)x_t+(r-c)X_t+(i-a)(r-c)Z_t,
 \quad Z_t=-he_0 B_t\big(\mathbb E_{q_d}[(j-b)(l-c)]\big),
\]
where the argument denotes the sequence indexed by $d$. The analogous column formula uses $y_t,Y_t$ and a positive sign for the mixed score. Each mixed score has magnitude at most $he_0(t+2)\le s$: indeed $h e_0(T+2)/b=k^{-5}/64+2h k^{-10}\le h$ for $k\ge1024$. Conditional on the other bit, the log odds of a bit equal its single score plus the mixed score times a centered bit, hence lie within $s$ of the single score. Averaging conditional probabilities preserves the interval between the two endpoint sigmoids. In particular each marginal differs from its score sigmoid by at most $s/4$ since $\sigma'=\sigma(1-\sigma)\le1/4$. This argument does not suppose independence of the iterates.

## The first bit: delayed recovery

For $0\le t\le N$ the sum defining $y_t$ gives $y_t\ge-h a t-h$ (the endpoint correction in a marginal sum has magnitude at most one). Thus $y_t-s\ge-2$ and $v_t\ge1/(1+\exp(2))\ge1/10$. Here $\exp(1)<3$ by its factorial series, bounding the tail from degree two by a geometric series with first term $1/2$ and ratio $1/2$ (strict after the first term). As $1/10-b\ge1/16$, for the same times $x_t+s\le-ht/16+h+s$. Consequently $u_t\le 2\exp(-ht/16)$: use $\sigma(z)\le\exp z$ and $\exp(h+s)\le1/(1-h-s)\le2$ by the exponential series. We obtain
\[
 h\sum_{d=0}^{N-1}u_d\le 2h/(1-\exp(-h/16))\le 2h+32\le34,
\]
where $\exp(z)\ge1+z$ for $z=h/16$ was used.

For $N\le t\le T$, keep just the first $N$ nonnegative $v_d$ terms when bounding $x_t$ above. This gives
\[
 x_t+s\le -hN/10+htb+h+s\le -1/(16a),
\]
since $hTb=1/(64a)$ and $1/10-1/64-a(h+s)\ge1/16$. Thus $u_t\le512a^2\le a/2$, by $\exp(z)\ge z^2/2$ at $z=1/(16a)$. For $S\le t\le T$ split the sum in $y_t$ at $N$ to get
\[
 y_t+s\le34+h+s-ha(t-N)/2\le34+h+s-(k-1)/2\le-k/4.
\]
It follows that $v_t\le384/k^3\le b/2$, using $\exp(z)\ge z^3/6$ at $z=k/4$. The first marginal has spent so long small that the column marginal has crossed below half its equilibrium value.

## The second bit: persistence on the early interval

Set $H(X,Y)=L(X)+L(Y)$ with $L(z)=\log(1+\exp z)-cz$. This is convex because $L''=\sigma'\ge0$, with gradient $g_t=(\sigma(X_t)-c,\sigma(Y_t)-c)$ at the scores. Set $m_t=(U_t-c,V_t-c)$ and define the rotation $R(d,f)=(-f,d)$. The score increment equals $sR(2m_t-m_{t-1})$, so its max norm is at most $3s$. Set the scores at $-1$ equal to zero as at time zero. The derivative bound on $\sigma$ gives $\|g_t-g_{t-1}\|_\infty\le3s/4$; the log odds estimate gives $\|m_t-g_t\|_\infty\le s/4$ (also at $-1$). Hence
\[
 \|2m_t-m_{t-1}-g_t\|_\infty\le3s/4+3s/4=3s/2.
\]
Since $g_t\cdot Rg_t=0$ and $\|g_t\|_1\le2$, convexity bounds the change in $H$ below by its gradient times the increment, in turn at least $-3s^2$. Up to time $S$ the total possible decrease is at most $3s^2 S=3h$.

To convert this to a gap, let $H_*$ be the minimum at both scores equal to $\log(c/(1-c))$ (where the gradient vanishes). Subtracting that minimum gives the sum over the two sigmoid probabilities $z$ of
\[
 K(c,z)=c\log(c/z)+(1-c)\log((1-c)/(1-z)),
\]
as follows by substituting the log odds into $L$. Initially this sum is at least $1/4$: $K(d,1/2)\ge 2(d-1/2)^2$ for $0<d<1$, by integrating its second derivative $1/[d(1-d)]\ge4$ from the stationary zero at $1/2$. On the other hand $K(c,z)\le(c-z)^2/[z(1-z)]$ by $\log v\le v-1$ on each term. If both sigmoid probabilities are within $1/16$ of $c$, the sum is at most $2/33$ since $3/16\le z\le5/16$. This contradicts $H-H_*\ge1/4-3h>2/33$. Therefore for every $0\le t\le S$ at least one of $|U_t-c|,|V_t-c|$ is at least $1/16-s/4\ge1/32$.

## Gap and conclusion

For the binary payoff $(i-\alpha)(j-\beta)$ with $0<\alpha,\beta<1$ and marginal probabilities of one $u,v$, the column maximum is $\max\{-\beta(u-\alpha),(1-\beta)(u-\alpha)\}$ and the negative row minimum is $\max\{\alpha(v-\beta),-(1-\alpha)(v-\beta)\}$. Both are nonnegative; their sum is the binary gap. Removing the mixed term in (1) gives exactly one quarter the sum of the first binary gap and $b$ times the second, because a pure best response chooses the two bits independently, even against correlated play. Restoring that term reduces the gap by at most $e_0/2$: each pure payoff changes by at most $e_0/4$.

Up to $S$ the second binary gap is at least $(1/4)(1/32)$ by the maxima formula with $\alpha=\beta=c$. From $S$ through $T$ the first binary gap is at least $(1-a)(b-v_t)\ge b/4$. In either case $D_A(p_t,q_t)\ge b/512-e_0/2\ge b/1024$. Since $b=(64/T)^{2/5}$, this lower bound exceeds any fixed multiple of $T^{-1/2}(1+\log T)^C$ for all sufficiently large $k$ and any fixed $C\ge0$ (the ratio contains $T^{1/10}$, which dominates logarithmic powers by the exponential series). The stepsize and dimensions never vary.

**Exact checks.** `check.py` checks the rational constant inequalities used in the time-interval certificate at their worst endpoints, constructs the matrices and equilibria directly, enumerates small rational mixed strategies against all pure responses, and encloses initial OMWU steps of the counterexample by rational intervals. The all-time verification uses the sum bounds above, not an attempted floating-point simulation through $64k^5$ steps. The convexity, conditional-odds and series arguments are analytic.
