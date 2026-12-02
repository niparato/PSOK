# An unconditional strip and convergence criteria for three-pile Nim (partial)

Akiyama, *3 dimensional Wythoff Nim*, arXiv:2412.08399v3, §5 “Linear Structure” (formula typesetting restored):

> **Conjecture 1.** The limit
> \[
> (\alpha,\beta,\gamma):=\lim_{n\to\infty}\left(\frac{v_1(n)}{n},\frac{v_2(n)}{n},\frac{v_3(n)}{n}\right)
> \]
> exists.

**Result (partial).** For both the §2 rows and the actual signed-game P-positions, the normalized adjacent gap has lower limit at least \(3/2\) and upper limit at most \(280/117\) **without assuming convergence**; convergence of the direction alone suffices for Conjecture 1 (for the respective rows), as does convergence of the difference between the unequal-gap frequency and the observed density of third piles.

### Two definitions that must be distinguished

In the game, piles lie in \(\mathbb N_0^3\). One subtracts an **integer** triple \((x,y,z)\) with \(x+y+z>0\) and \(xyz(x-y)(y-z)(z-x)=0\), leaving nonnegative piles. The player unable to move loses; a P-position has no move to a P-position, a well-founded recursion since the total decreases. We list positions up to permutation. The positive Nim variant additionally requires nonnegative subtractions; the analysis below is not for that variant.

