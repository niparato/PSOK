# Fixed discount and polynomially bounded integer rewards

**Question (arXiv:2506.12254v1; unnumbered, Section 5, “Extensions”, paragraph “Discounted-sum Objectives”, p. 9).** With line breaks and mathematical typography restored:

> It is an open question whether our techniques can be extended to obtain a similar lower bound for a discounted-sum objective with a constant discount factor. In this setting, a lower bound of Ω(n²) on the number of iterations would be tight up to a factor of log n to the upper bound due to Hansen et al. [2013], which applies not only to DMDPs, but also stochastic MDPs and in the 2-player setting.

**Result (partial).** For every fixed real discount factor $0<g<1$, on every $n$-vertex DMDP with integer weights of magnitude polynomial in $n$, Howard policy iteration takes $O_g(n\log^2(2n))$ iterations (for a fixed polynomial bound), so a quadratic construction cannot retain the paper's polynomial weight bound.

`problem.md` places the question in Section 6; it is in Section 5, and is not Conjecture 3.1. I checked Theorem 3.2 and its proof in Section 4 (mean payoff), the two extensions in Section 5 (initial policy and discounts depending on $n$), Section 6 (conclusion), and the supplementary Sections A and B (pictures of the policy sequence). None of those sections gives the upper bound proved here. The question does not require polynomial weights. Hansen, Worst-case Analysis of Strategy Iteration and the Simplex Method (2012), Theorem 6.4.1, already gives a quadratic lower bound for fixed discount with unrestricted weights; at discount 1/2 its integer weights grow exponentially beyond any polynomial bound. Scherrer, arXiv:1306.0386v4, gives a general fixed-discount O_g(m) upper bound. It is stronger on sparse graphs, while the bound here improves it for sufficiently dense graphs with polynomially bounded integer weights. The two bounds combine as O_g(min{m,n log^2(2nW)}).

## From policy iteration to a set of error sizes

Use the graph definition in Section 2: a nonempty finite ordered vertex set, an edge set contained in the ordered vertex pairs, at least one outgoing edge per vertex, and an integer reward $w_{vu}$ per edge. Write $W=\max(1,\max_{vu}|w_{vu}|)$. A positional policy $s$ chooses one successor $s(v)$ at each vertex. Its value $V_s(v)$ is the sum of rewards on the resulting infinite run, with the reward at time $i$ multiplied by $g^i$, starting at $i=0$. Use the discounted appraisal $w_{vu}+gV_s(u)$, not the mean-payoff pair. From any initial policy, simultaneously choose a maximizer at each vertex, retaining the incumbent on a tie if possible and otherwise using the least index. Count a changing update as one round; add one for the final unchanged greedy test.

Let $V$ be the supremum of discounted return over all runs from each vertex. All returns are bounded in magnitude by $W/(1-g)$. Splitting off the first edge shows $TV=V$ for $(TX)(v)=\max_u(w_{vu}+gX(u))$ (all maxima here are over outgoing neighbors). A policy attaining these maxima at $V$ has value $V$: iterate the equality along its path and let the bounded discounted tail go to zero. Fix one such policy $s_*$.

Define the nonnegative **slack** $b_{vu}=V(v)-w_{vu}-gV(u)$. For policy $s$ let $E_s=\max_v (V(v)-V_s(v))$ and $b_s=\max_v b_{v,s(v)}$. Subtract the evaluation equation $V_s(v)=w_{v,s(v)}+gV_s(s(v))$ from the slack equation. The error at $v$ is its chosen slack plus $g$ times the error at its successor. Hence
\[
 b_s\le E_s\le b_s/(1-g).
\]
In particular, a nonzero error is within a fixed ratio of some **positive edge slack**, irrespective of how many policies there are.

If $s'$ is the greedy update, $TV_s\ge V_s$ by the incumbent choices. The affine map $X\mapsto (w_{v,s'(v)}+gX(s'(v)))_v$ first sends $V_s$ to $TV_s$, then increases it weakly by monotonicity; its iterates converge to $V_{s'}$ by expansion along the path. Thus $V_{s'}\ge TV_s\ge TV-gE_s=V-gE_s$, or $E_{s'}\le g E_s$. A positive error forces a change; at zero error the incumbent attains the maximum everywhere and is retained.

## A polynomial estimate for arbitrary real discounts

A small *single* slack need not admit a useful lower bound for all real $g$. Instead we bound the number and widths of intervals containing the sizes of **all** slacks. All logarithms below are natural.

