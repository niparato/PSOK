# Five is the minimum for arbitrarily late first inversions

**Source.** Summer Eldridge, Ivo David de Oliveira and Yogev Shpilman, *The Paradox of Anti-Inductive Dice*, arXiv:2503.16306v1, §5, https://arxiv.org/abs/2503.16306.

**Question.** The unnumbered conjecture at the end of §5, “Late Inversions”, of Eldridge, de Oliveira and Shpilman is:

> We conjecture that 5-sided dice are the smallest dice to exhibit arbitrarily late inversions in the sense above.

A die is a list of equally likely labeled faces (values may repeat); \(D[k]\) is the sum of \(k\) independent rolls. In §2, \(A[k]\succ B[k]\) means that a strict win is more likely than a strict loss; equal probabilities give a tie. The setting retained in §§4–5 is a **balanced** (mean zero) die against the constant zero die. Normalization by positive rescaling has no effect. Write the *margin* for the number of positive-sum words minus the number of negative-sum words; its sign gives the dominance relation. In §5 the inversion time is **the first loss**, after initial wins, not the last change of sign. Section 2 asks for strict wins before the reversal and a non-periodic sequence for anti-inductive dice. Figure 4 additionally discusses the possibility of losing forever from the very first loss.

Unlike `problem.md`, the paper does **not** claim to have proved unbounded delay with five faces. I checked eq. (5), its discussion through the end of §5, the recap in §6, and the appendix through eq. (18): the appendix certifies the David–Goliath comparison of Theorem 2, not §5's conjecture.

**Result.** The conjecture is true: five faces suffice for unbounded first-loss time, with strict wins up to the first loss and losses at all sufficiently late times, whereas for at most four faces an initially winning die that ever loses has its first loss before \(10^{64}\).

The two directions use different walks. For five faces we separate the score into comparisons at four successively smaller scales. This makes the initial margin exactly countable for any prescribed horizon, without changing the sign imposed by the third moment in the eventual regime. For the lower bound, the difficult four-face dice have a face at zero. They are all projections of the *same* planar walk, so we estimate that walk once, rather than taking a separate large-roll limit for each die.

## The five-face construction

Use parameters \((X,Y,D,H)\) and the five values
\[
 X,\quad H-X,\quad Y+D,\quad Y-D,\quad -2Y-H.
\]
They sum to zero. Denote the respective multiplicities in a word by \(A,B,P,Q,C\). Its score is the dot product of the parameters with
\[
 (u,v,w,z)=(A-B,\ P+Q-2C,\ P-Q,\ B-C).
\]
Our main claim is that for **every** length \(n\ge1\) the margin \(L_n\) obtained by taking the sign of the *first nonzero* coordinate of this tuple is positive (all-zero tuple gives sign zero).

Words with \(u\ne0\) cancel by interchanging the first two labels. Among words with \(u=0\), let \(R_n\) count those with \(v=0\), and let \(T_n\) be the margin using just the sign of \(v\). Inside \(u=v=0\), words with \(w\ne0\) cancel by interchanging labels three and four. Conditional on the positions of the first two labels and the last label in such a word with \(C=c\), the remaining \(2c\) labels are free binary choices. Only the fraction \(\binom{2c}c/4^c\) can have \(w=0\). This isolates the possibly adverse effect of the last comparison \(z\).

### A lower bound on the main margin

For real \(\lambda\), give a one-dimensional walk steps \(+1,-2,0\) of weights \(2,1,\lambda\), respectively. Let \(g_n(\lambda)\) be its weight at zero, \(t_n(\lambda)\) its positive minus negative weight. Both are linear functionals of the Laurent polynomial \((2s+s^{-2}+\lambda)^n\) (coefficient of degree zero, and sum of coefficients times signs of degrees). Taking \(\lambda=b+b^{-1}\) and extracting degree zero in \(b\) enforces \(A=B\); thus \(R_n,T_n\) are the respective averages of \(g_n,t_n\) at \(\lambda=2\cos\theta\) with uniform \(\theta\in[-\pi,\pi]\). This averaging identity is just integration of each integer power of \(b=e^{i\theta}\).

