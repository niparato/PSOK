# Exact randomized competitive ratio of the parking permit problem

**Question.** In Coester and Turoczy, arXiv:2607.08262v1, *Primal-Dual Online Algorithms for the Parking Permit Problem*, §1.1, immediately after Theorem 3, the conjecture reads verbatim:

> We conjecture that this lower bound is exactly tight.

“This lower bound” is the randomized competitive ratio lower bound of Theorem 3, namely \(S_K\), where \(S_1=1\) and \(S_{h+1}=S_h+S_h/(\exp(S_h)-1)\). The conjecture is not part of the theorem statement and is not numbered separately. Contrary to the attribution in `problem.md`, §3 is “Randomized Algorithms”: I checked §3.1 (upper bound and rounding), §3.2 (reduction and recursive lower bound), and Appendix A after the references (asymptotics of the recurrence). None gives the claimed equality for the general PPP. Nor does the identification of ski rental in §1.2.1 identify it with *every* two-duration instance.

**Result.** For every positive integer $K$, the optimal randomized competitive ratio of the unrestricted, arbitrary-start PPP, uniform over $K$-type menus, is exactly $S_K$.

## Model

As in §1.3, the menu is known: positive integer durations \(D_1<\cdots<D_K\) and positive prices \(C_k\). A purchase of type \(k\) on integer day \(t\) costs \(C_k\) and covers days \(t,\ldots,t+D_k-1\). Each day reveals its rain bit before purchases. All rainy days must be covered. For every fixed finite input the expected sum of prices must be at most the claimed ratio times the minimum offline sum, OPT; there is no additive allowance. The ratio is uniform over the menus and inputs in the class. The upper bound needs no price ordering; the lower bound will even have increasing prices and decreasing prices per day.

If necessary, keep only the cheapest permit at each duration and remove any type for which a longer permit is no more expensive. A deleted purchase can be replaced by one of at least its duration at no greater cost; hence OPT does not change. Relabel the remaining types by increasing duration, so also $C_1<\cdots<C_K$ in the argument below (vacuously for one type). Here $K$ temporarily denotes the remaining count. A bound for this count suffices since $S_k$ increases with $k$.

## Fractional buying rates from the expiration profile

Let $S_0=0$, $a_i=S_i-S_{i-1}$; thus $a_1=1$ and $a_i=S_{i-1}/(e^{S_{i-1}}-1)>0$ for $i>1$. A fractional purchase of size $x$ has cost $C_i x$ and contributes $x$ coverage on the usual interval. We will buy only on rainy days and stop at coverage exactly one. The key is to look at how much mass survives **beyond each shorter duration**, not just how much of each type is currently active.

On day $t$, let $H(b)$, for $b\ge t$, be the total mass bought so far (including any purchases so far today) that covers day $b$. It is nonincreasing in $b$ since every start is at most $t$. Put $D_0=0$ and set
\[
 P_i=H(t+D_{i-1})\quad(1\le i\le K+1).
\]
In particular $P_1=H(t)$ and $P_{K+1}=0$. On a rainy day with $H(t)<1$, advance a continuous auxiliary clock $y$ **within the day** until $H(t)=1$. Buy type $i$ starting today at the following rate of *money* per unit clock:
\[
 w_i=S_i(1-P_{i+1})-S_{i-1}(1-P_i),\qquad dx_{i,t}/dy=w_i/C_i. \tag{1}
\]
All the $P_i$ are updated continuously. Write $y_t$ for the elapsed clock on day $t$, zero if no increase is needed or the day is dry. These rules use the known expiration dates of past purchases, not the future weather.

