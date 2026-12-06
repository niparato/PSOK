# Two checkers and one two-faced die

Source: Shalosh B. Ekhad and Doron Zeilberger, *How to Play Backgammon (if you must) and how to Research it (if you have time)*, The Personal Journal of Shalosh B. Ekhad and Doron Zeilberger, November 15, 2005. [Official article page](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimhtml/sheshbesh.html), [paper PDF](https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/sheshbesh.pdf), and accompanying [Sulam source](https://sites.math.rutgers.edu/~zeilberg/tokhniot/Sulam), procedures `Moves`, `EL`, and `BestMove`.

**Question.** Ekhad and Zeilberger, *How to Play Backgammon (if you must) and how to Research it (if you have time)*, p. 2, unnumbered discussion of Bearoff Solitaire (no section or conjecture number). Verbatim from the supplied source text:

> It should be possible to guess a closed form expression (in some sense, using an appropriate ansatz )
> for quantities like f (r;m,n ) := the expected life of a Bearoﬀ Solitaire with one fair r-faced die,
> where one checker is m points and the other is n points away from the end, and then a posteriori
> prove the conjecture by plugging-in into the obvious recurrence. Of course, asymptotically it is easy:
> 2(m +n)/(r +1) (why?), but we want the exact answer. The recurrence, even for f (2;m,n ), is not
> so easy to handle since it involves max in addition to the usual four arithmetical operations. This
> is not a problem for number crunching but is a big pain for symbol crunching .

**Result (partial for general $r$).** With early bearoff, for all nonnegative integers $m,n$ and $s=m+n$, the exact value is
\[
 f(2;m,n)=\underbrace{\frac{2s}{3}+\frac{2}{9}\bigl(1-(-1/2)^s\bigr)}_{G(s)}+
 \begin{cases}2^{-s/2},&m,n\text{ both odd},\\0,&\text{otherwise};\end{cases}
\]
with the all-home restriction the same answer holds except at $\{m,n\}=\{1,b\}$ with $b\ge4$, where the term added to $G(s)$ is $1/6+(1/3)(-1/2)^{b-1}$ instead.

**Scope and rules.** The two integers are distances from off, not multiplicities of checkers. We minimize the expected number of independent fair rolls until both distances are zero. After seeing the roll one moves one live checker toward off; a roll cannot be split. A full move of size $k$ from $d\ge k$ leaves $d-k$. An oversized bearoff takes the checker to zero. Under the usual oversize convention it is allowed from a furthest checker if all live distances are less than $k$. In the all-home game, no removal (exact or oversized) is allowed while a checker is outside home, which for the two-faced die consists of points 1 and 2. There are no opponents, blocks or passes. Every nonterminal roll reduces the total by at least one, so all lifetimes are finite. The formula with early bearoff also holds if *any* oversize is allowed: the lower bound below allows this and the attaining policy does not need it.

The paper introduces `BearoffOneDie` in the bearoff stage on p. 1 and immediately before the question describes `Sulam` as allowing bearoff “without waiting for all the pieces to be at home.” The article does not print the recurrences, but the accompanying source is publicly available and resolves the early-bearoff rules and optimization direction. The rest of p. 2 asks a different question about $m$ and $n$ **checkers** at points 1 and 2, then ends; it contains no solution or appendix.

### Exact correspondence with Sulam

Let $L(m,n)$ be the sorted list of positive entries of $(m,n)$, retaining duplicates. For a nonempty sorted list $L$ and face $k$, `Moves(L,k)` does the following:

* If some distance is at least $k$, it enumerates all choices of such a checker, subtracting $k$ and deleting a zero entry. It does not remove a shorter checker in this case.
* Otherwise it deletes one largest entry, the usual oversized bearoff.

No test requires all checkers to be home before an exact or oversized removal. These are precisely our early-bearoff, usual-oversize successor multisets. Sorting and removing zeros merely forget checker labels; every legal labelled move gives one of these multisets, and every listed multiset is realized by a legal move.

Write $M_k(L)$ for this successor set. `BestMove(L,r,k)` evaluates `EL` on these successors and keeps the smaller value (`if muam<shi then`), retaining ties. `EL([],r)=0`, and its nonterminal branch is `1+add(BestMove(L,r,i)[2],i=1..r)/r`. Thus both the source and our model obey
\[
 V([])=0,\qquad V(L)=1+\frac12\sum_{k=1}^2\min_{Q\in M_k(L)}V(Q).
\]
Every successor has strictly smaller total distance. Induction on that total, starting at the empty list, therefore proves
\[
 f_{\rm early}(2;m,n)=\operatorname{EL}(L(m,n),2)
\]
for **all** nonnegative $m,n$, not merely the finitely checked positions. This is a correspondence proved from source semantics; it does not require running the original package.

The printed question says `max`, whereas `BestMove` and `EL` implement minimization. These objectives are not interchangeable: at $(1,2)$ with usual oversize and early bearoff their values are respectively $5/2$ and $9/4$. We solve the minimization implemented in the accompanying source; we do not claim that the authors issued a correction to the printed word.

The all-home theorem is a separately defined extension, not an identification with `BearoffOneDie`. That [package](https://sites.math.rutgers.edu/~zeilberg/tokhniot/BearoffOneDie) represents a home position by the numbers of checkers at each point and takes the vector length as the die's number of faces. This is not our arbitrary-distance, two-faced, all-home state space.

## Pooling the distances

Fix a starting position and use the same infinite roll sequence for every comparison. Let $T_s$ be the first time the cumulative sum of rolls reaches or exceeds $s$, with $T_0=0$. This is the life of a single pooled distance $s$. Its mean $G$ has $G(0)=0$, $G(1)=1$, and, by conditioning on the first roll, $G(s)=1+[G(s-1)+G(s-2)]/2$ for $s\ge2$. To verify the displayed closed form, the linear term $2s/3$ is one more than the average of its two predecessors, and the constant and exponential terms equal the averages of theirs (since $2(-1/2)^2=(-1/2)+1$). The values at zero and one agree, so induction proves the formula.

Every two-checker life is at least $T_s$ on every sequence: no move uses more distance than was rolled. If $m,n$ are both odd, let $E$ be the event that the first $s/2$ rolls are all twos. On $E$, $T_s=s/2$, but even to finish a checker of odd distance $d$ requires at least $(d+1)/2$ separate rolls of size at most two. Adding for the two checkers gives at least $s/2+1$ rolls. Thus every policy costs at least $T_s+\mathbf1_E$ in this case. Independence gives $\Pr(E)=2^{-s/2}$. For the other parity cases take $E$ empty.

## Attaining the bound

Use the following policy until finished:

* On a two, move a furthest checker.
* On a one, if exactly one distance is odd, move that checker; otherwise move a furthest checker.

Ties can be resolved either way. With early bearoff these moves are always legal: the selected distance is positive, and if a two overshoots, no full move exists. A two uses its full distance unless the furthest checker is at one. If there is just one such checker left, that roll finishes the pooled and actual games together. The only possible loss of distance *before* finishing is therefore a two from $(1,1)$.

Once the distances are not both odd, they cannot become both odd under this policy. Indeed, from two evens a one makes just one odd, and from mixed parity it makes the odd even. A full two preserves both parities, and a short two in a state not both odd ends the game. From two odds, a one makes them mixed. It follows that the exceptional roll from $(1,1)$ can occur only when starting at two odds and rolling nothing but twos up to and including that roll. Conversely, starting at two odds, every two preserves two positive odd distances and reduces the total by two as long as the total exceeds two (the larger odd is then at least three). Hence precisely $s/2-1$ such rolls reach $(1,1)$, and one more two is the exceptional roll. This identifies its occurrence exactly with $E$, including when the start is $(1,1)$.

Off $E$ every roll before the final one is used in full, and the final one reaches or exceeds the remaining total, so life equals $T_s$ (also true for $s=0$). On $E$ the exceptional roll leaves one checker at one when the pooled game ends; exactly one further roll suffices. This proves equality path by path in the lower bound, hence the stated mean and optimality. In particular no search over policies is needed in the formula.

## If all checkers must be home before removal

Call the positions with distances $1,b$ in either order, $b\ge4$, the strip. Outside the strip the same policy stays outside and obeys the restriction. Here are the details. With a zero distance it only plays the live checker, which cannot be removed from outside home in one roll, and it never creates a second live checker. With two live checkers and largest distance at most three, neither distance can grow to four. A removal while the largest is three would have to move the *smaller* checker; the policy on two moves the largest, and on one it cannot select a one in preference to a three (they are both odd). With largest distance at least four and both checkers live outside the strip, the smaller is at least two. A two moves the largest and leaves it at least two. A one could produce a one only by moving a two, but against a distance at least four this two is neither the unique odd nor a furthest checker. Thus no removal or entry into the strip occurs in this last case. These facts cover every nonterminal position outside the strip. The policy therefore still attains the same lower bound there.

Write $D_b=f_{\rm home}(2;1,b)-G(b+1)$ for $b\ge1$. From outside the strip we already know $D_1=1/2$, $D_2=0$ and $D_3=1/4$. For $b\ge4$ the checker at one cannot move without being removed, so either die face must move the checker at $b$. Conditioning and subtracting the pooled recurrence gives $D_b=(D_{b-1}+D_{b-2})/2$. The expression $1/6+(1/3)(-1/2)^{b-1}$ gives exactly the three listed initial values, and its constant and exponential parts each obey this averaging recurrence. Induction gives the claimed strip correction and completes the all-home case.

## Related comparisons and scope

The round-2 review compared Zeilberger's 2013 [Experimental Mathematics: Games! course materials](https://sites.math.rutgers.edu/~zeilberg/math640_13.html), especially [February 21 (C9)](https://sites.math.rutgers.edu/~zeilberg/EM13/C9.txt) and [February 25 (C10)](https://sites.math.rutgers.edu/~zeilberg/EM13/C10.txt). In C9, the two variables count checkers at the two home points; they are not the distances of two checkers. C10 gives dynamic programming for optimal expected duration at more general distance configurations, not the two-checker closed form proved here. The review also compared Ross–Benjamin–Munson, *Estimating Winning Probabilities in Backgammon Races*: this concerns ordinary backgammon races, single-checker approximations and winning probabilities, rather than this two-faced-die, two-checker formula. No matching formula was found in those comparisons or in the review's searches of the article, author/program lists and related literature. This is a bounded search report, not a proof of priority or of the absence of any earlier result. We settle the explicitly mentioned $f(2;m,n)$ for all nonnegative distances under the rules implemented by Sulam, plus the stated all-home extension; the request for a formula for general $r$ is not settled here.

**Exact checks.** `check.py` computes optimal means independently by enumerating legal successors for both rolls and averaging their minima for every pair of distances from 0 through 40. It checks the formula with and without the home restriction, under both oversize conventions, and checks the proposed policy's continuation cost (forced moves on the restricted strip). It also tests the pooled recurrence, the strip recurrence and initial values, and exhausts roll strings for totals through 8 to compare the actual stopping times with the pathwise bounds in the cases where equality is claimed. These are checks of the proof, not extrapolations used in it.