We need the inequality \(t_n(\lambda)\ge g_{n-1}(\lambda)\) for \(n\ge1,\ \lambda\ge1\). Here are the formal series details. Write \(U=t(2+\lambda U+U^3)\), with zero constant coefficient (successive coefficients are uniquely determined). The generating function of the entire walk factors as the reciprocal of
\[
 1-t(2s+s^{-2}+\lambda)=(1-Us)(2t/U-tU/s-t/s^2).
\]
Inverting, the second factor's inverse has only nonpositive degrees in \(s\); multiplying by \(\sum_{j\ge0}(Us)^j\) shows that the coefficient of \(s^i\) for \(i\ge0\) is \(U^i G\), where
\[
 G=\sum_{n\ge0}g_n t^n=1/(2t/U-2tU^2).
\]
Indeed the sum for degree zero evaluates the inverse second factor at \(s^{-1}=U\); all operations are coefficientwise finite in \(t\). Twice the positive weight plus the zero weight minus the total weight now gives
\[
 \sum_{n\ge0} t_n t^n= G\frac{1+U}{1-U}-\frac1{1-(3+\lambda)t}
 =G\frac{U}{2+U}=G\frac{t}{1-(\lambda-1)t-tU^2}.
\]
The middle equality uses \(1-(3+\lambda)t=(1-U)^2(U+2)/(2+\lambda U+U^3)\). For \(\lambda\ge1\), \(G,U\) have nonnegative coefficients, proving the inequality.

For \(1\le\lambda\le2\), designate one hold in a return word. If \(h\) is its number of holds, summing weights times \(h\) gives \(n\lambda g_{n-1}\) by inserting a hold in a word returning at time \(n-1\). The total weight with \(h<n/4\) is at most \(2^{n/4}(3+\lambda/2)^n\), by weighting each hold by an additional factor \(1/2\) and dropping the return constraint. Since \(2^{1/4}<6/5\), this is at most \(5^n(24/25)^n\). Hence on this part of the averaging interval,
\[
 t_n\ge [g_n-5^n(24/25)^n]/8.
\]
(If the bracket is negative, use nonnegativity.)

For \(-2\le\lambda\le1\), the modulus of \(2s+s^{-2}+\lambda\) on the unit circle is at most \(9/2\): by convexity check only the endpoints. At 1 use the bound 4; at \(-2\) the squared modulus is \(13-20l-8l^2+16l^3\), \(l=\Re s\). Checking \(l=\pm1,-1/2,5/6\) (endpoints and derivative zeros) gives maximum 19. Fourier coefficient extraction therefore bounds \(|g_n|\le(9/2)^n\) and \(|t_n|\le(3n+1)(9/2)^n\), since degrees range from \(-2n\) to \(n\). Combining the two regions gives
\[
 T_n\ge R_n/8-5^n\big[(24/25)^n/8+(3n+1+1/8)(9/10)^n\big].
\]

### Positivity, including the last comparison

For \(n\ge2000\), the fraction \(\binom{2c}c/4^c\) above is at most \(1/16\) when \(c\ge n/10\). Indeed it is at most \(1/\sqrt{3c+1}\) by induction starting at zero, since \((2c+1)^2(3c+4)\le(2c+2)^2(3c+1)\) (difference of right and left sides is \(c\)). All words with \(C<n/10\) number at most \(2^{n/10}(4+1/2)^n\le5^n(97/100)^n\), by the same half-weight argument. Subtracting both errors yields
\[
 L_n\ge R_n/16-5^n(3n+4)(97/100)^n.
\]
To bound \(R_n\), the maximum multinomial coefficient for five counts totaling \(n\) is at least \(5^n/(n+1)^4\) (the first four counts determine the fifth). It is attained by counts as equal as possible: transferring one from a larger to a smaller count increases the coefficient if they differ by at least two. For \(n=5q+r,\ 0\le r<5\), take counts \((a,a,c,c,c)\) with \((a-q,c-q)\) respectively \((0,0),(-1,1),(1,0),(0,1),(2,0)\). These all contribute to \(R_n\). For \(r=0,2,3\) the coefficient is maximal; for \(r=1,4\) its ratio to the maximum is respectively \((q/(q+1))^2, ((q+1)/(q+2))^2\), each at least \(1/4\) since \(q\ge1\). Consequently it suffices that \(64(n+1)^4(3n+4)(97/100)^n<1\). This holds at 2000 by exact integer comparison, and the ratio of successive left sides is at most \((2002/2001)^4(6007/6004)(97/100)<1\) thereafter.

