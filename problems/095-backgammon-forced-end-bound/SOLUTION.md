# A shorter run of (3,6)

Charmoy, *Backgammon Ends with Probability One*, §8, “Concluding remarks” (unnumbered suggestion, quoted verbatim):

> Most likely, there is room for improvement for the length of the sequence of (3,6) in Proposition 7.1. Maybe a better bound can be found with a combinatorial argument, or, more brutally, by a direct simulation.

The referenced statement in §7, “Bounds for the length of sequences that force the game to end”, is:

> Proposition 7.1. Let p be any position of the checkers on the board. Then, after 6008 rolls equal to (3,6):
> (i) the game is stuck, i.e. in a situation where neither player can play either the 3 or the 6, and the game is not finished; or
> (ii) the game is finished.

**Result.** A run of 2640 rolls equal to (3,6) suffices in Proposition 7.1; from a given game position 2640 rolls suffice to force a win by one side or the other, and a single word of 51697 rolls does so independently of position.

These are upper bounds, not claims of shortest words. I checked the statements and proofs in §§3 and 5 (the earlier (2,4) construction), §7 through its final paragraph (6008 in the proposition, 6000 in its proof, then the 6008 and 54064 forcing bounds), and the rest of the paper: §8 suggests improving the run, then come acknowledgments and references, not a solution or appendix. Unlike the three-part formulation in `problem.md`, there is no numbered three-part open question. The latter two improvements below are consequences rather than separately posed questions.

## Rules and scope

A roll is one player's turn; colors alternate, including after passes. Each color has 15 checkers. In their owner's coordinates, points run from 24 down to 1, the bar is 25, and off is 0. Physical point $y$ is point $25-y$ for the opponent. A positive die moves a checker down by that distance; landing on two or more opposing checkers is forbidden (the opponent has *made* that point), and landing on exactly one sends it to the bar (a hit). One must enter one's barred checkers first, from 25. With all remaining checkers in one's home (1 through 6), a die can bear a checker off exactly, or an oversized die can take the farthest remaining checker off. Use as many dice as legally possible, the higher if only one of two distinct dice can be used and either is possible; doubles give four uses. A turn with no legal step is a pass. All choices allowed by these rules are covered, even with foreknowledge of the rolls. We stop counting at the first win (one color all off); later rolls of a prescribed word are immaterial.

Write $R=(3,6)$. “Stuck” is relative to $R$, exactly as in (i), not necessarily relative to other rolls. A stuck board persists under $R$. The run bound below works even on statically specified boards (no opposing checkers sharing a point). For the two *finishing* words, “game position” means a legal position in a game, as in the paper's use of reachability in Proposition 3.3; we identify precisely the exclusion this needs below.

## A potential for individual die steps

Use one integer weight $f(x)$ per checker, in its owner's coordinates:

| coordinate | weight | indices |
|---|---:|---|
| $0$ | $0$ | off |
| $3k+1$ | $k+1$ | $0\le k\le8$ (including bar) |
| $3k+2$ | $9+k$ | $0\le k\le7$ |
| $3k$ | $9+(k-1)(k+2)/2$ | $1\le k\le8$ |

The choice is driven by hits **onto multiples of three**: at landing point $3j$ the victim has weight $9-j$ and will return to weight 9. We need an extra $j$ units of descent for just that hit, not the maximum reset cost for every hit.

**Step lemma.** Under $R$, each single die played reduces the sum $F$ of all 30 weights by at least 1.

*Proof.* Bearing off loses at least 1, including an oversize bearoff, and hits nobody. Otherwise let $y>0$ be the destination. The mover began at $y+3$ or $y+6$ (possibly the bar). Within each residue class the weights increase by at least 1 for each increment of 3. Hence a non-hit suffices. On a hit, charge the change in the victim's weight separately:

- If $y\equiv1\pmod3$, the victim was on a positive multiple of 3, weight at least 9. Its new weight is 9, no increase.
- If $y\equiv2\pmod3$, the victim was also on residue 2, weight at least 9, again no increase.
- If $y=3j$, the victim was on $25-3j=3(8-j)+1$, so gains $j$. From the table, $f(3(j+1))-f(3j)=j+1$. This increment exists because the source was at least $3(j+1)$; for a 6 the additional increment is positive. The mover therefore pays the whole gain with at least 1 to spare.

This exhausts die steps. ∎

**Run lemma.** If the initial total is at most a positive integer $M$, then $2M$ successive $R$ rolls suffice to finish or get stuck.

*Proof.* If neither event has happened, each disjoint pair of consecutive turns must contain a played die: two passes on an unchanged board certify stuckness. With neither event by the end there would have been at least $M$ units of descent, leaving $F\le0$. Only off checkers have zero weight, so this is incompatible with an unfinished game. ∎

