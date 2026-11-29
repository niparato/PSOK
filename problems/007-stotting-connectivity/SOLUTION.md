# Tight connectivity games

In Carmesin–Mogge's unbiased Maker–Breaker game each player takes one free element per round. In the ordinary game Breaker moves first; in stotting Breaker chooses the order **before each round**. Maker wins upon owning a winning set. In the cycle matroid a spanning set is precisely an edge set containing a spanning tree, so this is the graphic instance of the Lehman game. Tight here means that the board is the disjoint union of two spanning trees; the edge count alone does not suffice (a bridge cannot belong to two disjoint trees).

**Theorem.** On every such graph on n≥4 vertices, including parallel edges, ordinary second-player Maker wins but stotting Breaker wins. In particular K4 is a natural separation as asked in §3; this says nothing about threshold biases.

**Ordinary play.** This is Lehman's two-tree strategy: contract Maker's edges and delete Breaker's. Maintain two disjoint spanning trees. If Breaker takes an edge of the first tree (interchange the trees if necessary), the other tree has an edge crossing the cut left by that deletion. Maker takes and contracts this crossing edge; the first tree minus the deleted edge and the second minus the contracted edge now span the quotient as disjoint trees. Initially the trees use all edges and this remains true. After n−1 contractions Maker spans. This is also consistent with Propositions 2.2 and 1.3. Proposition 1.1 gives the ordinary **Waiter** implication; the ordinary Maker implication from stotting Maker needs no proposition since always choosing Breaker first is legal.

**Stotting play.** There are exactly n−1 rounds, so spending any Maker move on a cycle loses. An unclaimed edge e internal to a Maker component is a trap: its endpoints can never separate. If it exists **before the last order is chosen**, reserve that particular e. On each Breaker move before the last round some other free edge remains, even if that edge too is a trap. Maker either takes e and loses or faces e among the last two edges. Then Breaker moves first and leaves e. Without the timing proviso the lemma is false: on K4, with Maker first each time, the rounds (ab,ac), (cd,ad), (bc,bd) already give Maker a spanning tree on playing bc, despite the free internal bd.

Let Maker move first through the first n−3 rounds, unless a cycle or a reserved trap already decides play. Immediately **after** Maker move n−3 there are n−3 Maker edges and n−4 Breaker edges, hence five free edges. If Maker is acyclic there are three components. In the absence of a trap, count the edges between each pair of components. Relabelling three components permutes the three pair types arbitrarily; the partitions below exhaust five into at most three parts. Connectivity depends only on these counts, not on the interior of a component.

|counts|Breaker reply and continuation|
|---|---|
|5,0,0|One component has no exit.|
|4,1,0|Take the singleton; a component has no exit.|
|3,2,0|Take from the triple, leaving 2,2,0.|
|2,2,1|Take the singleton, leaving 2,2,0.|
|3,1,1|Take a singleton; choose Breaker first next round and take the other singleton. This cuts off their common component.|

With 2,2,0 let Maker go **first** next round: taking either member of either pair turns its mate into a trap while the final order is still undecided. This completes the proof without computation. On K4, more explicitly, respond to ab by cd; the swaps of endpoints of ab and of cd make every second Maker edge equivalent to ac. Answer by ad, then take bd first in the last round, leaving the cycle edge bc.

**Fixed orders are different.** Take trees {ab,ac₁,ad} and {ac₂,bc,cd}, where ac₁ and ac₂ are parallel. After Maker takes ab the counts are 3,1,1. Under `lastswitch`, Maker again moves first next round: after any Breaker reply at least one singleton remains. Taking it merges d with one side, leaving only crossing edges (the unchosen singleton, if still free, also crosses). Maker can therefore complete the tree on the last move. The general theorem needs the freedom to switch earlier.

**Finite checks.** `src/main.rs` lists winning sets, for connectivity by testing each (n−1)-edge subset for connectedness. For a pair of disjoint claimed sets and the phase within the round, evaluate whether Maker can force a win. A completed winning set is true; if every winning set meets Breaker it is false. Otherwise branch on **all** free elements (even ones in no live winning set); use existential choice for Maker, universal for Breaker. At the start of a stotting round take the conjunction for the two orders. Each move reduces the number free, so induction proves the recurrence, including short-circuit evaluation. Sorting moves only changes their order and the cache includes the phase. `check.py` independently checks the two connectivity and two triangle cases in [run_check.txt](results/run_check.txt), not every game in the tables.

`random_tight.py` rejects intersecting pairs of labelled Prüfer trees, takes their union and samples an extra missing edge for the comparison. Seed 1, 12 draws per n=5,…,8 are **samples**, not an enumeration (only ten distinct labelled tight boards at n=5). The ordinary and adaptive results are in [the original tally](results/run_random_tight.txt): among the 36 enlarged boards at n=6,…,8 adaptive Breaker wins 34. At n=5 every enlargement is K5 minus one edge. The script now also requests and tallies `lastswitch` on the tight samples. A separate check on the same draws contracted a Maker edge, deleted a Breaker edge and evaluated the fixed order to one component or an exhausted board: [12 Breaker wins at each size](results/check_lastswitch.txt). Neither random nor named-board experiments prove the theorem for general n.

## Referee points

The four points are accepted: the trap lemma needs a future order choice, fixed-order results need their own test, the three-component proof uses adaptive order and distinguishes the two implications, and the finite minimax checks do not replace the proof or the two-tree hypothesis.
