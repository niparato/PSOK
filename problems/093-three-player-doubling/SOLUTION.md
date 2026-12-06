# Decision regions as the double cap grows (partial resolution)

Source: Ju et al., *Optimal Doubling Thresholds in Backgammon-like Stochastic Games*, arXiv:2410.19178v1 (2024).

**Question.** There is no numbered multi-double conjecture. In *Optimal Doubling Thresholds in Backgammon-like Stochastic Games*, §4.3, the numbered passage is:

> Remark 4.5. The game with only one double, as it turns out, is exceptionally easy to study. When more doubles are available, Player B from the proof, after accepting a double, may win without having the evaluation reach 1–it suffices to reach the threshold for proposing a double. As we see in Theorem 4.4, the threshold might not be expressible as Player B’s evaluation alone, instead depending on the evaluations of both opponents, forming a curve inside the evaluation triangle. This introduces the implicit problem of determining, for a particle undergoing a random walk, the probability of reaching an arbitrary region before reaching an edge of the triangle.

The corresponding unnumbered future-work item in §5 (p. 16) reads:

> In the three-player variant based on random walk in a triangle, we were only able to determine the decision regions for one double only. The difficulty, as pointed out in Remark 4.5, was determining the probability of a 2-dimensional random walk hitting one region before another. If further progress can be made toward this sub-problem, it would be feasible to determine the decision regions for more complex doubling rules. It would be interesting to see if the decision regions have a limiting shape in the case of infinitely many doubles.
>
> Furthermore, it would be interesting to replace the 6-directional discrete random walk with a continuous random walk, such as Brownian motion.

`problem.md` identifies the issue, but its quoted excerpt is incomplete; the planar Brownian game is a suggested replacement, not the game defined in §4.1. I checked from Remark 4.5 through the end of the paper: §4.4 changes the state space, §5 lists the question, Appendix A proves auxiliary two-player results, and Appendix B simulates with **input** offer/reject thresholds, not optimized two-double regions.

**Result (partial).** With the discrete timing below, optimal response regions need not converge as the double cap grows: on mesh 6 with one acceptance sufficient, there is a sequence of subgame-perfect equilibria in which both opponents take the leader's first offer at \((4,1,1)\) for every even cap and both refuse for every odd cap greater than one, although the value vectors converge.

Tables 1–2 retain the earlier two-double result. The follow-up below determines one set of regions for **every finite cap** on meshes 3–5 (both voting rules) and mesh 6 (one acceptance), exhibits a finite-cap obstruction to extending pure regions on mesh 7, and distinguishes the limit of capped games from the expected-payoff game with no cap. These are not claims that the paper conjectured convergence, that equilibria are unique, or that a limit fails on every mesh.

## Game and scope of the decision regions

Write a site as an integer triple \(p=(a,b,c)\), with nonnegative coordinates summing to the side subdivision number \(n\); its barycentric coordinates are \(p/n\). Label the players \(A,B,C\) in that order. From a positive triple, one of the six ordered transfers of a single unit from one coordinate to another is chosen uniformly. At an edge a zero coordinate stays zero; the two live coordinates exchange one unit in either direction with probability \(1/2\). A vertex is terminal and its player wins. Sections 4.1–4.3 use game evaluation (probability of winning absent offers), stake *per loser*, and expected **net** payment: at stake \(s\) the winner gets \(2s\), both losers get \(-s\). A refused offer makes the proposer the winner at the **old** stake. An effective acceptance doubles everyone's stake and bars only the proposer from making the next offer. Initially all three are eligible. We study both “one acceptance suffices” (One) and “both acceptances needed” (Both); a nonpivotal individual vote does not settle a side bet.

