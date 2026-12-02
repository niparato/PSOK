# Sharp non-adaptive ratio for general truncated partition matroids

**Question.** Tianle Jiang, *On the Cost of Non-Adaptivity in Matroid Prophet Inequalities*, arXiv:2607.02766v1, Section 5, “Conclusion and Open Problems”, item 2 (p. 12):

> 2. We conjecture that for general truncated partition matroids the ratio of ≈ 2.179 is also tight. Proving this would require a non-trivial extension of the Poisson binomial characterization for truncated R1-partition matroids.

This is a list item in the conclusion, not a conjecture stated in Section 3.2 as suggested by `problem.md`. I checked Sections 3.1–3.3, the later graphic-matroid section, the conclusion and the deferred proofs: Theorems 3.1 and 3.3 match for local ranks one, Theorem 3.8 gives 3 in general, and Appendix B.3 explicitly leaves the extension open. Appendices A and C concern static thresholds and graphic matroids, respectively.

**Result.** The conjecture holds: the optimal worst-case non-adaptive ratio is \(R_* = \max_{0<z<1}(2+z)/(2z+(1-z)e^{-z/(1-z)})\); in fact global caps \(k\ge3\) admit ratio \(50/23<R_*\).

## The constant and the model

Put \(\alpha_*=1/R_*\) and \(A=23/50\). Under the change of variable \(t=z/(1-z)\), the reciprocal ratio to be minimized is \((2t+e^{-t})/(2+3t)\). Its derivative has numerator \(4-(5+3t)e^{-t}\) and positive denominator \((2+3t)^2\). The subtracted function decreases strictly from 5 to 0 (derivative \(-(2+3t)e^{-t}\)). Thus the minimum is at the unique positive \(t_*\) with \((5+3t_*)e^{-t_*}=4\). Substitution gives
\[
 2-3\alpha_*=e^{-t_*},\qquad 1-2\alpha_*=1-(1+t_*)e^{-t_*}.
\]
In particular \(0<\alpha_*<A<1/2\): at \(z=1/3\) the reciprocal ratio is \((2+2e^{-1/2})/7\le254/553<A\), using \(e^{1/2}\ge 1+1/2+1/8+1/48=79/48\).

There are finitely many items in known order with independent nonnegative values of known distributions. The blocks partition the items. A set is feasible exactly when its size is at most the global integer cap \(k\) and it has at most \(r_C\) items of each block \(C\). Zero global cap is trivial; delete zero-cap blocks and replace larger local caps by \(k\), so \(1\le r_C\le k\). The prophet takes a feasible set of maximum realized value. A non-adaptive algorithm fixes item-specific thresholds before any values arrive; it takes each feasible item that passes its threshold. Randomized threshold ties are allowed. A ratio \(1/\alpha\) guarantees at least \(\alpha\) times the prophet's expected value.

Fix a deterministic prophet tie rule; let \(x_j\) be the probability the prophet selects item \(j\). Thus \(\sum_j x_j\le k\) and \(\sum_{j\in C}x_j\le r_C\). Take \(\alpha=\alpha_*\) if \(k\le2\), and \(\alpha=A\) otherwise. Recursively compute offline the probability \(F_j\) that item \(j\) will be feasible under the earlier thresholds. We shall prove \(F_j\ge\alpha\). Then set the threshold to pass the upper \(q_j=\alpha x_j/F_j\in[0,1]\) fraction of the value law, splitting an atom with an independent coin if necessary (pass none/all at the endpoints). The indicators of passing, called flags, are independent across items. Acceptance has probability \(p_j=F_j q_j=\alpha x_j\).

For every \(t\ge0\), the probability that \(j\) passes and has value \(X_j>t\) is \(\min(q_j,\Pr(X_j>t))\). Its feasibility is independent of its value and flag. Thus the probability it is accepted with value above \(t\) is at least \(\alpha\min(x_j,\Pr(X_j>t))\), which is at least \(\alpha\Pr(X_j>t,\ j\text{ selected by prophet})\). Integrate in \(t\) and sum to obtain the value guarantee. It remains to prove feasibility in the recursion.

## External shortfalls

