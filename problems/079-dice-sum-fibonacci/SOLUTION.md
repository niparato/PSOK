# First hit of a Fibonacci number

Source: Christoph Koutschan, Tipaluck Krityakierne, Thotsaporn Aek Thanatipanonda, *When Does the Dice Sum Become Prime?*, arXiv:2605.13666v1.

**Question.** In *When Does the Dice Sum Become Prime?*, Section 5 (Conclusion), pp. 13–14, the Fibonacci conjecture is unnumbered. The paper first says, “Consequently, we anticipate that the expected number of rolls to hit a Fibonacci number is infinite.” This refers to the standard six-sided die. For the four-sided die the conjecture reads (spacing and math typesetting restored):

> The situation changes when we use a die with fewer sides, e.g., a four-sided die: then we get the ratio $\frac35\varphi\approx0.9708<1$ and therefore conjecture that the expectation $E[\tau]$ is finite in this case.

Here $\varphi=(1+\sqrt5)/2$. In the source, Section 2 relates truncation to survival, Sections 3–4 give estimates for primes, and the Fibonacci discussion is in the conclusion. The later future-work paragraph concerns more general target sets.

**Result.** For positive Fibonacci targets the mean first-hit time is finite with a fair four-sided die and infinite with a fair six-sided die.

## Proof

Use the cumulative-sum model of Section 1: from $S_0=0$, let $S_t=\sum_{i=1}^t X_i$, with independent rolls uniform on $\{1,\ldots,s\}$, where $s=4$ or $6$. Put $F_1=F_2=1$, $F_{k+2}=F_{k+1}+F_k$, and $A=\{F_k:k\ge1\}$. The repeated 1 is a single target; the starting sum 0 is not a target. Write $\tau=\inf\{t\ge1:S_t\in A\}$, with $\inf\varnothing=\infty$. Imagine rolling forever even after a hit.

**A uniform one-target bound.** Write $h_s(d)$ for the probability that the unrestricted walk from zero ever visits the integer $d$, counting time zero. Thus $h_s(d)=0$ for $d<0$ by positivity and $h_s(0)=1$. For $d>0$, conditioning on the first roll and translating the origin gives
\[
 h_s(d)=\frac1s\sum_{i=1}^s h_s(d-i).
\]
If $s$ consecutive entries satisfy the same lower bound, every later entry satisfies it: the next entry is an average of those entries, and induction slides the window forward. The same argument preserves upper bounds. Here are all the seeds needed, with numerators in order of increasing $d$ (obtained by the displayed recursion):

| $s$ | $d$ | $s^d h_s(d)$ |
|---|---|---|
| 4 | 7 through 10 | 6665, 26925, 102625, 418661 |
| 6 | 1 through 6 | 1, 7, 49, 343, 2401, 16807 |

Dividing each entry by $s^d$ gives at least $25/64$ in the first row and at most $4/11$ in the second. Consequently
\[
 1-h_4(d)\le39/64\quad(d\ge7),\qquad
 1-h_6(d)\ge7/11\quad(d\ge1).
\]

**Conditioning at a crossing.** Let $T_k=\min\{t:S_t\ge F_k\}$ and let $B_k$ be the event of never visiting a target at most $F_k$. Since every step is at least one, $T_k\le F_k$, and $B_k$ is decided by the rolls through $T_k$: all later sums exceed $F_k$. The last step into the crossing gives $0\le S_{T_k}-F_k\le s-1$. For $k\ge8$ the gap $G_k=F_{k+1}-F_k=F_{k-1}$ is at least $F_7=13$. Thus the remaining distance $d=F_{k+1}-S_{T_k}$ is at least $13-5=8$ in both cases. In particular the crossing has not already reached any later target.

Fix any history through $T_k$ in $B_k$, $k\ge8$. Such a history is just a finite prefix satisfying the first-crossing rule, so subsequent rolls are independent of it and have their original distribution. The only new target to avoid for $B_{k+1}$ is $F_{k+1}$, hence the conditional probability of $B_{k+1}$ is $1-h_s(d)$. Outside $B_k$ the event $B_{k+1}$ is impossible. Summing over histories and iterating the bounds just proved yields, for every integer $j\ge0$,
\[
 \Pr(B_{8+j})\le (39/64)^j \quad(s=4),\qquad
 \Pr(B_{8+j})\ge \Pr(B_8)(7/11)^j \quad(s=6).
\]
No independence between misses of successive targets was assumed.

**Four sides.** Count the rolls up to and including the first hit, also allowing an infinite count. The initial segment through $T_8$ costs at most $F_8=21$ rolls. In $(T_k,T_{k+1}]$ there are at most $G_k$ rolls, since $S_{T_k}\ge F_k$ and each new roll adds at least one. None of these rolls count if $B_k$ fails, since a hit then occurred by $T_k$. These intervals exhaust the remaining rolls as $T_k\ge F_k/s\to\infty$ (the positive Fibonacci gaps are at least one). Thus by summing nonnegative counts and taking expectations,
\[
 E[\tau]\le 21+\sum_{j\ge0}G_{8+j}(39/64)^j.
\]
The gaps themselves obey the Fibonacci recursion. For $r=13/8$, $G_8=13$, $G_9=21\le13r$, and $r^2\ge r+1$. Induction gives $G_{8+j}\le13r^j$: adding two successive bounds gives at most $13r^j(1+r)\le13r^{j+2}$. Since $r(39/64)=507/512<1$, the series bound is at most $21+13\cdot512/5$, proving finiteness.

**Six sides.** The four-roll prefix $(4,6,6,6)$ has sums $4,10,16,22$, missing all targets through $F_8=21$ (namely $1,2,3,5,8,13,21$). All later sums are larger, so $\Pr(B_8)\ge6^{-4}$. On $B_k$ for $k\ge8$, no target has been hit by $T_k$: the crossing is below $F_{k+1}$. In particular $\tau\ge F_k/6$ there. For $a=8/5$, $F_8=21$, $F_9=34\ge21a$ and $1+a\ge a^2$. By induction $F_{8+j}\ge21a^j$, since adding two successive lower bounds gives at least $21a^j(1+a)\ge21a^{j+2}$. Therefore for every $j\ge0$,
\[
 E[\tau]\ge \tfrac16 F_{8+j}\Pr(B_{8+j})
 \ge \frac{21}{6^5}\left(\frac{56}{55}\right)^j.
\]
The right side is unbounded, proving divergence.

**Exact checks.** `check.py` recomputes both seed windows by rational recursion and independently by exhaustive roll prefixes up to the target crossing. It checks the window inequalities, Fibonacci base values and gap, the six-sided surviving prefix, and the rational comparisons and products for both geometric bounds. It tests survival on small Fibonacci cutoffs by direct roll enumeration versus backward recursion, and checks the quoted rounding by squaring rational endpoints. The window induction, conditioning, and infinite-time comparisons above do not depend on extrapolating from finite tests.

## Independent verification and scope

The independent checker `indep_check.py` was written from the source definitions and agrees with the stated finite checks; its recorded output is `results/indep_check.txt`. The first checker output is `results/check.txt`. Neither finite computation replaces the general proof above.

The arguments settle the stated four-sided and six-sided Fibonacci questions; they do not classify other numbers of sides or general target sets.