For completeness the remaining finite test is the following exact sum, positive at every \(1\le n<2000\) (`check.py`). Set \(r=n-2a\), and define \(t^*_r=\sum_{c=0}^r\operatorname{sgn}(r-3c)\binom rc 2^{r-c}\). Then
\[
 L_n=\sum_{a=0}^{\lfloor n/2\rfloor}\binom n{2a}\binom{2a}a
 \left[t^*_r+\mathbf1_{3\mid r}\operatorname{sgn}(a-r/3)\binom r{r/3}\binom{2r/3}{r/3}\right],
\]
where the second term is omitted for nonmultiples of three. Choose the positions for \(A=B=a\), then the \(c\) positions of the last label. The primary vertical score is \(r-3c\); if zero, only the choices with the other two counts equal survive and their final score is \(a-c\). This proves the formula and completes the all-length lexicographic claim.

## Realization by fixed dice that eventually lose

Given any integer horizon \(N\ge1\), take a power of two \(M\ge8(N+1)\), and initially set \((X,Y,D,H)=(M^6,M^2,M,1)\). For \(n\le N\), \(|u|,|w|,|z|\le n, |v|\le2n\). A nonzero \(u\) dominates since \(2nM^2+nM+n<M^6\); a nonzero \(v\) next dominates since \(nM+n<M^2\); then \(M>n\) separates the last two coordinates. Thus all these margins are \(L_n>0\), and the only zero scores have all five counts equal. The gcd of face differences is one since two differences are \(2M\) and \(2M^6-1\). The sum of cubes is positive: the first pair contributes \(3M^{12}-3M^6+1\), and the negative small cube costs at most \(27M^6\) since \(2M^2+1\le3M^2\).

**Eventual-sign lemma.** For a finite uniform integer die of mean zero, gcd of face differences one, and third moment \(m_3>0\), the margin is negative for all sufficiently large lengths. We include a proof to avoid relying on any quantitative Edgeworth error estimate.

Let \(F\) be a roll, \(K=\max|F|\), \(\sigma^2=E F^2>0\), and \(f(t)=E e^{itF}\). The margin divided by the number of words is
\[
 (2\pi)^{-1}\int_{-\pi}^\pi \Im(f(t)^n)\cot(t/2)\,dt.
\]
Indeed the corresponding integral with \(\sin(jt)\) gives \(\operatorname{sgn}(j)\): at \(j=1\) the integrand is \(1+\cos t\), and consecutive positive \(j\)'s give the same integral since the difference is \(\cos(jt)+\cos((j+1)t)\). Use oddness in \(j\) and zero at \(j=0\).

For \(|t|\le\delta=1/(2K)\), using an independent copy \(F'\) in \(1-|f|^2=E[1-\cos(t(F-F'))]\) gives \(|f(t)|\le e^{-\sigma^2t^2/4}\) by \(1-\cos s\ge s^2/4\) for \(|s|\le1\). Also \(|\Im f(t)|\le K^3|t|^3/6\) by centering and the sine remainder. For an explicit bound off that interval in \([-\pi,\pi]\), choose any integer combination of pairwise face differences equal to one (possible by the gcd), and let \(B\) be the sum of absolute values of its coefficients. Telescoping products of unit phases gives \(|1-e^{it}|\le B\max_{i,j}|1-e^{it(F_i-F_j)}|\), where \(F_i\) are the faces. If there are \(m\) faces, the independent-copy formula bounds \(1-|f|^2\) below by the square of this maximum divided by \(m^2\) (include a maximizing ordered pair and its reverse). Since \(|1-e^{it}|\ge2|t|/\pi\), we have \(|f|\le\rho=\exp[-2\delta^2/(\pi^2m^2B^2)]<1\) there. The absolute contribution there before dividing by \(2\pi\) is at most \(4\pi\rho^n/\delta\) by \(|\cot(t/2)|\le2/|t|\).

