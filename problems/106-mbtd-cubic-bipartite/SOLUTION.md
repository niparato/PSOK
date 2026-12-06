# Counterexamples to two theorems on cubic graphs

## Source and statement

J. Forcan and M. Mikalački, *Maker-Breaker total domination game on cubic graphs*, Discrete Mathematics and Theoretical Computer Science 24:1 (2022), #20, doi:10.46298/dmtcs.8529, arXiv:2010.03448v4, Section 1, states:

> Finally, we are interested in MBTD games on cubic bipartite graphs and the union of bipartite graphs and prove the following.
>
> Theorem 1.6 A cubic bipartite graph is D.

This is a published theorem, not an open question. Its proof is in Section 2, p.23 of the published version and v4. The printed instruction joins each u_i to v_i, v_(i+i), v_(i+2). We read v_(i+i) as a typo for v_(i+1), as suggested by the subsequent argument. With that reading the proof assumes a circulant labelling, indices modulo n/2. It does not justify reducing arbitrary cubic bipartite graphs to this family.

A total dominating set meets the open neighbourhood N(v) of every vertex v. In the game Dominator and Staller alternately claim unclaimed vertices; Dominator wins on acquiring a total dominating set, Staller on acquiring all of N(v) for some v. The D-game starts with Dominator and the S-game with Staller. Class D means Dominator wins both, S means Staller wins both, and N means the first player wins. Monotonicity of the players' winning conditions rules out a second-player-only outcome. Let tdom be the maximum number of parts in a partition of the vertices into total dominating sets.

## Result: Theorem 1.6

The earlier paper of V. Gledel, M. A. Henning, V. Iršič and S. Klavžar, *Maker-Breaker total domination game*, Discrete Applied Mathematics 282 (2020), 96–107, arXiv:1902.00204v1, Theorem 3.1, already implies that the Heawood graph is not D: it states tdom=1 implies Staller wins the S-game, and the text following it gives tdom=1 for the Heawood graph. In the authors' revised version dated 4 September 2019 ([preprint](https://users.fmf.uni-lj.si/klavzar/preprints/MB-total-game-revised.pdf)) this is Theorem 3.3; the published version's numbering has not been checked. All other counterexamples below have tdom at least 2, and hence are not covered by that theorem.

The independent verifier proves the following finite classification, assuming the stated nauty generation and its exhaustive generation guarantee. Columns count isomorphism classes of connected cubic bipartite graphs.

| vertices | D | N | S | not D |
|---:|---:|---:|---:|---:|
| 6 | 1 | 0 | 0 | 0 |
| 8 | 1 | 0 | 0 | 0 |
| 10 | 2 | 0 | 0 | 0 |
| 12 | 5 | 0 | 0 | 0 |
| 14 | 5 | 1 | 7 | 8 |
| 16 | 21 | 3 | 14 | 17 |
| 18 | 29 | 16 | 104 | 120 |
| 20 | 108 | 110 | 485 | 595 |

The Heawood graph is S: Staller wins as either player. It is the only graph in the list with tdom=1. Theorem 1.6 is false. The circulant family used in its proof is D for m=3,...,10; these checks do not contradict that restricted family. See [circulant check](results/circulant_check.txt).

## Second finding: Theorem 1.7

The same source states: “Let G be a connected cubic graph on n ≥ 6 vertices containing the claw-factor, and let k ≥ 2 denote the number of vertex disjoint claws in G. For k = 2, G is D. For k ≥ 3, the graph G is S.” This too is false as stated. Of the 38 connected cubic bipartite graphs on 16 vertices, 23 have a claw-factor (k=4); 13 are D, 2 are N and 8 are S. Their factor centres are listed in [the check](results/claw_factor_check.txt). Thus the two stated theorems contradict one another on all 23 graphs, but these are not 23 counterexamples to each theorem: 15 (13 D and 2 N) refute Theorem 1.7, 10 (2 N and 8 S) refute Theorem 1.6, and exactly the 2 N graphs refute both. Here S means Staller wins both starting-player games, not merely the S-game. In Section 2, pp.24–25, the proof for k≥4 assumes three consecutive claws with corresponding x, y, z leaves joined, which is not a general property of claw-factors.

