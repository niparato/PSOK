# Two regular bidders: a lower bound and a reduction of the candidate test

**Question.** *Robust Scale-Free Auctions*, arXiv:2608.02479v2, §8, “Conclusion,” p. 30, unnumbered open problem and conjecture (math typography restored):

> The most immediate open problem is to determine the exact unrestricted value for two regular bidders and, if it is attained, characterize an optimal mechanism. Appendix H constructs a candidate saddle point and proves from its distribution component that $\rho^\star_{2,\mathrm{reg}}\leq\rho_\star=0.532136\ldots$. We conjecture that this upper bound is tight and attained by the candidate mechanism.

**Result (partial).** A lottery between second price and one random-favorite auction guarantees **0.53045** for every regular law; for the parameters in the Appendix H candidate box, a counterexample to the proposed guarantee need only be sought on curves with monopoly quantile in **$(0.04,0.26)$** and a straight segment from the monopoly point to $(1,0)$.

### What is and is not certified

The lower bound $0.53045$ holds for every regular law and needs nothing from Appendix H. The reduction of the candidate test is proved for **every** parameter $(g,r,w)$ in the box $[0.913548,0.913550]\times[2.196981,2.196983]\times[0.331176,0.331178]$ around the Appendix H candidate. That the paper's exact candidate root of equation (H-1) lies in this box is taken from the paper; it is not certified independently here (no exact root isolation is done).

`check.py` reuses the curve class `Curve` of `indep_check.py`, so the two files must stay in the same folder. `indep_check.py` does not import `check.py`.

### Scope

Two values are independent draws from the same nonnegative law $F$ of positive finite mean. Write $V(u)=\inf\{v:F(v)\ge1-u\}$ for $0<u<1$ and sample values as $V(U)$ at uniform quantiles. Regularity means concavity of $R(u)=uV(u)$ with $R(0)=0$ and the one-sided limit at 1. This includes atoms. The benchmark $\mathrm{OPT}_2(F)$ is the supremum of revenue over Borel feasible DSIC, ex-post IR single-item mechanisms knowing $F$, with normalized zero payments at own report zero. Feasibility bounds the sum of allocations by one; truthfulness and nonnegative utility (value times allocation minus payment) are required against every opponent report, in expectation over internal randomness. Scale-freeness means that common positive scaling of reports preserves allocations and scales payments by that factor. The value in the question is the supremum over such scale-free mechanisms of their infimum revenue/benchmark over regular $F$. “Unrestricted” permits allocation to a lower bidder.

The question is in the Conclusion rather than §7 as suggested by `problem.md`. I checked Theorem 7.3 and the appendices through the last result, Proposition H.3. Theorem 7.3 gives the guarantee of a particular lottery; H.3 gives an upper bound on all lotteries, not a matching guarantee. Appendix H uses a curve which is a convex combination of three triangles $R_q(u)=\min(u/q,(1-u)/(1-q))$, $0<q<1$. Its equations (H-1)–(H-2) specify the distribution parameters and the lottery parameters $(g,r,w)$; the candidate mixes second price and random favorite with weights $1-2w,2w$. The quoted $\rho_\star$ is the reciprocal of the benchmark for that curve. We use a **box** of radius $10^{-6}$ in each coordinate about $(.913549,2.196982,.331177)$ as reported in (H-2), not an exact-root computation. The box results below hold for *all* parameters in it. The unrestricted lower bound does not depend on any numerical result from H.

### Auctions and the benchmark

Second price allocates to a highest bidder (fixed priority on ties) and charges the lower bid. In random favorite, choose the favorite uniformly and offer her $g$ times the other's bid; failing acceptance, offer the nonfavorite $r$ times the favorite's bid. Here $0<g<1<gr$. Both accept weakly at their critical prices, with favorite priority at two zeros. The two acceptance regions are disjoint off two zeros. With either rule each bidder has an upper winning interval, paying its infimum on wins and zero otherwise; endpoint conventions do not affect truthful optimality. This proves DSIC and IR; the rules are Borel, feasible, normalized and scale-free, as are their lotteries.

