# The expected life of two-point Bearoff Solitaire

**Source.** Shalosh B. Ekhad and Doron Zeilberger, *How to Play Backgammon (if you must) and how to Research it (if you have time)*, *The Personal Journal of Shalosh B. Ekhad and Doron Zeilberger*, 2005, p. 2, https://sites.math.rutgers.edu/~zeilberg/mamarim/mamarimPDF/sheshbesh.pdf.

**Question (unnumbered, no section heading).** Ekhad and Zeilberger, *How to Play Backgammon (if you must) and how to Research it (if you have time)*, p. 2, in the paragraph beginning “It should be possible”:

> Another problem is the expected life in, say, one 2-faced die Bearoﬀ with m and n checkers located at the 1 and 2 points location respectively

This is the wording of `paper.txt` (which has no punctuation after “respectively”). I checked both pages through the end: the earlier discussion points to computations of exceptions to greedy play, and after this question there is only an invitation to experiment and a closing remark, no solution or appendix. The target in `problem.md` is the right one, but the preceding remarks about a recurrence with a max and about an asymptotic concern a *different* problem, with two individual checkers at variable distances.

**Rules and objective.** The points are distances from off. Both points are home, so bearing off is legal from the start. As in the paper's one-fair-die setting, each roll is independent and is 1 or 2 with probability one half each. On a 1, remove a checker from point 1 or move one from 2 to 1, choosing only from occupied points. On a 2, remove a checker from point 2 if occupied, otherwise remove one from 1 (the oversize bearoff from the highest occupied point). One move is made per roll until no checker remains. For nonnegative integers \(m,n\) counting checkers at 1 and 2 respectively, write \(E(m,n)\) for the minimum expected number of rolls until empty, with decisions made on seeing the roll. Put \(C=m+n\) and \(P=m+2n\), the checker count and the sum of distances.

**Result.** Bearing off whenever possible attains the minimum
\[
 E(m,n)= C+\sum_{t=C}^{P-1}\frac{1}{2^t}\sum_{j=0}^{P-t-1}\binom{t}{j},
\]
where an empty sum is zero and \(\binom tj=0\) for \(j>t\).

**Proof.** Fix an ordered list of \(t\ge0\) rolls, of which \(b\) are twos. The key claim is that greedy play (bear off if possible) finishes *by* the end of the list exactly when
\[
 t\ge C\qquad\text{and}\qquad t+b\ge P. \tag{1}
\]
Both are necessary for *any* play: each roll removes at most one checker, and it reduces the sum of distances by at most its face value. Thus completion requires capacity for both all the checkers and all the distance.

For sufficiency use induction on list length, for every starting position. At length zero, (1) forces the board to be empty. An empty board at any length is already finished. For a nonempty board and positive length satisfying (1), the following are all cases. We verify the two capacities for the remaining list and the new board, so the induction hypothesis finishes the proof of the claim.

- First roll 1, \(m>0\): remove from 1. The capacities \(t,t+b\) each decrease by one, and the requirements \(C,P\) each decrease by one.
- First roll 2, \(n>0\): remove from 2. The capacities decrease by one and two respectively, as do the requirements.
- First roll 1, \(m=0\): here \(n>0\), and moving from 2 to 1 leaves \(C=n\) unchanged while reducing \(P=2n\) by one. The remaining face sum is \(t+b-1\ge 2n-1\). Since the list starts with a 1, \(b\le t-1\); thus \(2n\le t+b\le 2t-1\), forcing the integer \(t\) to be at least \(n+1\). The remaining length is indeed at least \(n\).
- First roll 2, \(n=0\): remove from 1. Both remaining requirements equal \(m-1\). The remaining length \(t-1\) is at least \(m-1\) by (1), and the remaining face sum is at least that length since every face is at least one.

Consequently greedy play finishes at the first prefix meeting (1); no other strategy can finish earlier on the same sequence of rolls. This pathwise statement proves optimality without assuming the conventional wisdom cited by the paper.

Let \(T\) be the greedy finishing time. We have \(C\le T\le P\): the lower bound is necessary, and a list of length \(P\) meets (1) since \(P\ge C\). Count the integers \(0\le t<P\) with \(t<T\) to get \(T\), then take expectations to get \(E(m,n)=\sum_{t=0}^{P-1}\Pr(T>t)\). For \(t<C\) the summand is one. For \(C\le t<P\) it is the probability that the number of twos is less than \(P-t\), by (1). Of the \(2^t\) equally probable ordered lists, \(\binom{t}{j}\) have exactly \(j\) twos, by choosing their positions. This gives the stated sum, including \(E(m,0)=m\) and \(E(0,0)=0\).

**Exact checks.** `check.py` enumerates all lists through length \(P\) from each board with \(P\le8\), testing (1) against both the greedy endpoint and reachability of the empty board by any legal moves. It separately compares the displayed expectation with exhaustive first-roll minimization for every board with \(P\le32\), and checks the one-point boundary there and the examples \(E(0,1)=3/2\), \(E(1,1)=9/4\). The general proof does not extrapolate from these checks.