A claw-factor is a spanning subgraph consisting of k vertex-disjoint copies of K_(1,3), so n=4k. In a cubic graph it is equivalent to a choice of centres whose closed neighbourhoods partition the vertices: a factor centre already uses all three of its incident edges inside its claw. Conversely, take just the three centre-to-neighbour edges in each part N[c]. The induced graph on N[c] need not be a claw in a general cubic graph, because leaves may be adjacent; the factor is a subgraph, not necessarily induced. In a bipartite graph those leaf-to-leaf edges cannot occur. If a,b are the numbers of centres on the two sides A,B, then |A|=a+3b and |B|=3a+b. Cubicity gives |A|=|B| by counting edges, hence a=b, k=2a and n=8a. Consequently 16 vertices is the only order in 6..20 with k≥3.

### Prior prism results and a hand-checkable witness

The ninth graph in the factor list, `O????B_sDOI_I_DO@W?M?`, is the octagonal prism C_8 □ K_2. Its two cyclic rows are

- (u_0,...,u_7) = (0,9,3,13,7,14,4,10),
- (v_0,...,v_7) = (8,1,11,5,15,6,12,2).

There are exactly the two row cycles and the eight edges u_i v_i. Its D outcome is already implied by Gledel et al., arXiv:1902.00204v1, Theorem 4.3: P_(2a) □ C_m is D for a≥1, m≥3. Set a=1,m=8. The same numbering is present in the 4 September 2019 revision; the journal numbering is not checked. This is separate from the earlier Heawood theorem. The target paper itself credits the prism D result to Gledel et al. in Claim 2.8, so this example also makes Theorem 1.7 incompatible with that claim.

M. Knor and P. Potočnik, *Efficient domination in cubic vertex-transitive graphs*, European Journal of Combinatorics 33 (2012), 1755–1764, doi:10.1016/j.ejc.2012.04.007, Lemma 2.1, is prior work on efficient domination in prisms. We have not checked the full statement of that lemma and do not rely on it. The relevant closed-neighbourhood partition (efficient dominating set, or perfect code) is explicit: for m=4r, r≥2, take centres u_(4j),v_(4j+2), 0≤j<r. Each row vertex belongs to exactly one closed neighbourhood: in the u row, the indices 4j−1,4j,4j+1 come from u_(4j), and 4j+2 from v_(4j+2); the v row has the analogous partition. Thus the prisms C_(4r) □ K_2 have k=2r≥4 claws and are D by the earlier prism theorem. This infinite counterexample family follows from known prism results, not from a new classification here.

For the listed octagonal prism the centres are {0,7,11,12}={u_0,u_4,v_2,v_6}. Their closed neighbourhoods are respectively {0,8,9,10}, {7,13,14,15}, {1,3,5,11}, {2,4,6,12}, which partition 0,...,15. Its D outcome also has a direct proof. The four disjoint 4-cycles are (0,8,1,9), (2,10,4,12), (3,11,5,13), (6,14,7,15). Pair opposite vertices in each cycle:

{0,1}, {8,9}, {2,4}, {10,12}, {3,5}, {11,13}, {6,7}, {14,15}.

Every open neighbourhood contains one whole pair. When playing second, Dominator responds to Staller in the same pair; its other vertex is free unless already his, in which case he takes any free vertex. The invariant is that Staller never owns an entire pair and no pair with a Staller vertex has a free mate after Dominator's turn. A newly played Staller vertex therefore cannot complete a pair before the response. The same invariant holds if Dominator starts with any vertex and then uses these responses. Arbitrary extra Dominator moves cannot harm the invariant. If no free move remains, the board is full and every neighbourhood meets Dominator. Thus he wins from either starting position, with no search assumption. This D graph with k=4 refutes Theorem 1.7.

These provenance statements are distinct: no prior explicit correction naming Theorem 1.7 was found in the reported search; the octagonal prism's necessary properties were already known; the 912-graph finite classification is a separate computation. The remaining 14 non-S factor examples (12 D and 2 N) are established here computationally, without a claim that all their properties are new. Likewise, all Theorem 1.6 counterexamples other than Heawood are established by the computation here, not by the cited tdom=1 theorem.

## Proof and verification