Fix an item \(i\), assuming the guarantee for earlier items. Write \(B\) for its block, \(r=r_B\), and \(d=k-r\). Consider any initial segment before \(i\). Write \(L,O\) for numbers accepted in \(B\) and outside \(B\), respectively. If \(Y_C\) counts flags equal to one in \(C\) on the segment, put \(D=\sum_{C\ne B}\min(r_C,Y_C)\). Ignoring global capacity, the greedy rule takes the first \(r_C\) passing items of each block, or all passing items if fewer. With the global constraint, the same acceptance sequence stops upon its \(k\)-th item. Consequently
\[
 \min(D,d)\le O\le D.
\]
Indeed until saturation \(O=D\), and at saturation \(O=k-L\ge d\). In particular, for \(1\le s\le d\), \(\{O<s\}=\{D<s\}\) is decreasing in the flags. The feasibility of the next item \(j\) is also decreasing: it requires both \(\sum_C\min(r_C,Y_C)<k\) and \(Y_{C(j)}<r_{C(j)}\).

**Shortfall lemma.** At the end of any such segment, for \(0\le s\le d\) integer,
\[
 \mathbb E(s-O)_+\le \mathbb E(s-P_m)_+,\qquad m=\mathbb E O,
 \quad P_m\sim\operatorname{Pois}(m),\quad v_+=\max(0,v).
\]
To prove this, follow \(u_s=\mathbb E(s-O)_+\) along the segment. An internal item does not change it. At an external item \(j\), let \(p_j\) be its unconditional acceptance probability. For \(1\le s\le d\), the decrease is the probability that \(j\) is accepted and \(O<s\) just before it. This is at least \(p_j\Pr(O<s)\): the two decreasing events (feasibility and \(D<s\)) on independent earlier flags are positively correlated, and the current firing coin/flag is independent. For this correlation fact, condition on the last binary coordinate and induct on the number of coordinates: the averaged conditional covariance is nonnegative by induction, and the covariance of the conditional means is \(v(1-v)(f_1-f_0)(g_1-g_0)\ge0\) for success probability \(v\), since both differences are nonpositive. Deterministic coordinates can be dropped; the base covariance is zero.

Since \(u_s-u_{s-1}=\Pr(O<s)\), the updated shortfall is at most \((1-p_j)u_s+p_j u_{s-1}\). The independent sum \(S\) of Bernoullis with the external **acceptance marginals** \(p_j\) obeys this update with equality for its shortfalls. Both processes start with shortfalls \(s\), and the zeroth shortfall stays zero. Induction with nonnegative coefficients gives \(u_s\le\mathbb E(s-S)_+\); no independence of actual acceptances was assumed.

For every convex function on the nonnegative integers, replacing one Bernoulli of mean \(p\) by an independent Poisson of mean \(p\) cannot lower its expectation on the sum (when expectations exist). Indeed, conditional on the remaining sum, the affine line through the function at increments 0 and 1 lies below it at every nonnegative integer increment, and the line has unchanged expectation. Use this successively with the convex shortfall function. Independent Poissons add to a Poisson of the summed mean (multiply their generating functions \(e^{p(z-1)}\)). Since \(\sum p_j=m\) over external items, this proves the lemma.

Now use the entire prefix strictly before \(i\). Let \(a=\sum_{j<i,\ j\in B}x_j\), so \(a\le r,\ \mathbb E L=\alpha a,\ m\le\alpha(k-a)\). Write \(b=1-F_i\). Pathwise,
\[
 r\,\mathbf1_{\{L=r\}\cup\{L+O=k\}}\ \le\ L+(O-d)_+ .
\]
For local saturation the first term suffices; for global saturation \(O\ge d\) and the right side equals \(k-d=r\). Else the left side is zero. Since \((O-d)_+=O-d+(d-O)_+\), the lemma bounds the mean excess by \(H_d(m)=\mathbb E(P_m-d)_+\). This function is increasing and 1-Lipschitz: couple a larger-mean Poisson by adding an independent Poisson of the mean difference; the excess increases by at most that increment. Therefore
\[
 rb\le \alpha a+H_d(\alpha(k-a))\le \alpha r+H_d(\alpha d). \tag{1}
\]
For the last inequality the increase of the argument from \(\alpha d\) is \(\alpha(r-a)\). This reduction to the *excess at the spare external capacity* is what avoids a general extremal theorem for sums of locally capped Bernoulli counts.

## Feasibility except for two rank-one tests

If \(d=0\), (1) gives \(b\le\alpha\le1-\alpha\), including \(k=1\). For \(k\ge3\), (1) suffices provided \(H_d(Ad)\le r(1-2A)\). Here are explicit certificates:

