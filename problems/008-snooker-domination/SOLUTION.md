# Snooker domination

Use the rules of Fiscus–Hurlbert–Myzelev–Pence, *A New Dominating Set Game on Graphs*, v2, §1. The state S is the **union** of all selected vertices; there are no separate ownership conditions. Each move selects any vertex outside S, whether or not it newly dominates a vertex. The mover wins immediately if the resulting set dominates, i.e. its closed neighbourhood is the whole graph. N means a next-player win and P a previous-player win (at the start, a second-player win).

## Conjecture 24: finite counterexample

On the Cartesian grid the vertices are (row,column); neighbours differ by one step in just one coordinate, without wraparound. For each undominated state (that is, S not a dominating set), evaluate

    win(S) = any over v outside S of [S+v dominates or not win(S+v)].

The second alternative is needed only for nonterminal children. Every legal move occurs, and induction on the remaining vertex count proves the test. In `src/main.rs` the dominated mask is the bitwise union of the closed neighbourhoods in S, but the *available* mask is the complement of S, not of that union. Immediate wins are examined first and a single winning child suffices; returning false requires defeating every possible move. Caching a result by S (dense or sparse storage) thus gives exact play without depth cutoffs or assumed symmetries.

[run_open.txt](results/run_open.txt) gives N at 2×7. Independently `check.py` uses coordinate sets, the same terminal rule, and tests each of the fourteen first vertices. [run_check.txt](results/run_check.txt) gives just (0,1),(0,5),(1,1),(1,5) with zero-based indices. Equivalently, in either row the referee's counts of winning second replies, from column 1 to 7, are 4,0,2,1,2,0,4. Thus the grid has even order, both sides >1, and violates Conjecture 24 in §5. Only the initial N/P verdict is checked by **both** programs. Taking the unordered side lengths 2≤a≤b with ab even and ≤30 gives 14 cases for a=2, four for a=3, four for a=4 and one for a=5. The other 22 outcomes in `run_open.txt` and `run_ladders.txt` are P. No inference about larger boards is needed.

## Problem 29: all m≥6, by hand

In K(m,2) vertices are pairs from [m]; two distinct vertices are adjacent iff disjoint. Write 12 for {1,2}. Any ground-set permutation preserves adjacency, so open with 12. The second player cannot select 12 again. Up to permutations fixing 12 as a set there are exactly two cases:

* **34**: vertex 13 remains undominated (unselected and meeting both choices). Play 56, available since m≥6. No pair can intersect three pairwise disjoint pairs; hence every vertex is dominated.
* **13**: vertex 23 remains undominated. Play 23. The three selected vertices dominate themselves. Any other pair contains at most one of 1,2,3 and misses at least one of 12,13,23, so is adjacent to it.

The witnesses after move two also exclude a win on move one by monotonicity. The third move therefore wins in both cases. The triangle is on the *ground set*, not the game graph (the three vertices there are independent). This transfers the two replies in Brešar, Dorbec, Klavžar and Košmrlj, *How long can one bluff in the domination game?* (2017), proof of Theorem 4.3, from a game with different legality and objectives. The case split is why allowing moves without new domination causes no gap. The two types of dominating triples occur already in Ivančo–Zelinka (1993), Theorem 1. `run_kneser.txt` is a small check, not an induction in m.

## Scope of the other tests

For Problem 25 change the path coordinates to cyclic coordinates. `run_open.txt` gives P on (3,4),(4,4),(4,5),(4,7), N on (3,3),(3,5),(3,7),(5,5),(3,9),(3,3,3). Only within **these ten** is P equivalent to having a factor C4. For d=1, C5 is already P by Theorem 8, and the P outcome for C4□C4 also follows from the known involution shifting both coordinates by two (distance four). The general product problem remains open here. `controls.sh` prints outcomes for 33 inputs covered by Theorems 8,9,20,21,22, not 33 theorems or automatic assertions against expected values.

## Referee points

All three are accepted. The four winning openings require the all-openings check; the referee notes the same result in the 2026-11-26 public record *Solved conjectures*, and priority is not established here. The third-move strategy is an application of prior work. The product observations and control comparisons are finite tests only.
