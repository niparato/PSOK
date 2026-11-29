# Completion at chance nodes

Consider Algorithm 1 of Cohen-Solal & Cazenave, arXiv:2611.24486v1. The decision problem here is to maximize (or at MIN minimize) expected terminal utility. V* is the terminal payoff, max/min of child values, or the probability-weighted mean at a chance state. Assume a finite acyclic graph with nonempty successor lists at nonterminals, decision root, payoffs in {−1,0,1}, positive probabilities summing to one and exact arithmetic. A comparison of different nonterminal heuristic estimates need not be accurate or bounded.

The displayed revisit comprehension `{r_{s,a}=0 | a ∈ actions(s)}` literally collects truth values, not actions. In both variants we use `{a ∈ actions(s) | r_{s,a}=0}`, as required by `best_action` and the prose of §3.1. It is the resolution branch of `backup_value` that we test as printed.

On expansion initialize every edge to a terminal with (c,v,r)=(payoff,payoff,1), and every other edge with (0,heuristic,0); initialize visit counts n to one. An iteration expands one new node or descends through unresolved edges, updating the edge traversed with the returned triple and incrementing n. MAX/MIN back up the lexicographic extremum of (c,v). They resolve when all children resolve or a child has respectively c=1 or c=−1. Chance backs up (trunc(Σpc),Σpv), truncating toward zero. In the printed `else` the test **(min c) = −1** also resolves a chance node; replace its resolution test by “all outgoing edges resolved.” At decisions `best_action` compares c, then v, then uses visits to break ties. `safe_action` compares visits before v.

## A trace not repaired by a longer time budget

At MAX let a1 lead to a chance node (estimate −0.9) with a terminal loss of probability 1/4 and a MAX node (estimate −1) whose only move wins of probability 3/4. Let a2 lead through three forced MAX nodes, all estimates 0, to a draw. Thus V*(a1)=1/2>0=V*(a2). The first iteration expands the root; the next three prefer and expand the draw chain. Here are the root edges (c,v,r,n):

|After iteration|a1|a2|
|---|---|---|
|4, either rule|(0,−0.9,0,1)|(0,0,1,4)|
|5, printed|(0,−1,1,2)|(0,0,1,4)|
|5, corrected|(0,−1,0,2)|(0,0,1,4)|
|6, corrected|(0,1/2,1,3)|(0,0,1,4)|

Through iterations 1–4 both marks are zero and the draw estimate 0 strictly beats −9/10. On iteration 5 the outcome triples are (−1,−1,1) and (0,−1,0): trunc(−1/4)=0, the mean estimate is −1 and the printed test returns 1. In the printed case BOTH edges are frozen after five visits to the root: no further iteration changes even a visit count. Thus stopping at first resolution instead of using the paper's time limit does not cause the counterexample. After correction best chooses a1, safe still chooses a2 forever. This tests the printed resolution branch, not the authors' experimental software.

## Exactness and termination (by hand)

Simultaneously induct on the height of an edge's target, for every stored triple: (i) unresolved implies c=0; (ii) resolved implies v=V* and c is +1 or −1 exactly at the corresponding endpoint of [−1,1], zero otherwise. Terminal edges and heuristic initializations satisfy both. At an unresolved MAX, no child has c=1 and some unresolved child has c=0, so max c=0. At an unresolved MIN the signs reverse. At an unresolved chance node a positive weight multiplies zero; the mean of the marks lies strictly between −1 and 1. Thus its truncation is zero. At an all-resolved decision, ordering by (c,v) orders by true value since the exact endpoint mark is monotone in v. Early MAX resolution via c=1 must use a resolved child by (i); its value 1 cannot be exceeded. MIN with −1 is dual. At a resolved chance node all v are correct, and positivity implies the mean reaches an endpoint iff all values (equivalently all marks) equal it. This proves both assertions, including for triples retained at another incoming edge of a transposition.

Until the first resolution of the root each descent takes only unresolved edges, never into a terminal, and ends because the graph is acyclic. It either expands a new state or finds an expanded state with no unresolved outgoing edge. In the second case the incoming edge, previously unresolved, becomes resolved (if already at the root the search is finished). Resolved edges are never traversed or reset. Charging each iteration to a first expansion or a distinct 0→1 edge update bounds iterations through first resolution by |S|+|E| (a root with all edges resolved returned resolution on its previous backup). A stale unresolved edge into an already solved state causes no difficulty. No fairness assumption on chance sampling is needed. At resolution either every root edge is exact or the first comparison by c selects a proved extremal child. Thus best is optimal. **Not** every v need be exact: MAX can have a winning terminal and an unresolved losing move estimated at 2. An argmax of v alone could select the latter.

## Computation and limits

`uem.py` uses rational edge probabilities (random positive weights normalized exactly), estimates and backups, and a separate memoized full expectiminimax recursion for scoring the selected actions. Equality of scores is exact; a draw on integer weights with a common denominator samples only unresolved edges. The test with payoffs (1,1,0) and probabilities (1/2,1/2−2⁻⁵⁴,2⁻⁵⁴) checks the stored lottery edge (c,v,r)=(0,1−2⁻⁵⁴,1) as well as selection of the alternative forced win. Its mean 1−2⁻⁵⁴ rounds to 1 in binary64, which previously forged both a value and an endpoint mark. Even fixing just the mark would not distinguish all close interior values. The code's numerical guarantee concerns rational inputs satisfying the hypotheses; pass exact fractions for intended non-dyadic probabilities.

The run log tests the explicit tree and 2,000 generated trees against **every** child's exact continuation, not every possible game. With the old floating arithmetic and tolerance the reported best/safe counts were 150/791 and 0/884; the rational runs (including exact weighted draws) are 140/796 and 0/875. Switching to best at a solved root duplicates the best column, not another independent success. Neither the experiments nor the induction cover cycles. Nor do the endpoint comparisons solve arbitrary real-score games: a sure +1 has mark 1, whereas an equiprobable +4 or 0 has mean 2 but mark 0.

## Referee points

1. The literal revisit comprehension is ill-typed. Only the resolution predicate, not that comprehension or the time cutoff, is copied literally.
2. The strict inequalities in the trace determine the final action at every positive deadline, independently of tie-breaking and sampling.
3. Early resolution and transpositions are covered by the edge invariants and the progress count; only the decision at a resolved root is guaranteed optimal.
4. The regression now checks the stored lottery value itself. Its assertions and the exact −9/10 heuristic leave the archived error counts unchanged.
5. The earlier deterministic completion theorem (Cohen-Solal 2021, Definition 1 and Theorem 7) does not cover chance nodes. No priority claim follows from the absence of a stochastic completeness theorem.
