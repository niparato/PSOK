# A sub-$3^n$ worst-case bound (partial)

Source: arXiv:2411.09026v3.

Section 7, “Open problems”, of the supplied paper asks (restoring the typesetting of the math):

> Question 7.1. Is it true that for every Boolean function $f : \{0,1\}^n \to \{0,1\}$, $\mathrm{size}^{\mathfrak u}_F(f) \le 2^{(1+o(1))n}$?

**Result (partial).** For every $n\ge1$ and every such $f$, writing $m=\lfloor n/3\rfloor$ and $h=\min\{j\ge0:9^j\ge m+1\}$ (integer $j$), we have
\[
 \mathrm{size}^{\mathfrak u}_F(f)\ \le\ (h+2)\,\frac{3^n}{\sqrt{m+1}}=o(3^n).
\]

This improves the universal $2\cdot 3^n-1$ bound in §1.3 by a factor tending to infinity, not by a change of exponential base. the supplied problem summary identifies the question correctly; its quoted “Question 50” is not the label in this file, and the size unit here is leaves, not gates. To check the status in the paper: §1.3 hardwires a truth table into a multiplexer; Theorem 1.34 and its proofs in §5 concern random functions. The deterministic Theorem 1.36 instead depends on a cover and the sizes of hazard-derivatives. Section 6 studies composition. After Question 7.1 the text discusses circuits, KRW and parity composition, then ends with acknowledgments and references; there is no subsequent solution or appendix.

## Model and the prime terms

In Definitions 1.1, 1.3 and 1.8 the inputs are patterns in $\{0,\mathfrak u,1\}^n$. Write $R(p)$ for the nonempty set of Boolean resolutions obtained by independently filling the unstable ($\mathfrak u$) entries of $p$. The extension $\tilde f(p)$ is $b$ if every resolution has value $b\in\{0,1\}$, and $\mathfrak u$ otherwise. A hazard-free formula for $f$ computes this extension (Definitions 1.5, 1.8). Its binary AND and OR are min and max in the order $0<\mathfrak u<1$; unary NOT interchanges the endpoints and fixes the middle. It is a tree with no sharing, and $\mathrm{size}^{\mathfrak u}_F$ is the least leaf count of such a formula (§2). We count a hardwired constant output as one leaf, consistent with the hardwiring in §1.3; internal constants in the construction can all be simplified away by the min/max identities.

Say that $p$ covers $x$ if $x$ agrees with every fixed (stable) entry of $p$, i.e. $R(x)\subseteq R(p)$. An implicant is a pattern $p$ with $f=1$ throughout $R(p)$; it is prime if erasing any single fixed entry destroys this property (Definition 1.20: the enlarged set still contains a 1, so its extension value then becomes $\mathfrak u$). Every implicant is covered by a prime: erase fixed entries as long as the resulting pattern is an implicant, which terminates since each erasure decreases the number of fixed entries. Distinct primes are incomparable by covering: if one strictly covered the other, erasing a differing fixed entry of the latter would still leave it covered by the former and hence an implicant.

For each prime $p$ take the conjunction $T_p$ of the literals specified by its fixed entries (positive for 1, negative for 0); the empty conjunction is 1. Take the disjunction over all primes, with empty disjunction 0. To see that this is hazard-free on any $x$, note that $T_p(x)=1$ precisely when $p$ covers $x$, and $T_p(x)=0$ precisely when some coordinate is fixed oppositely, equivalently $R(p)\cap R(x)=\varnothing$. These follow by the literal truth tables and by filling all coordinates without conflict in the non-disjoint case. If $\tilde f(x)=1$, $x$ is an implicant and has a covering prime. If $\tilde f(x)=0$, all prime resolution sets are disjoint from $R(x)$. If $\tilde f(x)=\mathfrak u$, no prime covers $x$ (it has a 0-resolution), but a 1-resolution, itself an implicant, is covered by a prime. Its term is neither 0 nor 1 on $x$, and every other term is at most $\mathfrak u$. Thus the three disjunction values are respectively $1,0,\mathfrak u$.

## How many prime terms can there be?