In the central integral put \(t=s/\sqrt n\) and multiply the integral by \(\sqrt n\). The resulting integrand converges to \(-m_3 s^2 e^{-\sigma^2s^2/2}/3\). In detail the expansion of \(f\) through degree three is \(1-\sigma^2t^2/2-i m_3 t^3/6\) with error at most \(K^4|t|^4/24\) by Taylor's integral remainder. At fixed \(s\), this gives \(|f|^n\to e^{-\sigma^2s^2/2}\) and \(n^{3/2}\arg f\to-m_3 s^3/6\) (take the argument near zero), so use \(\Im(f^n)=|f|^n\sin(n\arg f)\). For domination, \(|\Im f^n|\le n|f|^{n-1}|\Im f|\) by factoring the difference of conjugate powers. Thus for \(n\ge2\) the integrand, extended by zero outside the central range, is bounded in modulus by \(K^3s^2 e^{-\sigma^2s^2/8}/3\). Dominated convergence gives a strictly negative limiting integral, while \(\sqrt n\rho^n\to0\). This proves the lemma.

The lemma already gives an arbitrarily late first loss for the initial die. To guarantee **strict wins even between the prescribed prefix and the first loss**, remove accidental dominance ties as follows. Choose a length \(k>N\) at which the initial die loses. Put \(p=4k+1\), multiply all four parameters by a power of two \(J\), then add either sign of \((p^2,p,0,1)\). For words through length \(k\), this last change has absolute size at most \(kp^2+2kp+k\); take \(J\) larger than this, so that nonzero original scores keep their signs. At a zero score the two perturbations give opposite signs unless \(p^2u+pv+z=0\). Reducing modulo \(p\) twice and using \(|z|,|v|<p\) then gives \(z=v=u=0\), and the original zero score gives \(w=0\). These four equalities force all counts equal. Hence through \(N\) nothing changes in the margins, and at \(k\) the two perturbed margins average to the original negative one. Use a perturbation with negative margin there. Through \(k\) the only zero scores left have all counts equal, an even number of words at each positive length (interchange the first two labels, a fixed-point-free involution on such words). Since \(5^n\) is odd, no margin through \(k\) is zero. This gives a strict winning run all the way to the first loss.

The perturbed die is still balanced, with gcd one: \(2D\) is a power of two and \(2X-H\) is odd. It still has positive cube sum for sufficiently large \(J\): explicitly also take \(J> 15(p^2+p+1)(M^6+2)^2\). After scaling back by \(J\), each face changes by at most \((p^2+p+1)/J<1\); the cube sum changes by less than one by the derivative bound \(3(M^6+2)^2\) on the relevant interval. The original cube sum was a positive integer. The lemma therefore gives eventual strict losses. The sequence is not periodic, since it starts with wins. No assertion that the first loss starts the final losing run is needed or proved.

## Excluding smaller dice

Reflect faces if the strict initial run is one of losses. A balanced nonconstant die must have both signs. One or two faces cannot win strictly on roll one. With three faces an initial win requires two positives and their negative sum. On roll two only the four positive-positive words win and the other five lose, so the first loss is at two.

With four nonzero faces an initial win requires three positives and their negative sum. On roll two the nine positive-positive words win against seven losses. On roll three, besides the 27 all-positive words, a nonnegative word must contain just one negative and two copies of a positive face at least half the sum of the three positives: two distinct labeled positives never suffice. At most one face is that large, so at most three further words are nonnegative. Thus at least 34 of 64 words lose, giving first loss exactly at three. With a zero face, strict initial winning requires precisely the pattern \(0,a,b,-a-b\) with \(a,b>0\); fewer positives cannot outnumber the required negative. If \(a=b\), scaling gives the vertical walk with \(\lambda=1\), whose margin \(t_n(1)\ge g_{n-1}(1)\ge1\) by the generating-function argument and the all-hold word. It never loses. It remains to get a uniform bound when the positives can have arbitrary ratio.

### A fixed planar walk for the remaining four-face dice