Indeed on $0\le P_{K+1}\le\cdots\le P_1\le1$ the rates are nonnegative: $w_i=a_i(1-P_{i+1})+S_{i-1}(P_i-P_{i+1})$. Their sum telescopes to $S_K$. For well-definedness one may use $\max(0,w_i)/C_i$ until the first hit of one: these are globally Lipschitz functions of today's purchase vector (the profile entries are affine), so the initial-value problem starting with zero new purchases has a unique solution. It has nonnegative increments, hence ordered profile, so the maximum does not change (1) before the hit. Coverage starts at most one by expiry since the preceding day, or at zero initially. Its rate of increase while filling is $\sum_i w_i/C_i\ge S_K/C_K>0$, so the hit takes at most $C_K(1-H_{\rm initial}(t))/S_K$ units. This proves the coverage assertion inductively. The total fractional cost is exactly $S_K\sum_t y_t$.

## The interval budget

We show that on **every** interval $I=[u,e]$ with $e=u+D_k-1$, the total clock is at most $C_k$. Days past the input can be regarded as dry. During this interval keep track of the mass *at the fixed endpoint* $e$, splitting it as
\[
 H(e)=V+U,
\]
where $V$ comes from types at most $k$ and $U$ from types greater than $k$. Unlike coverage at the moving current day, both are nondecreasing throughout $I$: each previously counted purchase still contains the same day $e$. They can change only while the clock runs. In particular this is true even if the interval began with nonzero mass at $e$.

During any update at $t\in I$ let $j$ be the smallest index with $e<t+D_j$. It exists with $j\le k$ because $e<t+D_k$. Then $t+D_{j-1}\le e<t+D_k$ and
\[
 P_j\ge H(e),\qquad P_{k+1}\le U.
\]
For the second inequality every purchase counted at $t+D_k$ also reaches $e$ and must be of type greater than $k$: it started no later than $t$. Precisely types $j,\ldots,k$ among today's types at most $k$ reach $e$. Therefore, using the price order and then (1),
\[
\begin{aligned}
 C_k\,dV/dy &\ge \sum_{i=j}^k w_i
   = S_k(1-P_{k+1})-S_{j-1}(1-P_j)\\
 &\ge S_k(1-U)-S_{k-1}(1-H(e))\\
 &= a_k(1-U)+S_{k-1}V.
\end{aligned}\tag{2}
\]
Here $S_{j-1}\le S_{k-1}$ and $1-H(e)\ge0$. The estimate explains the choice of rates: the cost of just the useful range of types telescopes, even when neither the purchase intervals nor the rains form a hierarchy.

Suppose more than $C_k$ clock elapses in $I$. Choose a point **inside** an update after more than $C_k$ units have elapsed in $I$ in total, but before that day's coverage reaches one. This is possible since there are finitely many days. Write $z$ for the concatenated clock since the start of $I$ and $z_*$ for its chosen value. At that point $V_*+U_*=H(e)\le H(t)<1$. On the whole prefix up to this point, $U\le U_*$. Inequality (2) holds piecewise in $z$, with $V$ continuous at joins because it refers to the fixed endpoint. Since $V(0)\ge0$, for $k=1$ it gives
\[
 V_*\ge(1-U_*)z_*/C_1\ge1-U_*.
\]
For $k>1$, multiply (2) with $U$ replaced on the right by $U_*$ by the integrating factor $e^{-S_{k-1}z/C_k}$ and integrate. This gives
\[
 V_*\ge(1-U_*)\frac{a_k}{S_{k-1}}
              \big(e^{S_{k-1}z_*/C_k}-1\big)\ge 1-U_*,
\]
where the last inequality uses $z_*\ge C_k$ and the definition of $a_k$. In both cases this contradicts $V_*+U_*<1$. This proves the budget, including $k=K$ when $U$ is identically zero.

Take any integral offline cover. Every day of positive clock is rainy and thus belongs to at least one of its intervals. Summing the nonnegative clocks over its intervals counts each such day at least once and by the budget costs at most the sum of its prices. Thus $\sum_t y_t\le {\rm OPT}$, with no alignment, demand restriction, or additive error.

## Online rounding with the same expected cost