Let $Q(z)=\Pr[X\ge z]$, $P(z)=zQ(z)$, and set
\[
 K_1=\mathbb E\min(X,Y)=2\int_0^1 R(u)du,\qquad K_t=2\int_0^1 P(tV(u))du\quad(t\ne1),
\]
where $X,Y$ are iid; the larger quantile has density $2u$. These formulas count payments, not allocation to virtual values. In particular the separate tie convention for $K_1$ matters. Our explicit lottery has revenue $A K_1+B(K_g+K_r)$ with
\[
 (A,B,g,r,L)=(.414,.293,.905,2.335,.53045).
\]
Use probabilities $A,2B$, respectively. Below we also allow positive coefficients $A,B$ that merely lower-bound revenue in this form.

Rescale so $\max R=1$. Indeed $uV(u)\le\int_0^u V\to0$ by finite mean, so $R$ is continuous at zero, in the interior by concavity, and at 1 by definition. The maximum is positive. Let $q$ be its first maximizing quantile and $p=1/q$; $0<q\le1$. We use endpoint limits of inverse demand. One has $Q(p)=q$ since $V(q)=p$ and a larger accepting mass would violate the maximum. In general $P(z)\le1$: $V(Q(z))\ge z$ for positive accepting mass, by continuity. $P$ is nondecreasing up to $p$ and nonincreasing thereafter. Indeed between the minimum and maximum support prices (including attained endpoints) continuity of inverse demand gives $P(z)=R(Q(z))$, also on atoms at their weak price. Use monotonicity of $R$ on each side of $q$; below the minimum $P(z)=z$ and above the support $P(z)=0$.

Define $\Delta=2\int_0^q(R(u)-u/q)du\ge0$. Then
\[
 \mathrm{OPT}_2(F)=2-q+\Delta. \tag{1}
\]
For the upper bound, conditional on an opponent report a DSIC allocation $x(v)$ is nondecreasing with payment $vx(v)-\int_0^v x(z)dz$. Indeed DSIC bounds the truthful utility increment by the lower and upper rectangle sums for the integral, agreeing as the mesh tends to zero. Layer $x$ into indicators $1_{x(v)\ge y}$ integrated over $0<y\le1$. For a nonempty winning interval the formula charges its infimum on wins. If its win probability is $h>0$, price times $h$ is at most $R(h)$, since its winning quantiles form an initial interval of length $h$. The zero-probability case contributes zero. Write $R(h)=\int_0^h R'(u)du$ by concavity and endpoint continuity (first integrate on interior compacts; the monotone derivative has integrable absolute value since the curve rises and then falls). Integrating the level bounds and using independence bounds expected payment by expected derivative times allocation. Feasibility bounds the sum by the largest positive derivative, or zero if neither is positive. Since $R'$ is nonincreasing and nonnegative up to $q$, the expectation is $2\int_0^q(1-u)R'(u)du=2-q+\Delta$. For the reverse inequality use second price with reserve $p$: it earns $p[1-(1-q)^2]$ plus $\mathbb E[(\min(X,Y)-p)_+]=\Delta$. In particular division by the benchmark is valid.

### Removing the part below the monopoly price