The table has maximum 44 (at 24), hence $M=30\cdot44=1320$ works. This proves the claimed 2640 in Proposition 7.1, without any bar-clearing argument.

## When the run must finish

**Stuck-board lemma.** A board is stuck exactly when both colors have a checker on the bar and each has made its own points 3 and 6. No nonstuck unfinished board can become stuck by playing $R$.

*Proof.* With both colors barred, the stated criterion is exactly blockage of both entries in both directions. With just one barred, either that player can enter, or the other player owns both points 6 and 3 and is free to play from 6 to 3. With neither barred, in an unfinished game consider the mover's farthest checker $a$. If $a\le6$, a 6 can bear it off. If $a>6$, either a step from $a$ is available, or the opponent has made both $a-3$ and $a-6$ in the mover's coordinates. In the latter case the opponent can move between those two own points by 3, from $a-6$ to $a-3$ in these coordinates. Availability of even one first step precludes a pass; the maximum-use rule may dictate another move but not zero moves.

For the last assertion, a pass cannot change the board. If a nonpass turn ended stuck, the mover would still be barred, hence could only have entered checkers. Its last entry point is then open to further entry by the same die, contrary to stuckness. ∎

In particular a sufficiently long run starting nonstuck *finishes*. On a reachable stuck board at least one color has an open entry for some die $i$. Indeed, both colors being barred with *all* entries closed cannot occur initially in backgammon, nor immediately after any nonpass turn: the mover still on the bar just entered on a point the opponent does not hold. Passes change nothing. Thus excluding that impossible board condition is enough; if “any position” were to include arbitrary placements violating this reachability fact, no word of any length could force them to finish. On a stuck board any open entry must use $i\in I=\{1,2,4,5\}$. Each color has at least four home checkers (two each on 3 and 6), hence at most 11 barred.

**Entry trial.** Start stuck and give the target color $(i,i)$. A closed entry gives a pass. At an open entry the player must bring in checkers through it until four have entered or the bar is clear: while still barred there is no alternative and the same entry stays open. If still barred, the board remains stuck, since only entries were played, possibly hitting a blot, and neither side's made points 3 and 6 changed. In this case the same $i$ stays open for the target. If the bar clears, the board is finished or nonstuck by the stuck-board lemma.

In all cases immediately after this double, $F\le1021$. In fact mark the original four home checkers of each color on 3 and 6. Those of the mover can only move downward or off; any of the other color that is hit goes to the bar. All eight thus have weight at most 11 (maximum on $0,\ldots,6$ is 11, and the bar is 9). A separate checker of the other color was barred and remains there. The remaining 21 have weight at most 44, giving $8\cdot11+9+21\cdot44=1021$. Therefore a suffix of 2042 copies of $R$ finishes if the bar cleared, by the two lemmas.

**Given position.** If already finished nothing is needed; if nonstuck use the 2640 run. Otherwise choose a target and open $i$ as above. Align the turn by one $R$ pass if necessary. For $n$ initially barred target checkers, give the target $\lceil n/4\rceil$ successive turns of $(i,i)$ separated by opponent $R$ passes: every double before the last leaves the board stuck with four fewer barred. The last clears the bar. Including alignment this prefix costs at most $2\lceil11/4\rceil=6$ rolls. Follow with the 2042 run, and pad the word after the guaranteed win if needed ($6+2042\le2640$).

**One word for every position.** Start with $R^{2640}$, where an exponent means repetition. If unfinished we are stuck. For the color now to move, test each $i=1,2,4,5$ in that order with **three** copies of the block

$$ (i,i),\ R^{2043}. $$

Its even length returns the turn to the same color. Insert one $R$, then do the same four tests for the other color. This schedule is fixed in advance. When a block starts stuck, the run following the double either passes throughout (if still stuck) or finishes (2043 suffices). A group of three blocks at a closed entry thus has no effect. At an open entry the group must finish: as long as a trial has not cleared the bar the entry stays open, and three trials can admit up to 12, enough for all 11. Consequently all groups before the first initially open color/entry pair leave the board unchanged, including the alignment pass if reached. Such a pair exists, so that group forces a win. The length is $2640+2\cdot4\cdot3\cdot(1+2043)+1=51697<54064$.

## Exact checks

`check.py` enumerates the weight table and every possible local landing by a 3 or 6, including hits and shortened bearoffs. It checks the descent, maxima, bar-entry counts, turn parity and length arithmetic above. It also brute-forces complete games with one live checker per color under $R$ (all initial coordinates, both turn orders by color symmetry, all legal choices), and tests the trial schedule on every nonempty open-entry mask and possible initial target bar count. These are finite checks of the calculations and small cases, not an enumeration assumption about full boards; the lemmas supply the general proof.