**Lemma.** Let $d,H\ge1$ be integers. Take any finite list of integer polynomials of degree at most $d$, coefficients of absolute value at most $H$, and nonzero values at $g\in(0,1)$. Define
\[
 r=(1+g)/2,\quad a=r-g,\quad D=2d+1,\quad B=2^d(d+1)H,\quad C=D\,D!\,H^{D-1}B.
\]
There exist at most
\[
 J=1+\left\lfloor\frac{\log((d+1)H)}{\log(1/r)}\right\rfloor
\]
positive numbers $L$ such that every absolute evaluation belongs to one of the intervals
\[
 [L g^d a^d/C,\ L B^2]. \tag{1}
\]

*Proof.* The empty list needs no intervals. Strip all factors $z$ from the polynomials; this does not change the bounds on coefficients and degree, and multiplies the stripped evaluations by factors between $g^d$ and $1$ when we restore the powers. Order the stripped polynomials $p_1,\ldots,p_m$ by nondecreasing $|p_i(g)|$, with ties arbitrary. In particular $|p_1(0)|\ge1$.

For a nonzero polynomial $f$ with leading coefficient $c$ and complex roots $\alpha$ counted with multiplicities, put $M(f)=|c|\prod_\alpha\max(1,|\alpha|)$ (empty product $1$). This quantity is multiplicative and at least $1$ for nonzero integer polynomials. For any $p_i$ it is at most $(d+1)H$: replace each factor $z-\alpha$ for $|\alpha|<1$ by $1-\bar\alpha z$. This preserves the modulus on the unit circle, where $|p_i|\le(d+1)H$, and the modified polynomial's constant coefficient has modulus $M(p_i)$. That coefficient is the average of the polynomial over the $(d+1)$st roots of unity, by summing geometric series, proving the bound. Consequently any integer divisor $f$ of $p_i$ with integer quotient has $M(f)\le(d+1)H$. Its sum of absolute coefficients is at most $|c|\prod(1+|\alpha|)\le 2^d M(f)\le B$ by expanding its factorization. This also bounds $|f(g)|$ above.

For a prefix through $p_j$ let $h$ be its gcd over the rationals, scaled to primitive integer coefficients (gcd of coefficients $1$) and positive leading coefficient. It divides every prefix member over the integers: a rational quotient can be written as a reduced rational scalar times a primitive integer polynomial. The product of two primitive integer polynomials is primitive, since for any prime their reductions are both nonzero and have nonzero product. Integrality therefore forces the scalar's denominator to be $1$. In particular both $h$ and $p_j/h$ have the divisor bounds just proved, so $|p_j(g)|\le B|h(g)|$.

We also have $|h(g)|\le C|p_j(g)|$. Here are the degree and coefficient details, important because the prefix length may be large. Over the rationals $h$ belongs to the polynomial ideal generated by the prefix: dividing by a nonzero element of least degree of that ideal gives zero remainder for every ideal member by minimality, so that element is a common divisor and, as a combination, is divisible by every common divisor. In a representation $h=\sum_i u_i p_i$, reduce $u_i$ for $i>1$ modulo $p_1/h$, absorbing the removed terms into $u_1p_1$ since each $p_i/h$ is a polynomial. If $p_1/h$ is constant just use $h=(h/p_1)p_1$. Otherwise the remaining nonzero $u_i$, $i>1$, have degree less than $\deg(p_1/h)\le\deg p_1$. Thus the remaining $u_1p_1=h-\sum_{i>1}u_i p_i$ has degree at most $\deg p_1+d$ if nonzero. All nonzero multipliers now have degree at most $d$.

In the $D$ coefficient rows for degrees $0$ through $2d$, the columns of $z^k p_i$ ($0\le k\le d,\ i\le j$) therefore span $h$. Choose a basis of columns of rank $s\le D$ and $s$ rows giving a nonsingular square minor. Its determinant is a nonzero integer. By Cramer's rule each basis coefficient for $h$ has magnitude at most $s!H^{s-1}B$: every numerator determinant term uses one entry from $h$ and $s-1$ column entries. Evaluation of each basis column at $g$ has magnitude at most $|p_j(g)|$ by the ordering and $g<1$. Summing gives the claimed bound with $C$.

Let $L$ be the product of $|g-\alpha|$ over the roots of $h$ with $|\alpha|\le r$. It is positive since $h$ divides $p_1$ and $p_1(g)\ne0$. The remaining part of $|h(g)|$ (including its leading coefficient) is at least $a^d$, since each outside distance is at least $r-g=a\in(0,1)$ and the leading coefficient has magnitude at least $1$. It is at most $2^d M(h)\le B$ since each distance is at most $2\max(1,|\alpha|)$. Together the inequalities give $La^d/C\le |p_j(g)|\le L B^2$.