Run the full fractional calculation on the revealed weather, independently of integral purchase decisions. At an uncovered rain, buy one permit, choosing $i$ with probability $x_{i,t}/\sum_j x_{j,t}$ using fresh coins. In the zero-denominator case choose the cheapest (a null event at an uncovered rain). Otherwise make no integral purchase if covered or dry. This always covers the rain and keeps all integral purchases disjoint in time, since a purchase is made only without coverage.

For fixed weather, assume inductively that every past purchase has probability equal to its fractional size. The probability a past purchase covers $t$ equals the sum of the relevant probabilities by disjointness; this is exactly today's initial $H(t)$. At rain the uncovered probability is therefore $1-H(t)=\sum_j x_{j,t}$, giving marginal purchase probabilities $x_{i,t}$, also when their sum is zero. At dry days they are zero. The induction starts with no purchases. Hence the expected sum of prices equals the fractional cost, at most $S_K\,{\rm OPT}$. This includes the empty weather input. This rounding is the lossless conversion of §3.1; the new part is (1) and its interval estimate (2).

## Matching lower bound

For completeness we retain the distributional proof, which already works on separated inputs: call the runs between consecutive rainy-day gaps of at least $D_k$ the $k$-groups, and require every such group at levels $k\ge2$ to have span less than $D_k$. No such promise was used above.

Here is an independent distributional lower bound to show that the promise still contains the hard cases. All distributions below are finite, on a fixed known slot of days with rain on its first day. At height \(h\) the slot length is \(D_h\), the supported inputs are separated, and we keep numbers \(a,b>0\): every online strategy with these \(h\) types has mean cost at least \(a\), and the mean offline cost is at most \(b\le C_h\). The mean includes any private coins independent of the weather. Such a certificate forces competitive ratio at least \(a/b\) by averaging the per-input competitive inequality. At height one take a single rainy day, \(D_1=C_1=a=b=1\).

**Extension of a certificate.** Fix an integer \(m>\max\{1,a/b,C_h/b\}\), set
\[
 B=mb,\quad M=m^2,\quad q=1-a/B,\quad C_{h+1}=B,\quad D_{h+1}=2M D_h .
\]
With probability one use the first child slot. After each used child, independently continue with probability \(q\), unless \(M\) children have been used. Thus the number \(N\) has \(\Pr(N\ge j)=q^{j-1}\) for \(1\le j\le M\). Use independent copies of the previous distribution in those slots, independent of \(N\); child \(j\) starts on day \(1+2(j-1)D_h\), with all unused days dry. The gap from the last possible rain in one slot to the first of the next exceeds \(D_h\), so no lower type crosses children on rain, and all lower-level runs still satisfy the promise. At the new level all rain is in one slot of its duration. Prices increase by the choice of \(m\); \(B/D_{h+1}=mb/(2m^2D_h)<C_h/D_h\).

Offline can use the parent or pay for the children. Conditional on \(N\), its expected cost is bounded by each of \(B,Nb\); hence it has mean at most
\[
 b'=b\,\mathbb E\min(N,m)=b\frac{1-q^m}{1-q}\le B.
\]

For the online bound, purchases may be assumed to start at rain: simulate the strategy, and execute each purchase only at the first rain its original interval covers, omitting unused purchases. This is online (keep pending intervals), delays expiration and does not increase cost. Once a parent is bought there is no need for further expense. Consider first rules that can buy the parent only at the start of an existing child, before its random contents are seen. They may know the child exists; its first rain is certain. Conditional on any preceding history independent of the fresh contents and continuations, with \(j\) slots still available including this one, their expected remaining cost is at least
\[
 V_j=a\sum_{i=0}^{j-1}q^i=B(1-q^j),\qquad V_0=0,
\]
provided no parent was bought. Indeed the buy option costs \(B\ge V_j\); the other option incurs at least \(a\) on this independent child, since no past lower purchase covers its rain. If \(j>1\), another independent child follows with probability \(q\) and the induction bound applies conditionally; for \(j=1\) there is none. Thus declining costs at least \(a+q V_{j-1}=V_j\). Randomizing between the options cannot reduce the bound. In this argument all lower purchases can be confined to rainy days as above, so in particular there are no prepayments in the empty gap.