Define $F_0$ by keeping $R$ up to $q$ and following the chord from $(q,1)$ to $(1,0)$ thereafter. At $q=1$ take $F_0=F$. The curve $R_0$ is concave (slopes on the left of the maximum are nonnegative), with nonincreasing continuous inverse demand $V_0=R_0/u$. It is the curve of the law of $V_0(U)$ by monotonicity and continuity. It has the same $q$, high values and benchmark. The original values dominate $V_0$ pointwise. Put
\[
 E=2\int_q^1(R-R_0),\qquad h_r(q)=\frac{rq}{1+(r-1)q}.
\]
One has $0\le E\le1-q$ by the chord and $R\le1$. We claim
\[
 K_1(F)-K_1(F_0)=E,\quad K_g(F)-K_g(F_0)\ge gE,\quad K_r(F)-K_r(F_0)\ge-2h_r(q)E. \tag{2}
\]
The first is the area formula. For the second, opposing values up to quantile $q$ are unchanged, while the receiving values have only increased. For an opposing quantile $u>q$ let $w(u)=g+(1-g)u$. The chord to $(1,0)$ yields $V(u/w(u))\ge gV(u)$, by dividing $R(u)(1-u/w(u))/(1-u)$ by $u/w(u)$. Thus $P(gV(u))\ge gR(u)/w(u)$, with equality for $F_0$ on the strictly descending inverse demand $(1-u)/((1-q)u)$. Integrating gives the claim since $w\le1$.

For the third claim suppose $q<1$ (otherwise all differences vanish). The payment kernel can only increase from increasing the receiving values. It suffices to bound the loss with receivers held at $F_0$ and opposing bids increased on $u>q$. To do this let $P_0$ be posted revenue under $F_0$ and define $D(z)=0$ for $z\le p$, $D(z)=1-P_0(z)$ otherwise. It is nondecreasing into $[0,1]$ by regularity. For $z_0\le z_1$, $P_0(z_0)-P_0(z_1)\le D(z_1)-D(z_0)$ by monotonicity below $p$ and the monopoly bound. Integrate this last difference by layers: a positive layer can only be crossed at a price $d\ge p$ with $rV_0(u)\le d\le rV(u)$ (use the infimum of the upper level interval). Prices $d>rp$ cannot occur here.

For $p\le d\le rp$ put $z=d/r$, $H=1/(1+(1-q)z)$ and $s_z=Q(z)\ge q$. The crossing set on $u>q$ has length at most $s_z-H$ since $V_0(u)\le z$ there only for $u\ge H$. To bound $s_z$, cap the original values at $p$. Their curve is $u/q$ up to $q$, then $R$, of twice area $1+E$. It lies above the polygon with vertices $(0,0),(q,1),(s_z,s_z z),(1,0)$ by concavity and $V(s_z)\ge z$. If $s_z=q$ or 1 use vertical segments of zero area. Twice the polygon area is $s_z[1+(1-q)z]$. Thus $s_z-H\le EH\le E h_r(q)$ since $z\ge p/r$. Every layer costs at most this length, and integration and the factor two in $K_r$ prove (2), without differentiating through an atom.

In particular, whenever $A+Bg\ge2B h_r(q)$ the weighted revenue at fixed curve up to $q$ is minimized by extending it with the chord. Without this condition the loss relative to $F_0$ is at most $(1-q)[2Bh_r(q)-A-Bg]_+$, writing $[x]_+=\max(x,0)$.

### Counting revenue from the part above the monopoly price

For a top quantile $qv$, $0<v<1$, write $y=V(qv)/p$. Thus $1\le y\le1/v$ and $\Delta=2q\int_0^1 v(y-1)dv$. On $F_0$ the second-price term is $1+\Delta$. First count baseline markups for the triangle at $q$ (at $q=1$ use the constant law), and baseline discounts **only** from opponents at $u>q$. Write their respective kernels as $k(q),d_g(q)$. For $q<1$ they are
\[
 k(q)=2(1-q)\int_0^1(1-x)h_r'(q+(1-q)x)dx,\quad
 d_g(q)=2g(1-q)\int_0^1\frac{1-x}{w(q+(1-q)x)}dx.
\]
Here $h_r(u)=ru/(1+(r-1)u)$. For markups the opposing quantiles below $h_r(q)$ generate no revenue; at $h_r(u)$ with $u>q$ the markup price is exactly triangle demand at $u$, so substitute the opposing quantile $h_r(u)$ and then $u=q+(1-q)x$. Discounts use the equality in the proof of (2). Both integrals vanish at $q=1$.