For a precise finite special case we use the timing of the `Doubling` loop in Appendix B: check the edge before offers, resolve at most one offer in the interior before the next step, and test eligible proposers in a fixed priority order (rename the loop's colors \(A,B,C\)). Thus later players can act if earlier ones pass. The edge is played out **without further cube play** at the current stake, equivalently the winner is drawn there with the two edge-walk probabilities. This last convention is important: we are not solving a variant in which new side bets can be made after ejection. We use the §4.2 payment to the winner, not the simulation's printed stake. Appendix B uses Both; we also evaluate One with otherwise identical timing. All actions are public, and players maximize expected net payment. Among tied actions we pass rather than offer and vote to accept rather than fold when indifferent as a pivotal responder. We give *an* equilibrium, not a uniqueness assertion.

## Mesh 7 with two doubles: the earlier tables

In each word the five groups correspond to \(a=1,2,3,4,5\); within a group read one digit per \(b=1,\ldots,6-a\), with \(c=7-a-b\). A digit is the sum of the bits \(A=1,B=2,C=4\). Thus zero means nobody, and 5 means \(A,C\). Edges and vertices have no decisions. The entries in Table 1 name those who **offer if reached** in priority order, not independent simultaneous proposers. The actual offer is by the earliest set bit.

**Table 1. Offer regions, all interior sites**

| Remaining doubles; ineligible proposer | One | Both |
|---|---|---|
| 2; none | `44422/4422/402/11/1` | `40613/0011/563/77/7` |
| 1; A | `44422/4002/402/00/0` | `66666/4442/402/42/6` |
| 1; B | `44400/4000/401/11/1` | `54445/5401/541/51/5` |
| 1; C | `00222/0002/102/11/1` | `32223/1023/123/13/3` |

**Table 2. Response regions, including to off-path offers**

* Last offer, either rule: opponent \(j\) votes to accept iff \(p_j\ge 2\).
* First offer, One: the same test \(p_j\ge 2\).
* First offer, Both: the bits of the following words name the opponents who vote to accept.

| Proposer | Both: first-offer acceptance masks |
|---|---|
| A | `66622/6622/462/66/6` |
| B | `55455/5555/511/11/1` |
| C | `33233/3333/113/11/1` |

For example, at \((1,1,5)\) under Both, \(C\)'s **last** offer would fail: each opponent would get \(6/7-2=-8/7<-1\) on acceptance. But \(C\)'s **first** offer there succeeds. Its value vector at unit stake is \((-4/7,-4/7,8/7)\); the right to make the second offer reverses both votes. At the same site under One, the first offer by \(C\) fails and the value vector is \((-1,-1,2)\).

## Proof

**Hitting calculation.** Let \(D\) be the positive triples on any mesh \(n\ge1\), and \(E\) the remaining triples. For any target region take \(R\) to be its intersection with \(D\): a first visit on the edge itself does not count as *before* the edge. For the event of hitting \(R\) strictly before \(E\), set the value to one on \(R\) and zero on \(E\) (hitting times start at time zero). On \(U=D\setminus R\), enumerate sites lexicographically and put
\[
 L_{pq}=6\mathbf1_{p=q}-\mathbf1_{q\sim p},\qquad b_p=\#\{q\sim p:q\in R\},
\]
where \(\sim\) means neighbors by an allowed transfer from \(p\). For each \(p\in U\) the requested probability is
\[
 \frac{\det(L\text{ with column }p\text{ replaced by }b)}{\det L}.
\]
If \(U\) is empty only the specified boundary values are needed. Indeed, conditioning on the first step gives \(LH=b\). From an interior site we can transfer units from its first coordinate to its second repeatedly to force an edge within \(n\) steps. The conditional probability of reaching the edge within each such block, if still interior, is at least \(6^{-n}\). Thus the chance of remaining in \(U\) through \(kn\) steps is at most \((1-6^{-n})^k\) for integers \(k\ge0\). Any solution of the homogeneous system, extended by zero off \(U\), equals its expected value after \(kn\) steps stopped on exiting \(U\), by repeated averaging. Its absolute value is bounded by its maximum absolute entry times that vanishing bound. Hence it is zero; the matrix is nonsingular and the formula follows by Cramer's rule. This argument also proves the unique averaging extension for **arbitrary prescribed vector data** off \(U\), one component at a time, using the sum of known neighbor data in place of \(b_p\).

For example the interior part of the §4.3 corner for \(C\) (both opposing evaluations at most \(1/6\)) is \(R=\{(1,1,5)\}\) when \(n=7\); from \((2,2,3)\) the probability of this corner before an edge is \(7558/62333\). This is a walk probability, not by itself the value of accepting a double: different exits give different payments.

**Base payoffs.** Each scaled coordinate \(p_i/n\) averages to itself in the interior and along each edge by the opposite-step pairs. It equals the vertex win indicator at the three vertices. On an edge a vertex is reached within the next \(n\) steps with probability at least \(2^{-n}\) by stepping repeatedly toward one end. The same stopped-averaging argument gives uniqueness first on the edges and then in the interior. Thus \(p_i/n\) is player \(i\)'s evaluation (Theorem 4.1), and the normalized vector with no offers left is \(f_i(p)=3p_i/n-1\). It is also the normalized edge data for *every* cube state by the no-further-offers convention. Homogeneity in stake allows it to be set equal to one at the start of any subgame.

**Verification equations.** Let \(M V(p)\) be the average of \(V\) at the six neighbors of an interior site. When \(r\in\{1,2\}\) offers remain, let \(W^i\) denote the already computed normalized values with \(r-1\) remaining and \(i\) barred (use \(f\) for all \(i\) at zero). The payoff vector conditional on acceptance of \(i\)'s offer now is
\[
 T^i(p)=2 M W^i(p).
\]
The factor two is for the new stake; the average is because a step must precede the next offer. Conditional on a failed offer the vector is \(F^i_j=3\mathbf1_{j=i}-1\). Thus the accept mask is precisely the opponents with \(T^i_j\ge-1\): when pivotal this maximizes own payment and otherwise the vote is immaterial. Use \(O^i=T^i\) if the mask contains at least one opponent for One, or both for Both; use \(O^i=F^i\) otherwise. In particular on a last offer \(T^i_j=6p_j/n-2\), so the accept test is \(6p_j\ge n\). This derivation does not assume an indifference principle for *proposers*.

For a worked continuation calculation, consider the first offer by \(C\) at \((1,1,5)\) under Both. If it is taken, the two interior neighbors are \((1,2,4)\) and \((2,1,4)\); with \(C\) barred, Table 1 sends \(B\) and \(A\), respectively, to make a refused last offer there. For player \(A\) those exits are worth \(-1,2\) at the new unit of stake. At the four edge neighbors \((0,2,5),(0,1,6),(1,0,6),(2,0,5)\), the values for \(A\) are \(-1,-1,-4/7,-1/7\). Thus \(T^C_A=(2/6)(-1+2-1-1-4/7-1/7)=-4/7\). Interchanging the first two coordinates interchanges the payees at the two interior exits and permutes the four edge exits, so \(B\) also gets \(-4/7\). The payoffs sum to zero, giving \(8/7\) to \(C\). The numerical certificate below verifies the table used in this calculation.

Fix a row of Table 1 with its barred player, if any. Let \(S\) consist of the sites with nonzero mask. On \(S\) prescribe \(V(p)=O^i(p)\) for the first set bit \(i\); on \(E\) prescribe \(f\). On the pass sites extend by averaging. The hitting calculation with \(R=S\) proves this is unique and exactly evaluates the stated first-offer policy given the already evaluated lower stage. To certify that it is *optimal against the other strategies*, include every priority turn, even if normally preempted: start with \(u=MV(p)\), the value if all pass. For each eligible \(i\) in reverse order \(C,B,A\) compare \(d=O^i_i(p)-u_i\) to zero. If positive set bit \(i\) and replace the entire vector \(u\) by \(O^i(p)\); otherwise leave the bit clear and keep \(u\). By backward induction within the step this compares the two available actions with their correct continuation payments. It remains to check that these bits reproduce the row.

**Finite arithmetic certificate.** Here are the precise loops to verify the tables and corner fraction; they can be performed without searching for strategies. `extend(data)` uses \(U=D\setminus\mathrm{dom}(\mathrm{data})\), orders it as above, and for each component returns the column-replacement determinant quotients with right side \(b_p=\sum_{q\sim p,\ q\notin U}\mathrm{data}(q)\), adjoining the original data. Equivalently solve the same integer-coefficient system by rational row operations. For the corner fraction call it with value one on the singleton and zero on \(E\), and read the entry at \((2,2,3)\). For the strategic inequalities the following is reproducible pseudocode (all array indices denoting sites in the loops are interior unless specified):

```
for rule in [One, Both]:
    W[A], W[B], W[C] = f, f, f
    for r in [1, 2]:
        for p in lexicographic order, i in [A,B,C]:
            t = sum(2*W[i][q] for q adjacent to p)/6   # vector
            J = {j != i : t[j] >= -1}
            check J against Table 2 for this r, i, rule, p
            O[p,i] = t if |J| >= (1 for One, 2 for Both) else F[i]
        for h in ([A,B,C] if r==1 else [none]):
            s = Table 1 masks for (r,h,rule)
            data = f restricted to E
            for p with s[p] != 0: data[p] = O[p,first bit of s[p]]
            V = extend(data)
            for p:
                u = sum(V[q] for q adjacent to p)/6
                for i in [C,B,A] excluding h:
                    d = O[p,i][i] - u[i]
                    check (d > 0) == (bit i in s[p])
                    if d > 0: u = O[p,i]
            save V as new[h]
        W = new
```

Over these comparisons the minimum \(d\) for a set bit is \(25987/638568\) for One and \(1/7\) for Both; the maximum \(d\) for an eligible clear bit is zero in each case. Thus even passes on ties satisfy the specified convention. `check.py` performs these exact comparisons and extrema checks, computes the no-cube data independently from terminal payments, checks the example values, and verifies each linear solution by substitution. As small exhaustive tests it also expands the determinants for every interior target subset on meshes \(1\) through \(4\), and enumerates *all* candidate actual-proposer/pass maps at each checked strategic stage on meshes \(3,4\), verifying existence there without using the seven-mesh tables.

**Why local comparisons suffice despite an unbounded walk.** At every vote and priority turn the computed action attains at least the value of the other action given the computed continuation. At chance nodes the value is exactly its conditional average. This holds at the lower stage as well as the initial stage by the order of verification. Against a unilateral deviation confined to the first \(t\) steps and followed by equilibrium play, backward induction through those steps (and their finitely many within-step decisions) therefore bounds the deviator's payoff above by the computed value. For an arbitrary deviation couple it to its truncation until step \(t=kn\). If the game folded or reached an edge by then, further decisions cannot change its payment. Even with history-dependent actions the walk up to termination uses the specified steps, so the probability of neither event is at most \((1-6^{-n})^k\), by the forced-edge path above, or by sampling the walk independently in advance. With initial stake one, two doubles bound the absolute payment by \(2\cdot 2^2=8\); the difference in expectations is at most \(16(1-6^{-n})^k\), tending to zero. This argument applies from any decision history (in units of its current stake). No unrestricted unilateral deviation improves the payoff, proving subgame perfection and the claimed regions for this special case. For any finite cap \(r\), the same proof uses \(2^{r+1}\) instead of 8 as the absolute payment bound. Thus the same sign checks suffice for each of the finite-cap equilibria below.

## All finite caps: meshes 3 through 6

In the following tables a row specifies **all** four offer words in the order barred \(A,B,C,\text{none}\); votes depend on the proposer but not on the barred player. As in Table 1 each group fixes \(a\), with increasing \(b\); now \(c=n-a-b\). The number \(r\) is the number of doubles **remaining**, not the ordinal number of an offer. Thus for any initial cap the tables also specify continuations after every accepted double. For \(n\le2\) there are no interior decisions.

**Table 3. Offers, all caps**

| Mesh; rule | \(r\) | Barred A | Barred B | Barred C | None |
|---|---|---|---|---|---|
| 3; either | all | `0` | `0` | `0` | `0` |
| 4; either | all | `42/0` | `40/1` | `02/1` | `42/1` |
| 5; either | 1 | `442/42/0` | `440/41/1` | `022/12/1` | `442/42/1` |
| 5; either | ≥2 | `402/00/0` | `400/00/1` | `002/00/1` | `402/00/1` |
| 6; One | 1 | `4442/402/00/0` | `4400/400/41/1` | `0022/002/12/1` | `4442/402/42/1` |
| 6; One | ≥2 | `4422/402/00/0` | `4400/400/11/1` | `0022/002/11/1` | `4422/402/11/1` |

**Table 4. Votes, all caps.** On meshes 3–5 and on mesh 6 at \(r=1\), every opponent votes to take. On mesh 6 under One the other rows are:

| \(r\) | On A's offer | On B's offer | On C's offer |
|---|---|---|---|
| even | `4662/462/42/6` | `4445/551/51/1` | `3222/133/13/1` |
| odd ≥3 | `4662/462/42/0` | `4440/551/51/1` | `0222/133/13/1` |

At \((4,1,1)\) player A actually offers when the cube is fresh. The last digits of the A column are 6 and 0: this changes the **effective** answer, not just a nonpivotal vote on an offer that never occurs.

### Proof and finite certificates

**Search first.** On meshes 3–5 and at each level \(r=1,2,3\) the checker enumerates the Cartesian power \((\{\mathrm{pass}\}\cup\{\text{eligible players}\})^{|D|}\) for **each** barred state and the fresh state, under each voting rule. For each map it derives votes and payments from the lower-level values, extends the indicated stopping payments harmonically, recomputes the priority decisions backwards, and retains the map iff its actual outcomes agree everywhere. Every pure site-dependent map with the stated tie and voting conventions must occur here, since its payoffs solve precisely those extension equations. In each search there is just one retained map; its decisions agree with Tables 3–4. In particular this includes the two-double mesh 5 not covered previously. The search tests finite cases only. The arguments that follow establish all caps without extrapolating from that search.

**Affine verification.** Fix a proposed row of votes and offers. Starting with the lower-stage values \(W\), use its *prescribed* vote branches for \(T^i=2MW^i\) versus \(F^i\) and its prescribed first proposer on each stopping site; extend on the pass sites. Call the resulting vector of four value functions \(G(W)\). It is affine in \(W\): boundary terms are constant, and the inverse averaging matrix on each pass set is fixed. Now compute each vote margin \(T^i_j+1\) and each offer margin \(O^i_i-u_i\) by taking the **specified** continuation branch in the reverse-priority comparison, whether or not its signs have yet been certified. They, too, are affine. Thus signs and equality of value arrays on vertices of a simplex certify the weak inequalities and equalities throughout it. For a strict sign it suffices that every vertex has the weak sign and that vertices with strict sign have positive total weight at the point under test. This applies also to two consecutive prescribed updates by composition. In the arithmetic below `prescribed_step` implements the same evaluation and comparison loops as the pseudocode for Tables 1–2, taking its input rows from the indicated tables.

**Meshes 3–5.** At \(n=3\) the only interior point steps straight to the edge, and the mean no-cube payoff is zero for every player. All take and all pass (rather than offer at a tie), at every cap. For \(n=4,5\) let \(H\) consist of the permutations of \((n-2,1,1)\); call the player with the largest coordinate there the leader. For all rows with \(r\ge2\) only the eligible leader at a point of \(H\) offers. Define \(L(z)\) to be the four value functions obtained by prescribing \(z\) to the leader and \(-z/2\) to each opponent at these offer sites, prescribing \(f\) at the edge and extending on pass sites (including points of \(H\) with barred leader). This definition is affine in \(z\).

The following is the scalar certificate. The two updates starting at \(f\) with \(r=1,2\) give \(L(z_2)\). Write \(g(z)=c+bz\). At each of the endpoints \(z_2,g(z_2)\), the row for \(r\ge2\) applied to \(L(z)\) has all required signs and gives \(L(g(z))\).

| \(n\) | \(z_2\) | \(c\) | \(b\) | \(c/(1-b)\) |
|---|---:|---:|---:|---:|
| 4 | 5/6 | 7/6 | −1/3 | 7/8 |
| 5 | 26/15 | 328/195 | −4/39 | 328/215 |

To reproduce the certificate, for each \(n\) evaluate Tables 3–4 twice from \(f\), and compare all four arrays to the stated extension at \(z_2\). For each of the two endpoints build the extension afresh, evaluate the row once and compare all entries with the extension at \(c+bz\); the checker also tests that this scalar belongs to the closed interval between the endpoints. Because all opponents vote yes, these checks serve both rules. By affinity that interval is invariant with the stated row optimal, proving the claim by induction. Since \(-1<b<0\), the difference from the fixed point is multiplied by \(b\) each time; the last column therefore gives the limiting leader payoff at an offer site. In particular the decision regions themselves are eventually constant here.

**Mesh 6: why the alternating replies persist.** For \(r\ge2\) the only offer is by the unique largest-coordinate player if eligible; at \((2,2,2)\) all pass. For an odd level define a trial lower-stage array \(L(x,y)\) as follows. Use precisely these stop sites; at a permutation of \((4,1,1)\) prescribe 2 to the leader and −1 to each other player. At a permutation of \((1,2,3)\) prescribe, **in order of increasing coordinate**,
\[
   (-7/6+x,\quad 1/6+y,\quad 1-x-y).
\]
Use \(f\) on the edge and extend on the pass sites for each barred state and the fresh state. Thus \(L\) is affine. Write \(G_e,G_o\) for the prescribed updates on the even and odd (≥3) branches of Tables 3–4. Direct rational evaluation from \(f\) for levels 1 through 9 gives the tabulated signs and at level 9 gives \(L(x_9,y_9)\), with
\[
 (x_9,y_9)=(-1401169577272,-6929113570376)/14107575828454563.
\]
This point belongs to the triangle **with the origin removed**
\[
    -1/1000\le x<0,\qquad 6x\le y\le4x.
\]
The next table is a certificate for an entire pair of levels, not two more sampled caps. At each input vertex, \(G_o G_e L(x,y)=L(a,b)\).

| \(x\) | \(y\) | \(a\) | \(b\) |
|---:|---:|---:|---:|
| 0 | 0 | 0 | 0 |
| −1/1000 | −4/1000 | −272/1035125 | −943/828100 |
| −1/1000 | −6/1000 | −709/2070250 | −6891/4140500 |

Here are the precise remaining vertex checks. Form each \(L(x,y)\) by the stated harmonic extensions, run the even row, then on that output run the odd row. At each stage check all reply and priority comparisons. At the origin only, test the *weak* sign for each prescribed branch: this is an affine evaluation at an excluded vertex, **not** a claim that strict fold or offer decisions at a tie obey our convention there. At both other vertices use the usual strict signs for folds and offers, and also test \(T^i_j>-1\) for both opponents of a leader with coordinate 4 on the even row. Apply the latter strict test also at the even seed levels. Compare the final arrays with \(L(a,b)\); at the origin the intermediate array also equals \(L(0,0)\). `period_two` carries out exactly these computations, with all linear solves checked by substitution.

The two nonzero images are in the punctured triangle and have \(0<a/x<1/2\). Any input other than the origin has positive weight on the nonzero vertices; hence both stages have all required signs there, including the strict change of preference at the high corner. Its image has \(a<0\), stays in the triangle by convexity, and satisfies \(|a|\le |x|/2\) by affine interpolation of the coordinate inequalities. Induction now gives both rows for arbitrarily large caps. Moreover both coordinates of the odd-level parameter tend to zero, since \(|y|\le6|x|\). Affinity and \(G_e L(0,0)=L(0,0)\) give the *same* limit for even and odd values. The opponents' strict preferences at \((4,1,1)\) approach indifference from opposite sides. Thus convergence of the payments does not imply pointwise convergence of the take regions. On a fixed finite mesh a limiting set in the sense of eventual membership at every site would require convergence at this site as well. This counterexample uses a consistent choice of continuations as the cap increases, not a different equilibrium selection at each initial cap.

## Mesh 7: a pure continuation that cannot be extended one more level

There is a separate difficulty in trying to solve *all* meshes by iterating pure offer tables. Under One, Table 5 gives equilibria through seven remaining doubles, but with **these lower-stage continuations fixed** and responders voting according to their pivotal preference, at eight remaining doubles and B barred there is **no** pure equilibrium given by site-dependent offer regions. This remains true allowing either priority action at a proposer tie at that eighth level. We do not exclude other choices at lower levels, randomization, or dependence on more of the history. The barred state is relevant to a game that can continue with eight doubles after a B offer. It is not the fresh eight-double state.

**Table 5. Mesh 7, One.** For all seven levels and all proposers the opponent's acceptance test is \(p_j\ge2\). Repeated row numbers denote identical words (not identical values).

| \(r\) | Barred A | Barred B | Barred C | None |
|---|---|---|---|---|
| 1 | `44422/4002/402/00/0` | `44400/4000/401/11/1` | `00222/0002/102/11/1` | `44422/4002/402/11/1` |
| 2 | `44422/4422/402/00/0` | `44400/4400/411/11/1` | `00222/0022/112/11/1` | `44422/4422/402/11/1` |
| 3 | as 2 | as 2 | as 2 | `44422/4422/412/11/1` |
| 4 | `44422/4422/000/00/0` | `44000/4400/410/11/1` | `00022/0022/012/11/1` | as 3 |
| 5 | `44022/4002/000/00/0` | `44000/4000/000/11/1` | `00022/0002/000/11/1` | `44022/4002/000/11/1` |
| 6 | as 1 | as 1 | as 1 | as 1 |
| 7 | `44422/4622/402/00/0` | as 2 | as 2 | `44422/4622/412/11/1` |

**Proof.** Evaluate the seven rows in order from \(f\) by the sign checks above. Compute stage-eight \(O^A,O^C\) from the stage-seven barred arrays and the pivotal vote rule; neither offer has an indifferent opponent at any interior site. We give a small exhaustive certificate to avoid having to solve a system for each of \(3^{15}\) maps. Use labels \(P,A,C\) for pass, actual offer by A, actual offer by C. Let \(K\) be the largest absolute component of any edge value or stage-eight offer value. Every putative map's value up to the next offer or edge is bounded componentwise by \([-K,K]\), since the first exit occurs almost surely. Start arrays \(l,h\) at these bounds in the interior and at \(f\) on the edge. At each site start with all three possible labels.

For vectors \(s\le t\) bounding the all-pass continuation \(MV(p)\), calculate a superset \(B_p(s,t)\) of feasible priority outcomes as follows. Start the later-turn labels at \(\{P\}\); process players C then A. For each later label \(m\), let \([d,e]=[s_i,t_i]\) if \(m=P\), otherwise let \(d=e=O^m_i(p)\). Allow \(i\) if \(O^i_i(p)\ge d\); allow \(m\) if \(O^i_i(p)\le e\). Replace the label set by the union of those outputs. For any actual continuation in the interval and either tie decision, these comparisons cannot discard the true outcome, by backward induction on the priority turns.

Repeat the following operation 30 times, using averages from before each iteration: at every \(p\), set \(s=Ml(p),t=Mh(p)\); intersect the current labels with \(B_p(s,t)\). For each surviving label use the vector interval \([s,t]\) if it is \(P\), or the singleton \(O^m(p)\) otherwise. Set \(l(p),h(p)\) to their componentwise minimum lower and maximum upper endpoints. By induction these arrays enclose every equilibrium map's values, and its labels all survive. With bits \(P=1,A=2,C=4\) the resulting label-set word is `44111/4511/731/22/2`. Only three sites have more than one label. For each of the resulting \(2\cdot3\cdot2=12\) maps \(m\), extend \(O^{m(p)}(p)\) from the offer sites with edge data \(f\) to get \(V\). Test \(m(p)\in B_p(MV(p),MV(p))\) at every site. No map passes. `nonextension` checks the seven starting rows, the lack of responder ties, the pruning word and all twelve exclusions exactly. Thus the obstruction is failure of the incentives themselves for the specified continuation, not failure of a policy iteration algorithm to converge.

## Unbounded stakes are not the finite-cap limit

There is also a sharp integrability distinction for the *literal* unlimited-doubles expected payment. Write \(\tau\) for the number of steps until first hitting an edge (zero when starting on an edge); presample the walk even when play folds. At most \(\tau\) doubles can be accepted. On meshes \(n\le4\), from any interior site at most two of the six neighbors are interior. Hence \(\Pr(\tau>t)\le(1/3)^t\) for integers \(t\ge0\). Expanding \(2^\tau=1+\sum_{0\le t<\tau}2^t\) gives \(\mathbb E 2^\tau\le1+\sum_{t\ge0}(2/3)^t=4\). All strategies have integrable payment, bounded in absolute value by \(2\cdot2^\tau\) at initial unit stake. In particular the stationary mesh-4 policy in Table 3 is also an equilibrium with no cap, with values \(L(7/8)\): the verified interval contains its fixed point, and at that point the affine update and all signs verify the stationary policy against itself. To justify verification without a cap, truncate at step \(t\) paying the computed continuation at the current stake if still interior. With \(J\) the largest absolute component of the finite stationary value array, the error in expectation between truncated and actual payment for *any* strategy is at most \((2+J)\mathbb E[2^\tau\mathbf1_{\tau>t}]\to0\) by integrability (folds or edge contact earlier use their exact expected payoff). Backward induction in the truncated game bounds every unilateral deviation and gives equality for prescribed play, hence also in the limit. Mesh 3 has the same conclusion directly, since no second interior turn can be reached.

In contrast, for **every** \(n\ge5\) some legal strategies with unlimited doubles have **undefined** expected net payment. This is a statement about the payoff domain, not a claim that rational players follow those strategies. Have the first eligible player offer on every interior step and have everyone accept. Embed the six positive triples of mesh 5 by adding \((n-5,0,0)\), and start in that set \(S\). All six are interior; unit transfers within it are unchanged. On the three permutations of \((3,1,1)\) before translation give weight \(v=1\), and on the three permutations of \((2,2,1)\) give weight \(v=2\). A site of the first type has two neighbors of the second type in \(S\); a site of the second type has two of each type there. Thus the sum of neighbor weights in \(S\) is respectively 4 or 6, at least \(3v(p)\). If \(Q\) is the one-step transition matrix killed on leaving \(S\), then \(Qv\ge v/2\) and by positivity \(Q^t v\ge2^{-t}v\). Since \(v\le2\), the probability of staying in \(S\) through time \(t\) is at least \(2^{-t}v(p)/2\), a lower bound also for \(\Pr(\tau>t)\). The checker constructs the neighbors for these inequalities on the untranslated mesh.

With no refusal the winner is determined only by the walk. On \(\tau>t\), the conditional probabilities at time \(t\) of A winning and of A losing are each at least \(1/n\), by the positive integer coordinates and the no-cube evaluation. For either event \(I\), the expansion of \(2^\tau\) gives
\[
 \mathbb E[2^\tau\mathbf1_I]\ \ge\ \sum_{t\ge0}2^t\Pr(\tau>t,I)
 \ \ge\ \sum_{t\ge0} v(p)/(2n)=\infty.
\]
One accepted double per interior step makes the terminal stake exactly \(2^\tau\). Both the positive and the negative parts of A's net payment therefore have infinite expectation. Almost-sure absorption alone cannot justify treating the uncapped model as a bounded-payoff stopping game. This does not preclude studying finite-cap limits (as above) or uncapped play with a suitable restriction on admissible strategies.

**Scope.** The hitting formula is valid for prescribed regions on every finite mesh; it does not prescribe mutually optimal regions there. The paper's one-double analysis and the earlier two-double tables do not imply the all-cap certificates, the alternating effective response, or the nonextension result. In particular the latter two do not exclude a convergent equilibrium selection with different continuations. General finite-mesh decision regions for arbitrary caps and voting rules, any mesh-refinement limit, and the proposed Brownian replacement are not determined here.