To compare to an unrestricted rule, if it first buys the parent during a child, substitute a type \(h\) permit then and buy the parent at the next existing child start, if any. The substitute covers the suffix of the triggering child, the delayed parent covers all subsequent rain, and before substitution the rule was unchanged. This constructs a boundary rule with cost at most the original cost plus \(C_h\) on each path, including if there is no parent purchase. Hence a lower certificate for unrestricted buying is
\[
 a'=B(1-q^M)-C_h .
\]
Use sufficiently large \(m\) so this is positive.

To see the attainable ratios precisely, hold the previous certificate fixed and write \(x=a/b>0\). Then \(q=1-x/m\), \(q^m\to e^{-x}\) (take logarithms, using \(\lim_{u\to0}\ln(1-u)/u=-1\)), and \(q^{m^2}\le e^{-xm}\to0\) by \(1-u\le e^{-u}\). As \(C_h/B\to0\), positivity follows and
\[
 \frac{a'}{b'}=x\frac{1-q^{m^2}-C_h/B}{1-q^m}\ \longrightarrow\ f(x):=\frac{x}{1-e^{-x}} .
\]
The closure of the attainable certificate ratios at height one contains 1. If the closure at height \(h\) contains \(S_h\), take a sequence of certificates with ratios tending to \(S_h\); by the extension limit each of their images under \(f\) belongs to the closed set of limit or attainable ratios at height \(h+1\). By continuity of \(f\) on the positive reals, this set contains \(f(S_h)=S_{h+1}\). This proves the lower bound for every finite height without requiring an extremal finite instance. Together with the unrestricted upper bound this proves the conjecture.

## Exact checks and counterexample search

`check.py` first solves small finite games without the separated-input restriction. It enumerates continuations after an initial rain and all deterministic lazy online policies on the revealed-bit tree. Lazy means buying exactly one permit on uncovered rain and nothing otherwise. To see sufficiency, simulate any policy and at each actually uncovered rain copy a currently valid simulated permit with its start delayed to today. Such an original cannot be copied twice since its copy lasts at least to its expiration. This never costs more and works online. Fixing random tapes yields deterministic policies, so mixtures suffice. For each weather row the checker computes OPT by trying all types and starts covering the first remaining rain. It maximizes the sum of nonnegative policy weights subject to the weighted cost on each row being at most its OPT. Normalizing weights shows the reciprocal optimum is the finite-game ratio (and conversely scale a distribution by the reciprocal of its ratio). The checker verifies matching feasible packing and dual certificates by rational arithmetic. None of the searched games exceeds its conjectured bound; those finite checks alone would not prove tightness.

The flow checks exhaust short unrestricted weather strings, enclosing the actual purchases from (1), checking unit coverage at rain, each interval's cost cap and the cost against the independently computed OPT. Exponentials in the constants are enclosed by the positive Taylor series with a geometric tail. For the flow, before stopping, today's derivative vector is affine in today's purchases with constant Jacobian $A$: row $i$ is zero before the diagonal, $S_{i-1}/C_i$ on it, and $-a_i/C_i$ after it. This follows by differentiating (1): today's type $l$ reaches offset $D_{i-1}$ exactly when $l\ge i$. The checker takes a step $h$ only when $h\|A\|_\infty\le1$ (maximum absolute row sum) and $hS_K/C_1$ is no more than the remaining deficit. Taylor expansion of the increment to degree $n=16$ then has error per component at most $h(S_K/C_1)/(n+1)!$, since the $(n+1)$st derivative is $A^n x'$ and $\|x'\|_\infty\le S_K/C_1$. For the final unresolved part of the day each component can increase by at most the total residual deficit. All operations round outwards with rational bounds. The earlier checks of the threshold algorithm on separated inputs and of finite lower certificates against optimal online and offline means are retained. The interval proof, not enumeration or a numerical ODE approximation, establishes the guarantee for all menus and horizons.