Scale the smaller positive face to 1, and call the larger one \(r\ge1\). Use a single planar walk with independent uniform steps \((J,V)\) in
\[
 (1,-1/2),\quad(-1,-1/2),\quad(0,1),\quad(0,0).
\]
The projected score is \((r+1/2)J+V\), giving exactly the required four values. Let \(p_n(j,v)\) be the probability of the endpoint \((j,v)\) after \(n\) steps, on the lattice \(j\in\mathbb Z,\ v+j/2\in\mathbb Z\). Its symmetry in \(j\) gives the normalized margin as a sum over lattice sites with \(v>0\) and unrestricted \(j\): the summand is
\[
 h(j,v)\,[p_n(j,v)-p_n(-j,-v)],\quad
 h(j,v)=\tfrac12[\operatorname{sgn}(v+(r+1/2)j)+\operatorname{sgn}(v-(r+1/2)j)].
\]
Indeed, average the sign with its reflection in \(j\), then pair opposite endpoints; the averaged sign is zero at \(v=0\). For \(v>0\) the weight is in \([0,1]\) and is zero unless \(v\ge(3/2)|j|\). This last cone is crucial: on it the leading odd part of the endpoint probability has **one sign**, uniformly in the projection.

**Local estimate.** For all lattice sites and \(n\ge6\), put
\[
 g=\frac{1}{2\pi n\sqrt{3/16}}\exp[-j^2/n-4v^2/(3n)].
\]
Then
\[
 \left|p_n(j,v)-p_n(-j,-v)-g\frac{32v(v^2-9j^2/4)}{27n^2}\right|\le 10^{13} n^{-5/2}. \tag{*}
\]
Here are explicit Fourier error estimates for this fixed walk. Use dual variables \(\xi=(\alpha,\beta)\), \(R=|\xi|\), and integrate over \(\mathcal D:\ |\beta|\le\pi,\ |t|\le\pi,\ t=\alpha-\beta/2\). These are just the ordinary Fourier coordinates \((t,\beta)\) for the integer pair \((j,v+j/2)\), with Jacobian one. Write \(Z=\alpha J+\beta V\), \(f=E e^{iZ}=a+ib\). Then \(EZ=0\),
\[
 q=EZ^2=\alpha^2/2+3\beta^2/8,\qquad m=EZ^3=-3\alpha^2\beta/4+3\beta^3/16.
\]
Fourier inversion (integrate each character) gives the difference on the left before approximation as the integral of \(2i\Im(f^n)e^{-i(\alpha j+\beta v)}\) divided by \((2\pi)^2\). We replace \(\Im(f^n)\) by \(nd c^n\) on the whole plane, where \(c=e^{-q/2},\ d=-m/6\) (the original integrand is zero off \(\mathcal D\)).

First, for \(R\le1/4\), we have \(|Z|\le2R\). The independent-copy cosine argument from the eventual-sign lemma gives \(|f|\le e^{-q/4}\le e^{-R^2/16}\); the same last bound holds for \(c\). Taylor remainders for sine, cosine and \(e^{-q/2}\) give
\[
 |b|,|d|\le 2R^3,\quad |b-d|\le(2R)^5/120\le R^5,\quad
 |a-c|\le(2R)^4/24+q^2/8\le R^4,\quad |1-c|\le R^2/2.
\]
Expand \((a+ib)^n\) along the segment from \(a\) to \(a+ib\) to second order: the constant and quadratic terms are real, and the cubic remainder has modulus at most \(n^3 |b|^3 |f|^{n-3}/6\). In the linear term \(nb a^{n-1}\), replace \(b\) by \(d\), then \(a^{n-1}\) by \(c^{n-1}\) by factoring the difference of powers, then \(c^{n-1}\) by \(c^n\). Since \(n-3\ge n/2\), the total error in the imaginary part is bounded by
\[
 (2n^3R^9+2n^2R^7+2nR^5)e^{-nR^2/32}.
\]
After the factor \(2/(2\pi)^2\) and polar integration, the error here is at most \(10^{12}n^{-5/2}\): substitute \(s=\sqrt n R\) and bound each of \(s^{10},s^8,s^6\) by \(s+s^{11}\), whose integral against \(e^{-s^2/32}\) is \(16+60\cdot32^6\) by integration by parts.

