# The Ultimate Backgammon Contest: minimum number of turns

**Source.** Bill Davis, *The Ultimate Backgammon Contest*, *Las Vegas Backgammon Magazine*, September 1981, unnumbered section The Challenge, https://bkgm.com/articles/Davis/UltimateBackgammonContest/.

**Question (Bill Davis, “The Ultimate Backgammon Contest,” p. 1 of `paper.txt`, unnumbered section “The Challenge”):**

> Determine, from the opening set-up, the fewest number of legal moves necessary for Black to backgammon White in the Ultimate fashion (fifteen checkers on the bar). You must count all of your selected throws and moves for both players. The opening throw may not be doubles.

**Result.** The minimum is **22 turns**: Black needs at least 44 individual die plays, and Packard's White-first game attains the bound.

**Source check.** I checked the rest of p. 1 (winning criteria and scoring notation) and all of p. 2, the December follow-up, including the score through its last row and the closing challenge. The follow-up supplies the upper bound, not a minimality proof. It ends with this statement (spelling as printed):

> Ultimate Backgammon puzzle creater Bill Davis is convinced that 22 moves is the ultimate solution. Be the first person to prove him wrong by solving in 21 moves or less and he'll pay you $500.

There are no later sections or appendices in the supplied source. The objective in `problem.md` agrees with the paper; the summary's quotation corrects “creater” to “creator,” and the actual score, not confirmed in the summary, is present. The fewest doubles criterion breaks ties between entries; it does not change the question quoted above.

## Rules and units

Count one **turn** for a player's roll and play, even a forced pass. The players alternate; either may win the opening roll and use its two unequal dice. A **step** uses one die on one checker. A nondouble supplies two steps and a double four steps of the same size, each size from 1 to 6. One must use as many dice as possible and, if only one of two unequal dice can be used and either could be played, use the larger.

In Black's coordinates the board points are 1 through 24. Black goes down, White up; point $p$ for Black is point $25-p$ in White's own numbering. In each player's own numbering the starting stacks are two on 24, five on 13, three on 8, five on 6. A step subtracts the die from the source in one's own numbering. One may land on a vacant point, on one's own men, or on a single enemy (which hits it to the bar), but not on two or more enemies. If one has men on the bar, one must enter them before moving any others, counting from 25. Only with all remaining men in one's home board (1 through 6) may one bear a man off: subtract the exact distance to zero, or use a larger die if no man is farther back. Men off do not return. Black must remove his last man with all fifteen White men on the bar at that instant.

## Lower bound: two disjoint sorts of work

Call a Black step **high** if it lands on a board point from 13 through 24 in **Black's** coordinates. Everything else, including bearing off, is a non-high step.

**1. At least 12 high steps.** In any game reaching the specified finish, every White man must have been hit for a first time: none starts on the bar and a hit is the only way there. Before its first hit, such a man can only stay still or advance toward *larger* Black point numbers (it cannot have borne off). Thus the three White men starting on 17 and the five on 19 all require high first hits.

Consider separately the five White men starting on Black's 12. If one is first hit on 12, it has not moved at all, and it must be alone there at the hit. In particular all the other original men of that stack have already left the point. No second man of that stack can subsequently receive its first hit there: if never hit before, it could not have returned after leaving. Thus at most one of the five can have its first hit on 12, and at least four require high first hits. We impose no restriction on the two men starting on 1. Each hit requires a Black step to the hit point and hits only one man. This accounts for at least $3+5+4=12$ distinct high steps, regardless of later re-entries and repeated hits.

**2. At least 32 non-high steps.** For any Black checker assign its own point number $p$, writing $p=25$ for the bar and $p=0$ for off. Give it weight

$$w(p)=\min\{3,\lceil p/6\rceil\}.$$

Let $S$ be the sum over Black's men. At the opening it is $2\cdot3+5\cdot3+3\cdot2+5\cdot1=32$, and it is zero at the required finish. On a White turn nothing can decrease $S$: the only possible change to a Black man is to send it to the bar, of weight 3, the maximum. A high Black step also cannot decrease $S$, since its destination already has weight 3. On any other Black step, with source $p$ and destination $q$ (possibly zero), $p\le q+6$ since even an entry or bearoff traverses at most six points. Therefore $\lceil p/6\rceil\le\lceil q/6\rceil+1$, and capping both weights at 3 preserves $w(p)\le w(q)+1$. Only the moving Black man's weight changes. Passes do nothing. Summing these bounds, the total drop of 32 requires at least 32 non-high Black steps.

Consequently Black needs at least $12+32=44$ steps. If White starts, at most 21 turns contain at most ten Black turns, supplying at most $10\cdot4=40$ steps. If Black starts, there are at most eleven Black turns, but the first is not doubles, giving at most $2+10\cdot4=42$. Both are strictly below 44. This excludes every shorter game, not just variations on the published score.

## Attainment

Here is Packard's score in **each mover's own** numbering, written as a replay certificate. After the dice are the successive **sources**, one per die in the order shown (four copies of the die for doubles). Use 25 for the bar, and remove a man when subtraction reaches or passes zero. A dash uses no dice. Each row starts with White.

| Round | White: roll; sources | Black: roll; sources |
|---:|:---|:---|
|1|61; 24,6|33; 13,13,13,13|
|2|22; 13,13,6,6|55; 13,8,10,10|
|3|11; 13,11,8,4|33; 24,8,8,8|
|4|44; 25,13,8,6|22; 25,23,21,19|
|5|65; —|22; 24,22,20,18|
|6|65; —|22; 17,15,16,14|
|7|65; —|66; 13,12,10,10|
|8|54; —|66; 7,6,6,6|
|9|54; —|66; 6,6,6,5|
|10|54; —|55; 5,5,5,5|
|11|44; —|44; 4,4,3,1|

For verification, start with the stated stacks; for each source $p$ and die $d$, remove one mover from $p$, and place it at $q=\max(0,p-d)$. For positive $q$ transfer a singleton opponent from its point $25-q$, if occupied, to its bar. For instance Black's fourth turn enters from the bar and hits on 23, 21, 19 and 17 in succession. On every dash White has men on the bar and both indicated entry numbers are blocked (Black points 6 and 5 in rounds 5–7, 5 and 4 in rounds 8–10, and 4 in round 11). All other turns use all the dice. Black's last four sources clear his remaining men, White having no man left anywhere except the bar. The score thus uses 22 turns, with 15 doubles.

**Exact checks.** `check.py` exhausts the single-man point/die cases in the weight inequality, checks hits to the bar, and enumerates move-away versus hit departures from a starting stack to check the singleton bound. It computes the two lower bounds from the setup and tests both opening orders at all positive lengths through 21. For the upper bound it replays the entire table from scratch: it computes legal sources with bar priority, blocks and bearoff restrictions, checks each used die and each forced pass, updates hits and both inventories, and checks the turn and double counts, high and non-high step counts, and final off/bar totals. No search over longer game histories is assumed in the lower bound.