As the prefix grows, its gcd divides the preceding gcd over the rationals, so the multiset of roots in the disk can only lose members. Initially there are at most $J-1$: if $k$ roots of $p_1$ have modulus at most $r$, then
\[
 (1/r)^k\le\prod_{|\alpha|<1}1/|\alpha|=M(p_1)/|p_1(0)|\le(d+1)H.
\]
There is no root at zero after stripping. Thus there are at most $J$ distinct inner multisets, including the possibility of the empty multiset, even if the gcd outside the disk changes many times. Restoring the powers of $g$ proves (1). $\square$

## Applying the estimate

Determinism now matters: from each vertex, $s_*$ gives a path with a prefix of length $p\ge0$ followed by a repeated cycle of length $c\ge1$, where $p+c\le n$ by taking the first repeated vertex. With consecutive rewards $w_i$, define
\[
 P_v(z)=(1-z^c)\sum_{i=0}^{p-1} w_i z^i+z^p\sum_{i=0}^{c-1}w_{p+i}z^i.
\]
Then $V(v)=P_v(g)/(1-g^{c_v})$, $c_v=c$, by the geometric series. The numerator has degree at most $n-1$ when nonzero and each coefficient has magnitude at most $3W$ (three signed contributions). For edge $(v,u)$ form
\[
 Q_{vu}=P_v(1-z^{c_u})-w_{vu}(1-z^{c_v})(1-z^{c_u})-zP_u(1-z^{c_v}),
\]
where the products with $P_v,P_u$ mean polynomial multiplication. The slack is $Q_{vu}(g)/[(1-g^{c_v})(1-g^{c_u})]$. All $Q$ have degree at most $d=2n+1$ if nonzero and coefficient magnitudes at most $H=16W$ (bounds $6W,4W,6W$ on the summands). Each denominator is between $(1-g)^2$ and $1$.

Use the lemma on the numerators of the positive slacks only, with these $d,H$. If there are none, every policy has zero error. Otherwise every positive $E_s$ lies in an interval
\[
 [L g^d a^d/C,\ L B^2/(1-g)^3]
\]
by the slack-to-error bounds. Each interval has endpoint ratio $F=C B^2/[(ga)^d(1-g)^3]$. If the error sequence visits a positive interval $t\ge1$ times then its last such error is at most $g^{t-1}$ times its first, so $t\le 1+\lfloor\log F/\log(1/g)\rfloor$. Counting even overlapping intervals gives an explicit bound, **including** the final unchanged test:
\[
 1+J\left(1+\left\lfloor\frac{\log F}{\log(1/g)}\right\rfloor\right). \tag{2}
\]
For fixed $g$, $J=O_g(\log((d+1)H))$ and $\log F=O_g(d\log((d+1)H))$: directly substitute $B,C$, using $D!\le D^D$. Thus (2) is $O_g(n\log^2((2n+2)16W))$. For $W\le A n^k$ with fixed $A\ge1,k\ge0$, this is $O_{g,A,k}(n\log^2(2n))=o(n^2)$. In particular the weights in the displayed construction of Section 4.1 are polynomial, so changing only its discount to any one fixed $g$ cannot work. This proof does not assume rationality or a Diophantine approximation bound on $g$.

**Exact checks.** `check.py` enumerates small graphs and policies as described in its source. It reconstructs the discounted values by summing lassos, checks them against the evaluation equations, computes optimal values by maximization over all policies, and checks the slack polynomials, their degree/height, the gap/error comparison, the greedy contraction and (2). It checks the interval count by exact endpoint ratios rather than logarithm approximations, and also exercises (1) on a list with separated evaluation sizes. These are finite tests; the gcd argument and the asymptotic bound above do not rely on extrapolating them. The separately written [independent checker](check/independent_check.py), sharing no code with `check.py`, exhausts all graphs and starts for $1\le n\le3$, weights in $\{-2,-1,0,1,2\}$ and four rational discounts through 5,196,804 representative graph/discount pairs and 85,133,752 starts, checking the evaluation, slack, contraction, termination and round bounds, plus 615,600 edge polynomial identities and 8,393 polynomial-list/discount cases with exact prefix gcds and interval covers. See its [normal record](results/independent_check.txt) and [three caught mutations](results/independent_check_mutate.txt); relabeling is covered by checking all tied non-incumbent maximizing choices while always retaining a maximizing incumbent, and the source constructions $P_1$–$P_3$ are not tested by it, because this solution does not restate their definitions.

Source: Ali Asadi, Krishnendu Chatterjee, and Jakob de Raaij, *Lower Bound on Howard Policy Iteration for Deterministic Markov Decision Processes*, arXiv:2506.12254v1.