The stored list `tools/geng_6_20.json` is the complete output of nauty 2.9.3 `geng -c -b -d3 -D3 n`, n=6,8,...,20. Its fixed-form JSON (keys sorted, no spaces) SHA-256 is `7fb5262939c8433b78175e5d9336786b9962ea5a429b11cc63e52f9492973225`. The recorded [list check](results/list_check.txt) regenerates it in order, checks connectedness, cubicity and bipartiteness, checks pairwise non-isomorphism via `labelg`, and compares canonical forms with `genbg -c -d3:3 -D3:3 m m`. The counts 1,1,2,5,13,38,149,703 agree with OEIS A006823; this is only a consistency check, since a missing graph and a duplicate could cancel. The [identity check](results/params_identity.txt) verifies that the 912 run inputs and `harness_out/params.json` equal this list in order; the SHA-256 of the newline-joined list is `b2d994c4b5c5be05711836fd57f3fa3ecd6ab1f14ecd4e841ac404d9a1d59432`.

The verifier decodes each graph, validates its structure, and evaluates both first-player choices independently. For each state it stores the full Dominator and Staller sets and whose turn it is. An open neighbourhood already hit by Dominator cannot be completed by Staller. If a live neighbourhood has no free vertices Staller has won; if every neighbourhood is hit Dominator has won. On Staller's turn, if a live neighbourhood has one free vertex she wins by taking it. On Dominator's turn that vertex must be taken: any other move leaves Staller a win, and cannot already complete a total dominating set because that neighbourhood is still unhit. If there are two distinct such vertices, one move cannot block both, so Staller wins. Otherwise all free moves are explored; existential choice for Dominator and universal choice on Staller's turn give the minimax recurrence. Every move reduces the number of free vertices, proving correctness by induction. A full board is terminal: if a neighbourhood is unhit, it belongs entirely to Staller. Cache entries match both full masks and turn; collisions replace entries and cannot produce false hits. The verifier uses 64-bit masks and validates inputs up to 62 vertices. The original search used 32-bit masks, adequate up to 20 but not in general; it is not included, and the claim rests on the verifier.

For tdom, a partition into at least two total dominating sets exists exactly when a two-colouring makes every open neighbourhood contain both colours: merge all but one part for the forward direction. Complementation allows fixing vertex zero's colour; all remaining masks are exhausted. Since the full vertex set is a total dominating set, failure means tdom=1. The verifier checks the two-character class/tdom claim for each listed graph; [output](results/verify.txt). The first character is D, N or S; the digit is min(tdom,2). Thus D2, N2 and S2 mean tdom≥2, not tdom=2. For example K_(3,3) has tdom=3 (three pairs, each with one vertex from each side), but is encoded D2. The input and certificate are `harness_out/params.json` and `harness_out/artifacts/claim/result.json`. The identity check also asserts equality of `harness_out/result.json`'s `target.claim.value` and the verified artifact's `value` (1824 characters; SHA-256 `a5eeed2ebd23afc2e4792ef73da052b5e374cb935cf47fe153d69aea85175165`). Both the factor and circulant checks now read that artifact's `value` directly, so their class labels are connected to `VERIFIED: PASS`, not just to the input list. `results/classes_6_20.json` records per-graph outcomes.

An independent whole-graph calculation and a split-game calculation agree on all 60 graphs through order 16. The factor check enumerates centre sets. These checks use exact integer operations. See `verifier/NOTES.txt` for further details and README for commands.

F. Galliot, S. Gravier and I. Sivignon, *Maker-Breaker is solved in polynomial time on hypergraphs of rank 3*, arXiv:2209.12819v4, give an earlier general decision method, explicitly applicable to total domination on cubic graphs. No new general decision algorithm is claimed here; the contribution is the concrete refutation and finite classification. The round-2 review independently recomputed the 23 factor examples and separate 14-vertex examples, not all 912 outcomes or the full-list hashes. Its evaluation of the full classification rests on the verifier and generation records. It found fixable provenance, data-linkage and wording gaps, addressed here. Its search found no prior explicit correction or publication of the full finite classification, but did identify the known prism example; not all reviews and theses were accessible. This is not an exhaustive literature claim. A third outside review found no gap: it recomputed the 23 factor examples (13 D, 2 N, 8 S) with a separate minimax without pruning, confirmed that the Heawood graph is S with tdom=1, and checked the C_(4r) □ K_2 partitions for r≤100. It did not recheck all 912 outcomes, the hashes or the verifier code, and its search found no prior correction or publication of this classification. No person has peer reviewed this work. Orders above 20 and general characterizations remain open here.