* For \(d=1,2\), \(H_d(Ad)<2(1-2A)\); for \(3\le d\le8\), \(H_d(Ad)<1-2A\). For clarity, each finite inequality is obtained by putting \(t=Ad\), \(J(t)=\sum_{j=0}^{16}t^j/j!\) and comparing the rationals
\[
 t-d+\frac{\sum_{j=0}^{d-1}(d-j)t^j/j!}{J(t)} < (1-2A)\begin{cases}2&d=1,2,\\1&d=3,\ldots,8.\end{cases}
\]
The left side bounds \(H_d(t)\) from above by the shortfall identity and \(e^t\ge J(t)\).
* For \(d\ge9\), \((n-d)_+\le 2^{n-d}/2\) at every integer \(n\ge0\) (\(2^h\ge2h\) for positive integers \(h\), by induction). Thus \(H_d(Ad)\le(e^A/2)^d/2\le(4/5)^9/2<1-2A\). To certify \(e^A<8/5\), use \(U(t)=J(t)+[t^{17}/17!]/(1-t/18)\), an upper bound for \(0\le t<18\) by the geometric series, with \(U(A)<8/5\).

These cover \(r\ge2\) or \(d\ge3\) for \(k\ge3\). The only cases still needed are \((k,r)=(2,1),(3,1)\).

## The two small caps

For either case define \(X\) on the prefix by counting **one** for each external rank-one block with a passing item and counting **all** passing external items of higher-rank blocks. This is a sum of independent Bernoullis (use disjoint blocks and independent flags). One has \(X\ge D\) and \(\min(X,k-1)=\min(D,k-1)\), because every local cap dropped in defining \(X\) is at least \(k-1\). Since \(r=1\), \(O\ge\min(D,k-1)\) and \(O\le D\). With \(E=\{O=k\}\) we obtain
\[
 E\subseteq\{X\ge k\},\qquad O=\min(X,k-1)+\mathbf1_E,\qquad b=\alpha a+\Pr(E).
\]
The last identity uses the disjoint failure events \(L=1\) and \(O=k\). If \(b>1-\alpha\), then, using \(a\le1\) and \(\mathbb E O\le\alpha(k-a)\), we must have **both**
\[
 \Pr(X\ge k)>1-2\alpha,\qquad \mathbb E\min(X,k-1)<(k+1)\alpha-1. \tag{2}
\]

For \(k=2\), let \(v=\Pr(X=0)\). By (2), \(v>2-3\alpha_*=e^{-t_*}>0\). Write \(h_j=w_j/(1-w_j)\) for the odds of the Bernoulli probabilities \(w_j\) in \(X\); none equals one. Then \(\Pr(X=1)=v\sum h_j\) and \(\sum h_j\ge\sum\log(1+h_j)=-\log v\). Hence \(\Pr(X\ge2)\le1-v(1-\log v)\le1-e^{-t_*}(1+t_*)=1-2\alpha_*\), by monotonicity of \(v(1-\log v)\) on \((0,1]\). This contradicts (2).

For \(k=3\), let \(m_X=\mathbb E X\). By the Bernoulli-to-Poisson convex comparison above, applied with sign reversed to the concave function \(\min(n,2)\),
\[
 \mathbb E\min(X,2)\ge 2-(2+m_X)e^{-m_X}.
\]
The right side increases strictly with \(m_X\). At \(t=19/20\), \(2-(2+t)/J(t)>4A-1\), so (2) would give \(m_X<19/20\).