In raising a triangle's top values to the actual top values of $F_0$, none of the baseline markup payments is lost (they all came from opposing quantiles $>q$ at prices $\le p$). Moreover a receiver at $qv$ now accepts additional markups from bottom opponents offering between $p$ and $pt$, $t=\min(y,r)$. For $q<1$ this contributes, before averaging and doubling, the integral of $rV_0(u)$ from $rq/J$ to $rq/H$, where $H=1-q+rq$, $J=t(1-q)+rq$. These are the inverse prices on the bottom, with the isolated endpoints irrelevant. The integrand is convex there, so a lower bound is interval length times the value at the midpoint. Direct substitution gives
\[
 M(q,t)=r(1-q)(t-1)\left[\frac1{HJ}+\frac{t-1}{J(H+J)}\right]. \tag{3}
\]
Indeed the length divided by $q$ is $r(1-q)(t-1)/(HJ)$ and the midpoint price times $q$ is $1+(t-1)H/(H+J)$. At $q=1$ take $M=0$, still valid. This lower bound increases in $t$ (both the length and midpoint price increase) and decreases in $q$ for fixed $1\le t\le r$ ($H,J$ are nondecreasing).

Let $\pi=P_0(gpy)$ be the actual discounted revenue at $qv$. If $gy\le1$, then $\pi=gy/[q+(1-q)gy]$ by bottom demand (also true at $q=1$). Above this range let $m(z)=Q_0(pz)/q$ for $z\ge1$. Then $\pi=gy\,m(gy)$. We use the following elementary interpolation: if prices $z_1<z_2$ are attained or exceeded at positive relative quantiles $v_1\ge v_2$, then at $z=(1-f)z_1+fz_2$ with $0\le f\le1$,
\[
 m(z)\ \ge\ [(1-f)/v_1+f/v_2]^{-1}. \tag{4}
\]
Indeed the revenue chord through the lower endpoints $(qv_i,v_i z_i)$, divided by the quantile and by $p$, is affine in reciprocal relative quantile, taking values $z_i$ at $1/v_i$. Equal quantiles give the same bound directly. This argument uses only concavity, including at a constant top price.

Write $s=\Pr[V(U)>p/g]/q\le g$, by the monopoly bound. If $s>0$, $y(s)=1/g$ by continuity and $s<1$. If $v\ge s$, the chord from $s$ to 1 gives
\[
 y(v)\ge 1+(1/g-1)\frac{s(1-v)}{v(1-s)} \tag{5}
\]
(the trivial bound when $s=0$). For $gy>1$, (4) applies with relative quantiles $1,v$ at prices $1,y$; also with $1,s$ at prices $1,1/g$ if $gy\le1/g$, or $s,v$ at $1/g,y$ otherwise. The nontrivial latter cases have $v\le s$. Always $m(gy)\ge v$ when $gy>1$.

Combining (1)–(3), the weighted revenue **minus** $L\,\mathrm{OPT}_2(F)$ is bounded below by
\[
 A+B(k+d_g)-L(2-q)-(1-q)[2Bh_r(q)-A-Bg]_+
 +2q\int_0^1\big[(A-L)v(y-1)+B M(q,\min(y,r))+B\pi\big]dv. \tag{6}
\]
Unlike a bound that simply charges a loss on opponents above $p/g$, this counts both the additional *aggressive* sales and the remaining *discounted* sales. Crucially, $s$ is shared by all quantiles of the same law.

### Exact certificate for (6)

Here are the finite inequalities checked by `followup_certificate()` in `check.py`. This is interval coverage of (6), not an assumption that distributions live on the meshes. There are two runs:

| $A,B,g,r,L$ | monopoly quantiles covered | numbers $n_v,n_s$ |
|---|---|---|
| $.414,.293,.905,2.335,.53045$ | $[0,1]$ | $384,96$ |
| $.33764,.33117,.913550,2.196983,.532137$ | $[0,.04]\cup[.26,1]$ | $192,48$ |