On \(\mathcal D\) the two pairs of steps between the origin and respectively \((1,-1/2),(0,1)\) give
\[
 1-|f|^2\ge(1-\cos t+1-\cos\beta)/8\ge(t^2+\beta^2)/(4\pi^2)\ge R^2/(8\pi^2).
\]
This uses \(1-\cos t=2\sin^2(t/2)\ge2t^2/\pi^2\) on this interval and \((t+\beta/2)^2+\beta^2\le2(t^2+\beta^2)\). Thus for \(R>1/4\) the original integral costs at most \(2e^{-n/4096}\le12\cdot4096^3 n^{-3}\) using \(\pi<4\). For the Gaussian approximation on \(R>1/4\) use \(|nd|\le2nR^3\) and \(c^n\le e^{-n/256}e^{-nR^2/32}\). Its integrated cost, with the Fourier factor, is at most \(2(16+32^3)e^{-n/256}n^{-3/2}\): after the same substitution use \(s^4\le s+s^5\). Using \(e^{-n/256}\le256/n\), the three integrated costs together are at most \(10^{13}n^{-5/2}\).

Finally the inverse Fourier integral of \(c^n\) is the displayed \(g\), by the elementary Gaussian integral in each coordinate (the transform of \(e^{-A t^2}\) is \(\sqrt{\pi/A}\,e^{-x^2/(4A)}\) for \(A>0\), by differentiating in \(x\) and integrating by parts). Multiplication by \(-i\alpha,-i\beta\) corresponds to differentiation in \(j,v\). The approximating odd term is therefore
\[
 -\frac n3\left(-\tfrac34\partial_j^2\partial_v+\tfrac3{16}\partial_v^3\right)g
 =g\,\frac{32v(v^2-9j^2/4)}{27 n^2}.
\]
The linear terms in \(v\) cancel. This proves (*).

**Uniform conclusion.** Take \(n\ge10^{64}\), and first sum inside the box \(|j|,|v|\le n^{9/16}\). It has at most \(9n^{9/8}\) sites since for fixed \(j\) the vertical spacing is one. The leading summands of (*) times \(h\) are all nonnegative. Just the line \(j=0,\ \sqrt n\le v\le2\sqrt n\) contributes at least \(1/(10000n)\): it is inside the box, has at least \(\sqrt n/2\) integer sites with \(h=1\), and on it \(g\ge 1/(4\cdot3^6 n)\) by \(\pi<4,\ e<3\). This lower bound, coming from a line of the lattice, does not deteriorate as \(r\to\infty\).

Off the box the total adverse contribution is at most the probability of leaving the box at time \(n\), because there we pair disjoint opposite endpoints. For either single-step coordinate \(W\), \(|W|\le1, EW=0\), so \(Ee^{sW}\le\cosh s\le e^{s^2/2}\) (convex chord on \([-1,1]\), then compare the series). Applying the exponential Markov inequality with \(s=n^{9/16}/n\) to each signed coordinate of the sum and adding gives the bound \(4\exp(-n^{1/8}/2)\le 4\cdot16!\,2^{16} n^{-2}<10^{19} n^{-2}\). Including the errors in the box, the normalized margin is at least
\[
 \frac{1}{10000n}-9\cdot10^{13} n^{-11/8}-10^{19}n^{-2}>0
\]
by \(n^{3/8}\ge10^{24}\). Thus the four-face boundary family cannot have a loss at or beyond this absolute cutoff, even with irrational face ratios. Together with the elementary cases and the five-face construction this proves the conjectured minimum.

## Role of the checker

`check.py` performs the finite sum test through 1999 with integer word counts. It obtains \(t^*_r\) by counting positive and zero scores and subtracting the rest; adjacent binomial weights in both sums are updated by their exact integer ratios. It independently enumerates every word through length seven at \(M=64\), and enumerates words through length three for initially winning balanced dice with at most four labels valued in \([-8,8]\). It checks the rational power comparisons, endpoint maximum, central-tuple length offsets and tail base and ratio used above. For the planar estimate it checks the walk moments, the differentiated Gaussian's polynomial coefficients, and the numerical error comparisons. As a small-case test it also convolves the planar walk through length 20 and checks the margin both by projection and by pairing throughout every slope interval and at each breakpoint. The infinite tails, Fourier arguments and parameter choices are proved analytically; no observed late loss or numerical asymptotic fit is used to infer unboundedness.