For any independent Bernoulli sum of mean \(m_X<1\), its probability of reaching three is at most \(\Pr(P_{m_X}\ge3)\). To see this, split a Bernoulli of probability \(p\) into two independent ones of probability \(p/2\). If \(s_i\) are the probabilities of the remaining sum at \(i\), the tail change is \((p/2)^2(s_1-s_2)\) by conditioning on that sum. For the remaining parameters \(w_i\) with odds \(h_i\), \(s_1/s_0=\sum h_i\) and \(s_2/s_0=\sum_{i<j}h_i h_j\), with \(s_0>0\). Because \(w_i+w_j\le1\), \(h_i h_j\le w_i h_j+w_j h_i\) (multiply out the denominators). Thus \(\sum_{i<j}h_i h_j\le(\sum w_i)(\sum h_i)\le\sum h_i\). Splitting never lowers the tail. Split all trials repeatedly in rounds; after \(l\) rounds each original probability \(p\) gives a binomial count with \(2^l\) trials and probability \(p/2^l\). Its probabilities at 0, 1, 2 tend to the Poisson probabilities of mean \(p\) there, by the binomial formula and \((1-p/n)^n\to e^{-p}\). Only those three probabilities from finitely many original trials enter the probability of a total below three. Independence and Poisson addition prove the comparison. Now at \(t=19/20\),
\[
 \Pr(X\ge3)\le \Pr(P_t\ge3)=1-(1+t+t^2/2)e^{-t}\le1-(1+t+t^2/2)/U(t)<1-2A,
\]
again contradicting (2). This completes the feasibility induction, starting with the empty prefix. In particular no intermediate local rank at any global cap is omitted.

## Matching lower bound

For completeness, take the paper's Section 3.1 rank-two construction. Fix \(0<z<1\). For integers \(l\ge2\) take \(N=l^2\) singleton blocks followed by a rank-one block of two items, with global cap 2. Each singleton independently has value \(z\) with probability \(b_0=1/l\), else zero. The last two values are 1 and an independent \(1/\epsilon\) with probability \(\epsilon=1/l\) (zero otherwise for the latter). The prophet takes the better last-block value and one best singleton, for expected value \(2-\epsilon+z(1-(1-b_0)^N)\to2+z\).

Against fixed thresholds and fixed tie coins, let \(M\) be the number of singleton positions enabled to pass at value \(z\). The number \(Z\) of such positive flags is binomial with parameters \(M,b_0\). Singleton reward is at most \(z\min(Z,2)\); the last block is available only if \(Z\le1\), even if some zeros pass. Conditional on availability and earlier values its expected online reward is at most 1, whether the algorithm takes the deterministic 1 or waits for the rare value. Thus the best expected reward is the maximum over \(0\le M\le N\) of
\[
 z\mathbb E\min(Z,2)+\Pr(Z\le1)=2z+(1-2z)(1-b_0)^M+(1-z)M b_0(1-b_0)^{M-1}.
\]
This is attained for each chosen \(M\) by rejecting zeros, enabling just those positions, and taking the deterministic last-block item if feasible. Averaging over any advance randomization cannot beat the maximum.

For a sequence of maximizing \(M\)'s take a subsequence attaining the limsup of best rewards, then one with \(M b_0\to t\in[0,\infty]\). If finite, the expression tends to \(V_z(t)=2z+e^{-t}[(1-2z)+(1-z)t]\), by \(\log(1-b_0)/b_0\to-1\). If infinite, it tends to \(2z\) since \((1-b_0)^M\le e^{-M b_0}\). The derivative \(V'_z(t)=e^{-t}[z-(1-z)t]\) gives the maximum at \(t=z/(1-z)\), of value \(2z+(1-z)e^{-z/(1-z)}\), also exceeding the infinite limit. The ratio that works on all finite instances must therefore be at least \((2+z)/(2z+(1-z)e^{-z/(1-z)})\). Maximizing over \(z\) proves the claimed sharpness for the whole class, not for each cap separately.

## Exact checks and scope of the improvement

`tools/check.py` first searches a finite distribution grid at global caps 2 and 3 (details in `NOTES.md`), evaluating each candidate by feasible-subset prophet optimization and greedy threshold decisions. It verifies the rational comparisons involving \(J,U\), the optimizer identities after clearing denominators, and the comparison \(\alpha_*<A\). It brute-forces prefix laws to check the pathwise charge, the shortfall comparison with independent acceptance marginals, and the small-cap count identities. It also checks finite threshold rewards, the tail-splitting calculation and small lower-bound instances. These checks are exact; the universal inequalities and limit statements follow from the proofs, not numerical fits.

The previous bound was \(7/3\) in general and \(50/23\) for \(k\ge10\), versus 3 in general in Theorem 3.8. The new step is controlling all shortfalls up to \(k-r\) without assuming that external acceptances are independent or that their count is monotone. Together with the small-cap reduction this gives \(50/23\) already for \(k\ge3\) and closes the gap to the paper's rank-one lower bound in the general class.


Source: On the Cost of Non-Adaptivity in Matroid Prophet Inequalities, arXiv:2607.02766v1, Section 5.