For a closed $q$ interval $[a,b]$ take the polynomial
\[
 S(q)=\sum_{j=0}^{32}\frac{2B}{j+2}\left[\frac{j+1}{r}(1-1/r)^j+g(1-g)^j\right](1-q)^{j+1}.
\]
This underestimates $B(k+d_g)$: expand the positive series for $h_r'(u)=r/(1+(r-1)u)^2$ and $1/w(u)$ in $1-u=(1-q)(1-x)$ and integrate using $\int_0^1(1-x)^{j+1}dx=1/(j+2)$. The geometric bases are less than one uniformly. Replace $S$ by its midpoint tangent (lower by convexity). Let $C$ be the minimum at the two endpoints of $A+\text{tangent}-L(2-q)$, minus $(1-a)[2Bh_r(b)-A-Bg]_+$. This bounds the nonintegral part of (6) from below since $h_r$ is nondecreasing.

Take uniform cells $[s_0,s_1]$ and $[l,h]$ in $[0,1]$ for $s$ and $v$ respectively, skipping $s_0>g$. Use $y$ cells $[d,e]$ subdividing the consecutive intervals with endpoints $1,1/g,1/g^2,r,4$ into respectively $32,64,144,32$ equal parts, then $[4,\infty)$. These endpoints are ordered in both runs. Assign $y=1/g$ to the low-price side. Other shared endpoints may use either valid bound. Skip $ld>1$. For low-price cells skip $h<s_0$ and cells whose $e$ is below (5) at $(s_0,h)$; its right side increases in $s$ and decreases in $v$. For high-price cells skip $l>s_1$.

For each remaining cell compute two lower summands $c_1,c_2$ for the integrand in (6) as follows:

* Start $c_2=B M(b,\min(d,r))$. For a low-price cell add $Bg d/[b+(1-b)gd]$ to $c_2$, using monotonicity in price and $gd\le1$. Start $c_1=(A-L)\min(h(e-1),1-l)$ on every bounded cell, since $A<L$ and $vy\le1$.
* On a bounded high-price cell add $Bg d$ times the larger of the following two mass bounds to $c_1$. The first is $l(e-1)/[(ge-1)(1-l)+(e-1)l]$ by (4) at $1,y$: the interpolation fraction $(gy-1)/(y-1)$ increases in $y$. For $e\le1/g^2$ the second is $s_0(1/g-1)/[(1-s_0)(ge-1)+(1/g-1)s_0]$ by (4) at $1,1/g$. For $d\ge1/g^2$ the second is zero if $l=0$, otherwise $[(1-f)/\max(s_0,l)+f/l]^{-1}$ with $f=(ge-1/g)/(e-1/g)$. This uses (4) at $1/g,y$, bounding $s$ below by $\max(s_0,l)$ since $v\le s$, and using the largest possible interpolation fraction. All bins have positive width, so the first two displayed denominators are positive even at zero left quantile.
* On the unbounded cell take $c_1=(A-L+Bg)l d+(L-A)l$. This combines $\pi\ge gyv$ with the signed area term **before** using the cell endpoints. Here $A-L+Bg>0$ in both runs.

Round each summand down by storing $\lfloor 10^8 c_i\rfloor$. For each $v$ cell take the minimum sum of stored integers over its remaining $y$ cells. Let $Z$ be the sum of these minima over $v$ cells for the given $s$ cell. Then $Z/(10^8 n_v)$ lower-bounds the integral, without any assumptions on how $y$ moves between cells. The final rational test is
\[
 C+\frac{2\min(a Z,b Z)}{10^8 n_v}>0. \tag{7}
\]
For every retained $s$ cell start at each specified $q$ domain. Accept the entire interval on passing (7), otherwise bisect and require *both* children to pass recursively; failure to certify by depth 18 raises an error. The checker verifies coverage by terminating successfully. Thus the first row proves the stated unrestricted bound.