In §2 start with row \(v(0)=(0,0,0)\); \(F_j\) collects all coordinate values through row \(j\), and \(D_j\) collects all three nonnegative pairwise differences in each of those rows. Write \(\operatorname{Mex}(S)=\min(\mathbb N_0\setminus S)\). For row \(n\ge1\), put \(F=F_{n-1}, D=D_{n-1}\). Choose \(a_n=\operatorname{Mex}(F)\); choose the least \(b_n>a_n\) outside \(F\) with \(b_n-a_n\notin D\); then choose the least \(c_n>b_n\) outside \(F\) with \(c_n-b_n\notin D\). These are \((v_1(n),v_2(n),v_3(n))\). Put
\[
 h_n=\operatorname{Mex}(D_{n-1}),\quad T_n=a_n+h_n,\quad H_n=\#\{1\le i\le n:T_i\in F_{i-1}\},\quad H_0=0.
\]
The additional assumption (16) in §5 is \(\lim_{N\to\infty}N^{-1}\#\{n\le N:v_1(n+1)+\operatorname{Mex}(D_n)\in F_n\}=1/\gamma\); shifting the count to \(H_N\) changes at most one term. It is **not** part of the quoted conjecture. I checked §5 through the end of the paper: (14) and (15) are necessary relations under convergence, Theorem 4 assumes both convergence and (16), and the remaining discussion is statistical, followed by acknowledgments and references (no appendix). Neither the existence of the limit nor (16) is established there. Contrary to `problem.md`, the first positive row is \((1,2,3)\), not \((1,2,4)\).

### The game discrepancy

Here is an exact small counterexample to the identification, **not** a counterexample to convergence. Through total 151 the complete sorted P-list by the move rule is

```
(0,0,0)   (1,2,3)    (4,7,10)   (5,9,13)   (6,11,16)
(8,15,22) (12,21,30) (14,25,36) (17,29,41) (18,31,44)
(19,34,49) (20,37,53) (23,42,61) (24,45,65) (27,50,73).
```

For reproducibility, the following exhaustive computation proves the list. At the start of total \(s\), `P` consists of sorted P-positions of strictly smaller total. All and only the sorted sources of this total are enumerated by the two inner ranges; testing every permutation of the destination accounts for labeled piles. The recursive definition therefore proves the invariant for the next total, starting with the empty list.

```
P = []
for s = 0,...,151:
    layer = []
    for a = 0,...,floor(s/3):
        for b = a,...,floor((s-a)/2):
            u = (a,b,s-a-b)
            if for every p in P and every permutation t of p,
               (x,y,z) = u-t satisfies x*y*z*(x-y)*(y-z)*(z-x) != 0:
                append u to layer
    extend P by layer
```

Row 14 of §2 is instead \((26,51,74)\), as also listed on p. 2. Subtracting \((-1,1,1)\) moves it to the P-position \((27,50,73)\), reducing the total from 151 to 150. Thus it is an N-position. The minimum-coordinate argument in Theorem 1 overlooks that a *larger* first coordinate can allow **both** other coordinates to be smaller without hitting an old coordinate or difference. Transferring asymptotic conclusions from the mex rows to the game via Theorem 1 would therefore not be justified; we derive a second recurrence instead.

### Searching beyond the discrepant row

For the signed game one can exhaust whole total layers more cheaply: a sorted triple **conflicts** with an earlier triple if they share a coordinate or an absolute pair difference. Indeed, permute the target to align the equal coordinate, or to align both ends of the equal difference in the same order. The subtractions then have a zero entry or two equal entries. Conversely either kind of legal subtraction gives such a match. Thus, for targets of smaller total, conflict is equivalent to existence of a move. This equivalence includes zero differences. The checker extends the layer search through total 900, collecting *all* conflict-free triples before updating the two sets for a layer. The next P-position after the missed row is \((26,51,76)\): the first pile can go backwards. The first two P-positions beyond total 700 are \((124,235,346)\) and \((125,237,349)\). For §2 we exhaust the successive least-eligible choices through row 500,050. Neither a finite reversal nor a finite deviation from a conjectured slope contradicts existence of a limit. The search suggested testing whether the total-minimizing rule can be described exactly, instead of estimating slopes from the prefix.

### One correction gives a recurrence for the game

Hereafter run either of two constructions, using *only that construction's* sets of used coordinates and differences. Use \(a=a_n,h=h_n\) for their mexes **before** the row, \(T=a+h\), and define
\[
 k=\begin{cases}0&T\notin F,\\1&T\in F,\ h+1\notin D,\\2&T\in F,\ h+1\in D.\end{cases}
\]
For §2 always put \(s=0\). For the signed game put \(s=1\) exactly when \(k=2\) and \(a+1\notin F\); otherwise put \(s=0\). Put \(q=k\) if \(s=0\), and \(q=0\) otherwise. Our row and its long difference are
\[
 (w,b,c)=(a+s,\ w+h+q,\ b+h),\qquad L=c-w=2h+q.                 \tag{1}
\]
On the right use the preceding coordinate in the same row. In particular the actual first pile is \(w\), not necessarily the mex \(a\). Add the coordinates to \(F\) and the differences to \(D\), starting as in §2 with just zero in both sets.

**Validity and separation.** At the start of each step the values in \(F\) at or above \(T\) consist only of third coordinates spaced at least 3 apart, and those in \(D\) at or above \(h\) consist only of long differences spaced at least 2 apart. For the induction both tails are initially empty. The least second coordinate passing the coordinate and adjacent-difference tests for first pile \(a\) is \(T+k\): below \(T\) the positive difference fails, and in the three cases the claimed choice is fresh by the two spacings. For \(k=0\) the probe itself is free; for \(k=1\) the probe is occupied but \(T+1\) and \(h+1\) are free in their respective sets. For \(k=2\), \(T+1\) fails the difference test but \(T+2,h+2\) are both free in their respective sets. In the shifted row the second coordinate is \(T+1\), free because \(T\) is occupied, and its difference from \(a+1\) is the mex.

We detail the growth part of the same induction. On an unshifted update the next \(a\) increases by at least 1 and the next \(h\) by at least \(k+1\): we insert the first mex and fill the entire interval \([h,h+k]\), its middle already occupied if \(k=2\). Thus the next \(T\) is at least \(b+2\). On a shifted update the next \(a\) stays fixed, but \(h\) increases by at least 2 (\(h+1\) was used), so the next \(T\) is at least \(b+1\). Applied from the *preceding* step, these bounds imply that even \(T+h\) now exceeds the preceding third pile by at least 3: the respective minimum gains over old \(b,h\) are \((2,1)\) or \((1,2)\). Thus \(b+h\) is fresh and is the least eligible third pile for this second pile. At the first step it is fresh directly. Similarly \(2h\) at this step is at least the old \(L+2\), since the preceding gain in \(h\) was at least \(q+1\). Hence the new long difference is fresh, including at the first step, and is greater than both new short differences. This verifies compatibility of (1) with *every* previous row. The same third-pile argument also works for the unshifted candidate when a shift is possible. After insertion the growth bounds just described follow; neither the new first and second piles nor the new short differences survive in the corresponding next upper tails. The separations of the third piles and long differences therefore preserve the invariants. This closes the induction, and proves that the unshifted construction with no shifts allowed is precisely §2.

**Total minimality for the signed rule.** Any sorted compatible candidate must have form
\[
 (a+x,\ a+x+h+y,\ a+x+2h+y+z),\qquad x,y,z\in\mathbb N_0,
\]
since the first coordinate and both adjacent gaps must be unused. Its total exceeds \(3a+3h\) by \(3x+2y+z\). When \(x=0\), the least possible \(y\) is \(k\) and \(z=0\) then works; thus the unique minimum at \(x=0\) costs \(2k\). Any \(x>0\) costs at least 3, so cannot compete if \(k\le1\). If \(k=2\) and \(a+1\) is available, \((x,y,z)=(1,0,0)\) is compatible as just proved, uniquely attaining 3. If \(a+1\) is unavailable, \(x>0\) costs at least 6. This proves the signed rule selects the unique compatible triple of least total.

Consequently it generates exactly the P-positions, in strictly increasing total. Indeed, after adjoining a unique minimizer the compatible set shrinks and loses that minimizer, so its next minimum total strictly increases. Starting after the origin, every intervening smaller-total nonselected position and every other position at the chosen total conflicts with a *strictly earlier*, smaller-total chosen position (uniqueness deals with ties). The chosen position has no such conflict. Induction by total using the move characterization proves the claim; the construction runs forever and the increasing integer totals are unbounded. In particular this proof does not use the paper's Theorem 1.

### Counting identities for both recurrences

Write \(J_n=\#\{i\le n:q_i>0,\ i\ge1\}\), with \(J_0=0\). It counts exactly the rows whose two adjacent gaps are unequal. For §2 it equals \(H_n\); for the game a hit with a shift is **not** counted. Write \(N_f(t)=\#\{i\ge1:f_i<t\}\). For both constructions
\[
 h_n=n+J_{n-1}+N_L(h_n),\qquad a_n=n-r_n+N_b(a_n)+N_c(a_n),        \tag{2}
\]
where \(r_1=0\) and \(r_n=s_{n-1}\) thereafter. For the first identity, below the mex there are one distinct positive short difference from each earlier row and one extra per unequal-gap row, the rest being long differences. No short values repeat between rows or conflict with long ones, by compatibility and strict within-row size of the long difference. No later values contribute below this mex. For the second identity count positive coordinates below the first mex. Exactly \(r_n\) earlier first piles are *not* yet below it: a shift at \(a\) uses \(a+1\) and leaves the mex fixed, but the very next step cannot shift since \(a+1\) is then occupied. It consumes \(a\) and advances past both. An ordinary unshifted step leaves no first pile outstanding. Later rows contribute nothing below the current mex. Adding 1 to the positive count in each case gives (2).

We have \(n\le h_n\le3n-2\) and \(n-r_n\le a_n\le3n-2\), by (2) and the cardinality bound \(1+3(n-1)\) for each old set including zero. Since the coordinate mex tends to infinity and no positive coordinates repeat, the three columns together partition the positive integers. Also
\[
 J_n\le N_c(T_n+1),                                                 \tag{3}
\]
since each counted row uses a distinct increasing probe \(T_i\) which, by the upper-tail invariant, hit an old third pile.

### Frequency and vector convergence

For a nondecreasing positive sequence \(f_i\) with lower and upper slopes \(0<l=\liminf f_i/i\le u=\limsup f_i/i<\infty\), the lower and upper limits of \(N_f(t)/t\) are \(1/u,1/l\). Indeed eventual bounds \((l-\epsilon)i\le f_i\le(u+\epsilon)i\) squeeze the count between \(t/(u+\epsilon)-I\) and \(I+t/(l-\epsilon)\) if the bounds begin at \(I\) and \(0<\epsilon<l\). Let \(t\to\infty\), then \(\epsilon\to0\). The extremes are attained as limits by using \(N_f(f_i)\le i-1\) on an upper-slope subsequence and \(N_f(f_i+1)\ge i\) on a lower-slope subsequence (our sequences are integral). For \(w\) the same result holds: \(a_i\le w_i\le a_i+1\), and translating the threshold by 1 leaves the extreme densities unchanged.

Suppose \(J_n/n\to p\); put \(A=1+p\) and let \(l,u\) now be the extreme slopes of \(h\). Those of \(L\) are \(2l,2u\). Divide (2) by \(n\) on the two extremizing subsequences for \(h_n/n\); inversion yields
\[
 l\ge A+l/(2u),\qquad u\le A+u/(2l).
\]
Thus \(2Au+l\le2lu\le2Al+u\); since \(2A>1\), we have \(u=l=d=3/2+p\). For \(x=\liminf a_n/n\), \(y=\limsup a_n/n\), the extremes for \(b,c\) are respectively \((x+d,y+d),(x+2d,y+2d)\) by (1). Divide the second identity (2) by \(a_n\) on the extremizing subsequences, using the boundedness of \(r_n\), to get
\[
 1/x\le1-1/(y+d)-1/(y+2d),\qquad
 1/y\ge1-1/(x+d)-1/(x+2d).
\]
If \(y>x\), subtraction and division by \((y-x)/(xy)\) give
\[
 1\le \frac{xy}{(x+d)(y+d)}+\frac{xy}{(x+2d)(y+2d)}
 \le (3/(3+3/2))^2+(3/(3+3))^2=25/36<1,
\]
since \(x,y\le3,\ d\ge3/2\). Thus the vector limit is \((\alpha,\beta,\gamma)=(x,x+d,x+2d)\). Conversely vector convergence implies \(h_n/n=(c_n-b_n)/n\to d\), hence \(N_L(h_n)/n\to1/2\) by inversion. By (2), \(J_n/n\to d-3/2\). The same argument shows that convergence of the gap slope alone suffices.
### A single column suffices

No frequency is assumed in this step. From the first identity (2), using only \(J\ge0\) and inversion, we still have \(l\ge1+l/(2u)\) for the extreme slopes of \(h\). In particular \(l\ge6/5\) since \(u\le3\). Also \(l\ge u/(u-1/2)\) and \(u\ge l\) imply \(u\ge3/2\), so
\[
 lu\ge u^2/(u-1/2)\ge9/4
\]
by \((u-3/2)(u-3/4)\ge0\).

For any column with extreme slopes \(m,M\), call \(1/m-1/M\) its density oscillation, the difference between the upper and lower limits of its counting density. If one column has a slope limit, its counting density converges. By the partition, the other two counting densities then have a sum tending to a constant (sum all three counts at the *same* threshold and divide by it). Therefore these two have **equal** oscillations: one's limsup is the constant minus the other's liminf, and conversely. Suppose \(u>l\). We obtain a contradiction in each possible case:

* If \(b_n/n\to B\), then \(w_n/n\) has extremes \(B-u,B-l\) and \(c_n/n\) has extremes \(B+l,B+u\). These are positive by the growth bounds. Both widths are \(u-l\), but the product of the two endpoints for \(w\) is strictly smaller. Its density oscillation (width divided by product) is strictly larger.
* If \(c_n/n\to C\), the extremes for \(w,b\) are \((C-2u,C-2l)\) and \((C-u,C-l)\). The first interval has twice the width and a smaller positive endpoint product, again impossible.
* If \(w_n/n\to X\), the extremes for \(b,c\) are \((X+l,X+u)\) and \((X+2l,X+2u)\). Equality of oscillations forces \((X+2l)(X+2u)=2(X+l)(X+u)\), or \(X^2=2lu\ge9/2\). Yet the partition and inversion give
\[
 1\le 1/X+1/(X+l)+1/(X+2l).
\]
At \(X=53/25,\ l=6/5\) the sum is \(494175/497087<1\); the sum decreases as either argument increases. Thus \(X<53/25\), whose square is less than \(9/2\).

This proves \(u=l\) whenever even one column has a slope limit. The preceding gap argument then gives frequency and vector convergence. This criterion does not need independence of the probes and the old third piles.

### An implicit ceiling for the spacing

Under convergence the partition gives \(1/\alpha+1/(\alpha+d)+1/(\alpha+2d)=1\). By (3) and inversion,
\[
 0\le p=d-3/2\le\beta/\gamma=(\alpha+d)/(\alpha+2d)\le3/4.
\]
The last inequality uses \(\alpha\le3,d\ge3/2\); the ratio increases with \(\alpha\) and decreases with \(d\). Thus \(3/2\le d\le9/4\) as before. To sharpen, only \(d>2\) needs consideration. Now \(1/2<p<1\) and rearrangement gives \(\alpha\ge X(d):=d(2p-1)/(1-p)\). Hence
\[
 S(d):=\sum_{j=0}^2\frac1{X(d)+jd}\ \ge 1.
\]
On \((2,9/4]\), \(X(d)\) is positive and strictly increasing (its positive numerator factors increase and its denominator decreases). Thus \(S\) is continuous and strictly decreasing, tending to infinity at the left endpoint. At \(429/200\) one has \(S-1=-11578/1604889<0\). There is a unique \(d_*\) between 2 and \(429/200\) with \(S(d_*)=1\), and necessarily \(d\le d_*\), also if \(d\le2\). We do not claim this ceiling is attained.

**Earlier partial results.** Relative to the paper's conditional \([1,4]\) spacing interval and the previous proof's conditional \([3/2,9/4]\) for §2, the upper bound is smaller, and the one-column criterion is new. For the signed move rule the previous proof gave only the finite refutation of Theorem 1; (1) now identifies *all* its P-positions and gives separate convergence criteria and bounds for them. We still cannot show that any of the required scalar limits exist for either construction. No finite search here claims to refute an asymptotic limit.

### A dyadic count: an unconditional strip (follow-up 2)

Instead of evaluating the difference partition only at successive mexes, cut it at **every** integer \(t\ge0\). Write \(B(t)=\#\{i\ge1:h_i\le t\}\), \(I(t)=J_{B(t)}\), \(K(t)=B(t)-I(t)\), and \(t'=\lfloor t/2\rfloor\). All positive integers occur as differences: the difference mex grows without bound. They partition into the short values and the long values of (1), counting each short value just once. Consequently
\[
 B(t)+B(t')+I(t)=t+e(t),\qquad 0\le e(t)\le2.                    \tag{4}
\]
Indeed \(B(t)+I(t)\) counts the short values exactly except when \(h_i\le t<h_i+q_i\); only the last row with \(h_i\le t\) can do this since \(h_{i+1}>h_i+q_i\). Similarly \(B(t')\) counts the longs except when \(2h_i\le t<2h_i+q_i\); then \(h_i=t'\) since \(q_i\le2\). Each exception overcounts by one. At zero all counts vanish.

Set \(V(t)=B(t)-2t/3\). Equation (4) gives \(V(t)=-V(t')-I(t)+e(t)+(t-2t')/3\). Iterate to zero in \(m(t)\) halvings, where \(m(t)\) is the bit length (\(m(0)=0\)). The terms from \(I\) have nonpositive sum: pair each negative term with its following positive term, which is no larger since \(I\) is nondecreasing. Each residual before alternation is in \([0,7/3]\). Thus \(V(t)\le 7m(t)/3\).

There is a complementary bound from counting *equal*-gap rows. Rewrite (4) as \(2B(t)+B(t')=t+e(t)+K(t)\). For \(W(t)=B(t)-2t/5\) this gives
\[
 W(t)=-W(t')/2+K(t)/2+e(t)/2+(t-2t')/10.
\]
In this iteration, the first two \(K\)-terms sum to at least \(K(t)/4\); every following pair is nonnegative by monotonicity, with zeros appended after reaching zero. The residual before iteration is in \([0,11/10]\), so the negative residual terms sum to at least \(-(11/10)(1/2)/(1-1/4)=-11/15\). Substituting \(t=h_n\), where \(B(t)=n\), gives the two finite bounds
\[
 \tfrac32 n-\tfrac72 m(h_n)\ \le h_n\ \le\tfrac52 n-\tfrac58(n-J_n)+\tfrac{11}6.       \tag{5}
\]
In particular \(\liminf h_n/n\ge3/2\), since \(h_n\le3n\) and the bit length grows sublinearly. Unlike the frequency calculation under convergence, (5) permits arbitrary long-term variation in the frequencies.

To improve the upper bound we need a supply of rows *not* counted by \(J_n\). Uniformly for \(1\le i\le n\),
\[
 c_n-c_i\le 14(n-i)+20.                                            \tag{6}
\]
In fact \(b_j-s_j\) is spaced by at least 2: \(b_{j+1}-s_{j+1}\ge T_{j+1}\ge b_j+2-s_j\) by the growth proof for (1). In an integer interval of length \(z\) (number of integers), there are thus at most \((z+2)/2\) second piles, by enlarging the interval one place on the left before counting the translated values. At most \((z+2)/3\) third piles lie there by their spacing. Subtract (2) at \(i\) from (2) at \(n\); for \(z=a_n-a_i\) this gives \(z\le n-i+1+(z+2)/2+(z+2)/3\), or \(z\le6(n-i)+16\). For \(v=h_n-h_i\), at most \((v+1)/2\) long differences occur in \([h_i,h_n)\), so (2) gives \(v\le 2(n-i)+(v+1)/2\), or \(v\le4(n-i)+1\). Adding the bounds using \(c=a+2h+s+q\), \(0\le s+q\le2\), proves (6).

Let \(i\) be the number of third piles at most \(T_n\); then \(J_n\le i<n\) by (3) and \(c_n>T_n\). If \(i>0\), \(c_n-c_i\ge c_n-T_n\ge h_n\). By (6), \(14(n-J_n)\ge h_n-20\); if \(i=0\) the same follows from \(J_n=0,\ h_n\le3n\). Insert this in (5):
\[
 h_n\le \frac{280}{117}n+\frac{916}{351},\qquad
 \frac32\le\liminf\frac{h_n}{n}\le\limsup\frac{h_n}{n}\le\frac{280}{117}.            \tag{7}
\]
Both normalized adjacent gaps obey the same asymptotic bounds since they differ by at most \(2/n\). The upper bound in (7) is not meant to replace the smaller *conditional* ceiling above.

### Direction determines speed

Suppose just that \(b_n/w_n\) has a limit. Equivalently \(h_n/w_n\to g\), since \(b=w+h+q\), and \(w_n\ge n-1\). This is precisely convergence of the directions of the rows: their first-normalized coordinates then tend to \((1,1+g,1+2g)\), and the first coordinate is bounded away from zero after normalization by total since all columns grow between positive linear bounds. Write \(x,y\) for the lower and upper slopes of \(w\), the same as for \(a\). Here \(g>0\) by (7) and \(w_n\le 3n\). The lower slopes of \(b,c,h\) are \((1+g)x,(1+2g)x,gx\), with the analogous upper slopes using \(y\). The coordinate partition and inversion give \(x\le 1+1/(1+g)+1/(1+2g)\) (sum the three upper densities). Since \(gx\ge3/2\) by (7),
\[
 g+g/(1+g)+g/(1+2g)\ge3/2.
\]
The left side increases strictly and at \(g=5/7\) equals \((5/7)(1+203/204)<3/2\). Therefore \(1/(1+g)+1/(1+2g)<203/204<1\). The density oscillation of the first column is \(D=1/x-1/y\). By the partition, it is at most the sum of the other two oscillations (limsup of a sum is at most the sum of limsups, and conversely for liminf). Thus \(D\le D/(1+g)+D/(1+2g)\), forcing \(D=0\). This proves vector convergence; the converse is immediate. Merely knowing the direction did not initially specify any speed along the ray.

### A strict loss of oscillation, and a test for the quintic prediction

Now assume **no limits**. Retain \(x,y,l,u\) for the extreme slopes of \(w,h\) respectively. Put \(X=y-x,\ U=u-l\), and write \(P_-,P_+\) for the lower and upper limits of \(J_n/n\). By (2) and inversion as before,
\[
 l\ge 1+P_-+l/(2u),\qquad u\le 1+P_++u/(2l).
\]
Subtracting and using \(l,u\ge3/2\) from (7) gives \(U(1-1/(2l)-1/(2u))\le P_+-P_-\), hence \(U\le3(P_+-P_-)\). Let \(D_c\) be the oscillation of \(N_c(t)/t\) as \(t\to\infty\). The extreme slopes for \(b,c\) need not occur at those for \(w,h\), but lie inside \([x+jl,y+ju]\) for \(j=1,2\). Therefore inversion bounds their density oscillations by \((X+jU)/((x+jl)(y+ju))\). By the partition the first density oscillation is at most their sum. Multiplying by \(xy\) gives
\[
 X\le A(X+U)+B(X+2U),\quad A=(3/(3+3/2))^2,\quad B=(3/(3+3))^2,
\]
since \(x,y\le3\) and \(l,u\ge3/2\). Thus \(X\le(34/11)U\). Using \(x,y\ge1\), the denominator for \(j=2\) is at least 16. We obtain the unconditional comparison
\[
 D_c\le (X+2U)/16\le (21/22)(P_+-P_-).                            \tag{8}
\]

For any integer thresholds \(t_n\to\infty\), consider the observable bias \(J_n/n-N_c(t_n)/t_n\). **Its convergence to any constant is equivalent to vector convergence.** Indeed if it converges, the oscillation of \(J_n/n\) equals that of the sampled density, at most \(D_c\). By (8) this is possible only if \(P_+=P_-\); the frequency criterion gives the vector limit. Conversely under vector convergence both terms have limits. In particular one may use the current probe \(t_n=T_n\), with the density taken at the scale actually being probed.

For §2, where hits equal unequal-gap rows, a bias tending to **zero** suffices on its own for *both* conclusions assumed in Theorem 4: the vector limit exists and \(p=1/\gamma\). Even interval inclusion \([P_-,P_+]\subseteq[\liminf N_c(t)/t,\limsup N_c(t)/t]\) suffices by the same width argument; it does not postulate a frequency. To identify the resulting spacing, use \(d=3/2+p\), \(\gamma=2/(2d-3),\ \beta=\gamma-d,\ \alpha=\gamma-2d\) in the reciprocal partition equality. With \(e=2d-3,\ A'=2-2de,\ B'=2-de\) this reads \(2A'B'-e(2A'+2B'+A'B')=0\), or
\[
 8d^5-44d^4+54d^3+39d^2-60d-22=0.
\]
There is at most one admissible root: on \(d>3/2\) with \(\gamma-2d>0\), all three denominators in the reciprocal sum decrease strictly, so the sum increases strictly. This identifies exactly the conditional prediction, not an unconditional proof of it. For the signed game (8) concerns unequal gaps, **not** shifted hits.

### From a frequency error to a distance from a ray

Equation (4) also gives a finite-error version of the frequency criterion. Fix a reference frequency \(0\le p\le1\), **not** necessarily a limit. Put \(d=3/2+p\). Let \(\alpha\) be the unique positive solution of \(\sum_{j=0}^2(\alpha+jd)^{-1}=1\); the sum decreases continuously from infinity to zero. In fact \(1<\alpha<2\) since the sum at 1 exceeds 1 and at 2 is at most \(1/2+2/7+1/5=69/70\). For a prefix of length \(N\ge1\), put \(M=\max_{i\le N}|J_i-pi|\) (including zero). Define
\[
 D=\begin{cases}d(M+2+1/(2d))/p,&p>0,\\ (3M+7m(3N))/2,&p=0.\end{cases}
\]
Then on this whole prefix,
\[
 |h_i-di|\le D,\qquad |a_i-\alpha i|\le \frac{3\alpha+(\alpha-1)(2D+2)}{2-\alpha}.             \tag{9}
\]
Thus, for positive \(p\), bounded count discrepancy gives **bounded coordinate error**, not just sublinear error. The first pile differs from \(a_i\) by at most one, and (1) bounds the other two errors by the right side of (9) plus \(2D+2\).

For \(p>0\) write \(Z(t)=B(t)-t/d\). By (4), \((1+p)Z(t)=-Z(t')+e(t)+(t-2t')/(2d)-(I(t)-pB(t))\). For \(t\le h_N\) the nonrecursive terms have absolute values summing to at most \(2+1/(2d)+M\). Induction from zero gives \(|Z(t)|\le D/d\) since \((D/d+2+1/(2d)+M)/(1+p)=D/d\). Use \(t=h_i\). For \(p=0\) the alternating sum of \(I\)-terms in the proof of (5) is between \(-I(t)\) and zero (pair from the second term for the lower bound); the residual sum has absolute value at most \(7m(t)/3\). Thus \(|V(h_i)|\le M+7m(3N)/3\), as needed.

For the coordinate estimate set \(E=\max_{1\le i\le N}|a_i-\alpha i|\). For \((f,\lambda)=(b,\alpha+d)\) or \((c,\alpha+2d)\), (1) gives \(|f_i-\lambda i|\le E+2D+2\). At threshold \(a_i\) let \(j=N_f(a_i)\); since \(f_i>a_i\) and \(f\) increases, \(j+1\le i\). Using \(a_i\le f_{j+1}\) and, when \(j>0\), \(f_j<a_i\), gives \(|j-a_i/\lambda|\le1+(E+2D+2)/\lambda\) (the upper bound on \(j\) is automatic for \(j=0\)). In (2) subtract \(a_i/(\alpha+d)+a_i/(\alpha+2d)\) from the two sides. The partition equation for \(\alpha\), the two count bounds and \(r_i\le1\) yield \(E\le3\alpha+(\alpha-1)(E+2D+2)\). As \(\alpha<2\), this gives (9).

**Scope and checks (follow-up 2).** Neither the paper nor the preceding partial results gave (5)–(9): they bound the gaps and the relative oscillation even if the slopes do not converge. Neither a limiting direction nor a convergent bias has been established here for the actual trajectories. In particular no finite prefix decides the numbered conjecture.

`check.py` checks the permuted-move certificate, exhausts total layers through 900 and compares their entire P-list with (1). It tests (1)–(3), freshness and growth on 10,000 corrected rows and 500,050 §2 rows, using least-eligible scans for the latter. It checks (4) and both alternating bounds at **every integer threshold** up to the last gap mex, using the short overhang and the actual number of longs; it checks the interval growth bounds against running minima and the finite ceiling at every row. It tests (9) prefix by prefix for \(p=0\) (gap estimate) and \(p=1/3\) (both estimates, with \(d=\alpha=11/6\)). It verifies the constants and cleared quintic with integer and rational arithmetic. The claims about arbitrarily large indices are proved by the arguments above, not by the tests.