Let $M$ be the number of primes, and $w_{n,k}=\binom nk2^k$ the number of patterns with $k$ fixed entries. Choose a uniformly random permutation of the $n$ positions and an independent uniform Boolean string. Starting from all unstable entries, fix one position at a time in permutation order to its bit in that string. A specified pattern with $k$ fixed positions occurs with probability $1/w_{n,k}$: the set of the first $k$ positions is uniform and each of their bit assignments is equiprobable. At most one prime occurs, by incomparability. Summing occurrence probabilities over the primes shows $M\le\max_k w_{n,k}$ (also true for $M=0$).

We prove the explicit estimate
\[
 \max_k w_{n,k}\ \le\ B:=3^n/\sqrt{m+1}.
\]
Indeed $w_{n,k}/3^n$ is the probability of $k$ fixed entries in a uniformly random ternary pattern. Adding an independent coordinate changes each probability to a weighted average of two previous probabilities (weights $1/3,2/3$, treating out-of-range entries as zero). Thus the maximum cannot increase past its value at $3m$. At $n=3m$ this value is $a_m=\binom{3m}{2m}4^m/27^m$: the ratio $w_{3m,k+1}/w_{3m,k}=2(3m-k)/(k+1)$ is greater than 1 for $0\le k<2m$ and less than 1 for $2m\le k<3m$. For $m=0$ there is just one entry, $a_0=1$. By factorial cancellation,
\[
 \frac{a_{m+1}}{a_m}=\frac{2(3m+1)(3m+2)}{9(m+1)(2m+1)}\le\frac{2m+1}{2m+2}\le\sqrt{\frac{m+1}{m+2}}.
\]
For the first inequality the cross-multiplied difference is $9(2m+1)^2-4(3m+1)(3m+2)=1$ after cancelling common factors. For the second, square both nonnegative sides and use $4(m+1)^3-(2m+1)^2(m+2)=3m+2\ge0$. Induction from $a_0=1$ gives $a_m\le1/\sqrt{m+1}$, proving the estimate.

## Factoring the disjunction

Suppose $M>0$. Form the tree of occupied prefixes of prime patterns, in the same coordinate order for all patterns. Put a 1 at each terminal (length $n$). At a prefix, take the OR of the formulas for its occupied children, conjoining each fixed child's formula with the corresponding literal of the next variable; for an unstable child use its formula unaltered. Use binary ORs, omitting the OR if there is only one child. By induction upwards the formula at each node is the OR of its descendant terms with their prefix literals removed: factoring a common literal uses distributivity of min over max on the three-element chain. Thus its root equals the hazard-free disjunction already proved correct. Every child formula is used only once. It costs one leaf per terminal and one per fixed edge, with NOT on a negative literal costing no extra leaf.

At depth $i$ ($1\le i\le n$) there are at most $2\cdot3^{i-1}$ fixed edges since there are at most $3^{i-1}$ possible parents. There are also at most $M$, since each child at that depth has a different, disjoint nonempty set of terminals below it. Split the count at depth $n-h$; this is valid since $9^n\ge n+1\ge m+1$ (the first inequality follows by induction from $n=0$). Summing the geometric bound through $n-h$ and the terminal bound thereafter gives at most
\[
 M+3^{n-h}-1+hM\ \le\ (h+2)B
\]
leaves, since $3^h\ge\sqrt{m+1}$ and $M\le B$. If $M=0$, the function is constant 0 (any 1-resolution would have a covering prime); one leaf suffices, and $B\ge1$ by the width estimate at $k=0$. The constant 1 function was included in $M>0$ via the all-unstable prime.

Finally $h\to\infty$ with $n$, and for $h\ge1$ minimality gives $(h+2)/\sqrt{m+1}<(h+2)/3^{h-1}$. The latter tends to zero: successive terms have ratio $(h+3)/(3(h+2))\le1/2$ for $h\ge1$. This proves the claimed little-oh improvement, but not the $2^{n+o(n)}$ bound of Question 7.1.

## Exact checks

`check.py` enumerates every truth table on one through four variables. It derives all extension values by resolutions, finds primes by the single-erasure test, evaluates the factored tree on every ternary input, and checks the chain sum, layer counts and leaf bounds. Separately it checks the rank estimate, recurrence arithmetic and split parameters on a finite range, using integer comparisons or exact fractions (squaring for square roots). The general inequalities and the limit are proved above, not extrapolated from these checks.