**Candidate consequence.** For parameters in the stated box let $t_-,t_+$ denote either multiplier's box endpoints and $w_-,w_+$ the weight endpoints. For $t$ in its interval, monotonicity of $Q$ gives $K_t\ge(t_-/t_+)K_{t_+}$. The second row uses $g,r$ at the upper endpoints, $A\le1-2w_+$ and $B\le w_-t_-/t_+$ for both multipliers. Thus its guarantee holds simultaneously for the whole box on the two indicated $q$ ranges and exceeds the proposed $0.532136\ldots$. In the remaining range the **actual** coefficients and multipliers satisfy the nonnegative-excess condition after (2): even $.33764+.33117(.913548)\ge 2w_+ h_{2.196983}(.26)$, and $h_r(q)$ increases with either parameter. This proves the claimed reduction, including for laws with positive minimum or a top atom. It does not certify the remaining upper-quantile shapes.

### Counterexample search and comparisons

Before the bound calculation I tested polygonal regular curves, not nonregular finite-support approximations. The reproducible search exhausts a binary grid of sums of $d=1,2,3,4$ triangles. For independent bits $b_0,\ldots,b_{2d-2}$ use knots $q_j=(3+b_j)/(32\cdot4^j)$, $0\le j<d$, and weights $\lambda_j=(2+b_{d+j-1})/(2\cdot4^{j+1})$ for $1\le j<d$, $\lambda_0=1-\sum_{j\ge1}\lambda_j$. This includes four distinct knots, beyond the three-knot ansatz. `search_candidates()` checks all 170 curves directly: it constructs their vertices, checks slope monotonicity and bounded nonnegative demand, integrates second price by area and checks the reserve benchmark against positive slopes as in (1). Each has positive mean. For both threshold kernels it evaluates the defining integral, lower-bounding the revenue throughout the candidate box by the endpoint comparison just given. Every lower ratio exceeds $.532137$; none of these finite tests is a universal guarantee.

For clarity, the exact polygon integrator (the review's `Curve`, used by the checker) splits each $V(u)=a+b/u$ piece at the preimages of the vertex prices under $tV$. On each interval the offer is $c+d/u$ and the weak sale mass is either constant or $B'/(c+d/u-A')$ by inverting the receiving piece $A'+B'/u$. Thus the posted-revenue integrand in the latter case is $B'(cu+d)/((c-A')u+d)$; division and integration give rationals and a logarithm (a linear integrand if $c=A'$ and $d\ne0$). A constant offer uses its actual weak sale mass. Logs are bounded by range reduction by powers of 2 to $x\in[1,2]$, then $2\sum_{j=0}^{79} z^{2j+1}/(2j+1)$, $z=(x-1)/(x+1)$, with remainder at most $2z^{161}/(161(1-z^2))$ by geometric summation. All enclosures round outwards. These log calculations are only needed for the tests on individual distributions, not (7).

The paper's Theorem 7.3 lottery has ratio below $.52484$ on $R_{.092065}$: `old_triangle()` upper-bounds the same two baseline series, adding the top-opponent term $2gq/w(q)$ to the discount and bounding the tail of either sum by its geometric remainder (the coefficients $(j+1)/(j+2)$ and $1/(j+2)$ are at most one). The previous `PROOF.md` certified $.52489$ for coefficients $(a,b,c)=(.780,.199,.021)$ of $K_1,K_{2.47},K_{.896}$. Its **actual** ratio on the same triangle is below $.526$ by the polygon integral. Thus the change to $.53045$ is an improvement over both lotteries, not just over a rounded certificate. `compare_curves()` also checks (2) and benchmark preservation on polygons with excess area; `small_cases()` enumerates branch payments, deviations, doubled profiles and iid subset laws on integer bids 0 through 5. These checks supplement, not replace, the arbitrary-law proof. Neither the exact value nor attainment at the conjectured mechanism follows from this result.
