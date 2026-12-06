# Maker–Breaker total domination on cubic bipartite graphs

## Answer and scope

Forcan and Mikalački's published Theorem 1.6, *Maker-Breaker total domination game on cubic graphs*, DMTCS 24:1 (2022), #20, [arXiv:2010.03448v4](https://arxiv.org/abs/2010.03448v4), asserts that every cubic bipartite graph is D. It is false. Of the connected graphs on 14, 16, 18 and 20 vertices respectively, 8/13, 17/38, 120/149 and 595/703 are not D. The proof and full D/N/S counts are in [SOLUTION.md](SOLUTION.md) and the [paper](paper/main.pdf).

Dominator wins by meeting every open neighbourhood; Staller wins by owning an entire open neighbourhood. D means Dominator wins from either starting position, S means Staller wins from either, and N means the first player wins. S is not merely a win in the Staller-start game. The two-character outputs have digit min(tdom,2), where tdom is the maximum number of parts in a partition into total dominating sets. Thus D2, N2 and S2 mean tdom at least 2, not exactly 2: K_(3,3) has tdom=3 but is encoded D2.

Theorem 1.6's proof is in Section 2, p.23 of the published version and v4, not Section 4. The printed v_(i+i) is read as a typo for v_(i+1). With that reading it treats only the circulant family u_i adjacent to v_i,v_(i+1),v_(i+2), and does not justify the reduction from arbitrary cubic bipartite graphs. The tested instances, with bipartition size 3 through 10, are all D.

The Heawood graph was already known not to be D from Gledel–Henning–Iršič–Klavžar, *Maker-Breaker total domination game*, [arXiv:1902.00204v1](https://arxiv.org/abs/1902.00204v1), Theorem 3.1 (Theorem 3.3 in the authors' [4 September 2019 revision](https://users.fmf.uni-lj.si/klavzar/preprints/MB-total-game-revised.pdf); journal numbering unchecked). It is S and the only graph here with tdom=1. Every other Theorem 1.6 counterexample in our finite classification has tdom at least 2, outside that earlier theorem.

## Claw-factors and prior prism results

Theorem 1.7 of the same target paper says that a connected cubic graph with a claw-factor of k≥3 claws is S. At order 16, 23 of the 38 graphs have such a factor, with k=4: 13 D, 2 N and 8 S. Thus all 23 make the two theorem statements incompatible, but only 15 refute Theorem 1.7, 10 refute Theorem 1.6, and the 2 N graphs refute both. Theorem 1.7's proof is in Section 2, pp.24–25; its k≥4 argument assumes links between corresponding leaves of consecutive claws that need not exist.

A claw-factor is a spanning subgraph of disjoint claws, with n=4k. In a cubic graph this is equivalent to a partition by the closed neighbourhoods of centres, taking the three edges at each centre. The induced closed-neighbourhood subgraphs need not be claws in a general cubic graph; in bipartite graphs there are no leaf-to-leaf edges. If the numbers of centres on the two sides are a,b, the side sizes are a+3b and 3a+b. Cubicity makes these equal, so a=b, k=2a and n=8a. Only order 16 in the range 6–20 can have k≥3.

The listed graph `O????B_sDOI_I_DO@W?M?` is the octagonal prism C_8 □ K_2. Its D outcome is already implied by Gledel et al., v1 Theorem 4.3: P_(2a) □ C_m is D for a≥1,m≥3 (take a=1,m=8). The 4 September 2019 revision also numbers this 4.3; the journal numbering is unchecked. This is separate from the Heawood result. The target paper itself credits the prism result in Claim 2.8, which also conflicts with Theorem 1.7 on this example.

For prior work on efficient domination in prisms see M. Knor and P. Potočnik, *Efficient domination in cubic vertex-transitive graphs*, European Journal of Combinatorics 33 (2012), 1755–1764, [doi:10.1016/j.ejc.2012.04.007](https://doi.org/10.1016/j.ejc.2012.04.007), Lemma 2.1. We have not checked the full statement of that lemma, so we verify the property we need directly: on C_(4r) □ K_2, centres u_(4j),v_(4j+2), 0≤j<r, partition all vertices by their closed neighbourhoods. Hence for r≥2 these D prisms have k=2r≥4 claws. This infinite counterexample family follows from known prism results, not from a new classification here. SOLUTION.md gives the octagonal prism's explicit row labelling, centres {0,7,11,12}, and a search-free D proof by pairing opposite vertices of four disjoint 4-cycles.

Distinguish three questions: the reported search found no prior explicit correction naming the theorems; the octagonal prism's necessary properties were already known; the 912-graph finite classification is a separate computation. The remaining 14 Theorem 1.7 counterexamples (12 D and 2 N), and the non-Heawood Theorem 1.6 counterexamples, are established here computationally, without asserting that all their properties are new. The earlier general rank-3 polynomial-time method of Galliot, Gravier and Sivignon, [arXiv:2209.12819v4](https://arxiv.org/abs/2209.12819v4), already applies to cubic graphs. No new general decision method is claimed.

## Reproduction and review scope

Run from this directory with Python 3.12, a C++17 compiler and NetworkX:

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params harness_out/params.json --artifacts harness_out/artifacts/claim
py -3.12 tools/params_identity.py
py -3.12 tools/claw_factor_check.py
```

The [identity check](results/params_identity.txt) asserts both input-list identity and equality of the run's `target.claim.value` with the verified artifact's `value`. Both factor and circulant checks read `harness_out/artifacts/claim/result.json` directly. On Linux with nauty's `labelg` (or `nauty-labelg`), run:

```text
python3 tools/circulant_check.py tools/geng_6_20.json harness_out/artifacts/claim/result.json
```

See the Japanese README for further generation checks. The round-2 review independently recomputed the 23 factor examples and separate 14-vertex examples, not all 912 outcomes or the full-list hashes. Its assessment of the full classification rests on the verifier and generation records. The fixable provenance, linkage and wording gaps it identified are addressed here. Its literature search did not cover every review and thesis. A third outside review found no gap. It recomputed the 23 factor examples (13 D, 2 N, 8 S) with a separate minimax without pruning, confirmed that the Heawood graph is S with tdom=1, and checked the C_(4r) □ K_2 partitions for r≤100; it did not recheck all 912 outcomes, the hashes or the verifier code, and its literature search found no prior correction or publication of this classification. The finite classification stops at 20 vertices; no general characterization is proved, and the work has not been peer reviewed by a person.
