<div align="center">

# PSOK

### Problem Solved Over a Kebab

[![Rust](https://img.shields.io/badge/Rust-solvers-000000?style=flat&logo=rust&logoColor=white)](#reproducing)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat&logo=python&logoColor=white)](#reproducing)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat)](LICENSE)



[日本語](README.md)

---

</div>

> [!NOTE]
> The results and paper drafts here were produced with AI assistance and checked by AI systems only. They have not been peer reviewed by people. If you find an error, please open an issue.

## Overview

Questions stated as open, or as conjectures, in papers, articles and newsgroup posts (mostly papers from 2025–2026), chosen so that they can be settled by exact computation or a short proof. The topics are game solving and search algorithms, game theory, backgammon, combinatorial games, pursuit games on graphs, fair division and voting, enumeration, reinforcement learning and optimizers for machine learning, and efficient computation (fewer multiplications). Every result comes with the section of the source, a program that reproduces it, and the known values used as controls. The per-problem pages are in Japanese; the table below summarises them.

## Results

| No. | Question | Source | Answer |
|---|---|---|---|
| [001](problems/001-unbounded-expectiminimax/) | Is Unbounded Expectiminimax with completion complete? | arXiv:2611.24486 | The printed rule fails. Waiting for all outcomes at chance nodes and using `best_action` at the resolved root gives completeness on finite DAGs with terminal payoffs in {−1, 0, 1}, positive outcome probabilities and exact arithmetic (proof) |
| [002](problems/002-hex-lambda-5/) | λ(5): the shortest winning chain the first player can force on 5×5 Hex | Campbell 2004, arXiv:2607.28138 | λ(5) = 6; Theorem A of the paper (λ(5) = 7) and Campbell's conjecture are false |
| [003](problems/003-hex-strip-height-5/) | δ(5×∞): first-player moves needed on the height-5 Hex strip | arXiv:2607.28138 | δ(5×∞) = 6 |
| [004](problems/004-petersen-degree-game/) | Is the 1-degree game on the Petersen graph a Maker win? | arXiv:2608.11007 | Yes, as conjectured; decided at Maker's 6th move |
| [005](problems/005-sneaky-active-cops/) | Sneaky-active cop number of products of cycles | arXiv:2603.13192 | For two cycles of lengths at least 3, if either length is odd, 2 cops are needed when the lengths are coprime and 3 otherwise. If both are even, 4 cops are needed for gcd 2 or 4 and 6 otherwise |
| [006](problems/006-firefighting-binary-trees/) | Firefighter number of the complete binary trees B5, B6 (3 or 4 in the paper) | arXiv:2505.11082 | Depths 5–7 need 4 firefighters, 8–9 need 5, 10–11 need 6, 12–13 need 7, and 15 needs 8. Depths 14 and 16 need 7 or 8 and 8 or 9, respectively, but the pair (7, 9) is impossible |
| [007](problems/007-stotting-connectivity/) | Is there a natural Maker-win game that stotting Maker loses? | arXiv:2605.29851 | Yes: the connectivity game on every graph made of exactly two edge-disjoint spanning trees is a stotting Breaker win (proof) |
| [008](problems/008-snooker-domination/) | Snooker domination game, Conjecture 24 and Problem 29 | arXiv:2504.03448 | Conjecture 24 is false (the 2×7 ladder is a first-player win); Problem 29: always a first-player win for m ≥ 6 (proof) |
| [009](problems/009-truncated-product-t6/) | R(T6): fewest multiplications for f·g mod x⁶ over GF(2) (13 or 14 in the paper) | arXiv:2603.07280 | 14 (a lemma, 136 normalised SAT instances, DRAT-checked) |
| [010](problems/010-hex-delta-6/) | δ(6): first-player moves needed to win on 6×6 Hex (conjectured 9) | Campbell 2004, arXiv:2607.28138 | δ(6) = 10; the conjecture δ(6) = 9 is false |
| [011](problems/011-temporal-ef1-chores/) | Three agents, chores in a fixed order: fewest chores for TEF1 nonexistence and for unbounded optimal factors | arXiv:2611.25892 | 9 in both cases; with at most 8 chores a TEF1 allocation always exists (exact SMT over the reals) |
| [012](problems/012-nash-core-utility/) | Are voter utilities the same in every fractional Nash core solution? (conjecture) | arXiv:2609.00486 | Yes (proof) |
| [013](problems/013-backgammon-parking-motzkin/) | Backgammon parking: can the number of preference lists with outcome 1 2 ⋯ k n ⋯ (k+1) be written with Motzkin numbers? (Question 5.2) | arXiv:2611.29890 | Yes: Σ_j c(k−1, j) T(n−j, k−j), an integer combination of M_{n−k+1}, …, M_{n+k} (proof) |
| [014](problems/014-backgammon-most-plays/) | Backgammon: is 2,226 (Zare) the most distinct legal plays for one roll? (2002 conjecture) | rec.games.backgammon 2002, RGB archive #867 | The overall maximum is 2,226. Over positions reachable from the standard opening, the maxima for doubles 1-1 through 6-6 are 2,226, 2,138, 2,052, 1,965, 1,869 and 1,761, respectively |
| [015](problems/015-penney-rotation-order/) | Penney's game for permutations: is min_A P(T_R(A) < T_A) − 1/2 of order 1/k? (Question 7.2) | arXiv:2611.28063 | The minimum rotation advantage is 1/(4(k+1)) + O(1/k²), so multiplying it by k gives a limit of 1/4 (proof) |
| [016](problems/016-nontransitive-dice-cycles/) | n-sided dice with faces in [n]: is n = 6 the largest n whose longest cycle with uniform minimal advantage has length exactly n? (Conjecture 1) | arXiv:2610.40321 | Yes: for every n ≥ 7 there is a longer cycle (an explicit family of length 3⌊n/2⌋ plus the paper's cycles; proof) |
| [017](problems/017-policy-iteration-27/) | Is there a 3-state, 3-action MDP on which policy iteration can visit all 27 policies (first step towards Hamiltonian PI paths with k ≥ 3 actions)? | arXiv:2211.15602 | Yes: an explicit MDP on which single-switch PI visits all 27 policies (search and exact check) |
| [018](problems/018-preference-graph-4-cycle/) | Does every strongly connected two-player preference graph contain a 4-cycle (Conjecture 4.11)? | arXiv:2502.03546 | No: a 4×5 game is a counterexample. Counterexamples exist exactly when the smaller strategy set has 3 strategies and the larger at least 8, 4 and at least 5, or at least 5, with or without ties (SAT and proof) |
| [019](problems/019-signsgd-affine-variance/) | Are there more counterexamples where SignSGD diverges with the affine-variance constant D1 in (n, 2n²) (Remark 5)? | arXiv:2608.16760 | Yes: almost-sure divergence is possible in one dimension for n ≥ 3 and D1 > n²/p, where p = ⌈n/2⌉ − 1, and in two dimensions for even n ≥ 4 and D1 > 2n. At the one-dimensional boundary D1 = n²/p, the probability that the mean gradient magnitude tends to infinity is zero if D0 = 0, but for every D0 > 0 there is an example where it tends to infinity almost surely |
| [020](problems/020-greedy-fictitious-play-rps/) | In greedy fictitious play on Rock-Paper-Scissors with memory tie-breaking (pick a best response different from the previous one), are the step sizes 2/3, 1/2, 1/3, ... with 1/T convergence (conjecture in Section 5)? | arXiv:2606.12149 | The greedy step sizes are η₁ = 2/3 and η_t = 1/t for t ≥ 2, with duality gap 2/(3T) after T rounds. The constrained version agrees through round T under the same tie-breaking rule when 0 < δ ≤ min{2/3, 1/T} |
| [021](problems/021-beggar-my-neighbour-collisions/) | Beggar-My-Neighbour: explicit examples of merging trajectories that terminate (collisions) and of loops entered through a single transient history (Section 13)? | arXiv:2602.23406 | Yes: two colliding deals in the standard (52, 4) game, a collision in every (4m, 1) setting (proof), and a (12, 1) loop reached by exactly one deal (exhaustive check) |
| [022](problems/022-equilibrium-second-labeling/) | Dual cyclic d×n games: for n ≥ d ≥ 6, is μ, up to symmetry, the unique labeling with the second-largest number of equilibria (secondary conjecture, Section 5.4)? | arXiv:2609.24878 | No: at 6×6, μ and ν are inequivalent and tie for second with a score of 60 (59 ordinary equilibria). At 2×4, maximizing labelings are not unique even up to rotations and reflections on both sides, contradicting the uniqueness claim in Conjecture 1 |
| [023](problems/023-hex-lambda-6/) | λ(6): shortest winning chain the first player can force on 6×6 Hex (conjectured 9) | Campbell 2004 Conj. 19, arXiv:2607.28138 | λ(6) = 8; the conjecture λ(6) = 9 is false |
| [024](problems/024-opaque-triangle/) | How long must an opaque set for a unit equilateral triangle be? | Izumi, arXiv:1509.03846 | The lower bound rises from 3/2 + 5×10⁻¹³ to 3/2 + 1/5060 and holds for measurable barriers (proof) |
| [025](problems/025-strong-edge-coloring/) | What girth guarantees a strong edge coloring with 5 colors for planar graphs of maximum degree at most 3? | DeOrsey et al., Theorem 8(2) | Girth at least 28 suffices, improving the previous threshold of 30 (proof) |
| [026](problems/026-prophet-secretary/) | What fraction of the prophet’s expected reward can an online rule guarantee on every instance? | arXiv:2304.04024, Shmalo 2026 | Less than 0.722635487238961 (a finite prophet secretary instance with 128 distinct intermediate rewards) |
| [027](problems/027-list-update/) | How large must the randomized competitive ratio be for list update on 5 items under the partial cost model? | Ambühl 2002, Section 2.5 | At least 3/2 + 16/5751 (all 120 initial permutations checked, with the lower bound proved by repeating the phase) |
| [028](problems/028-heilbronn-disk/) | For 17 points in a disk of area 1, how large can the smallest triangle area be? | Lystad v1.2, Stead’s published configurations | A 17-point configuration attains 0.016997071658583579724…, up from about 0.01696954567 for the transformed earlier coordinates (all 680 triples checked) |
| [029](problems/029-random-edge-matching/) | What fraction of a maximum matching can be found online in an unweighted bipartite graph whose edges arrive in uniformly random order? | arXiv:2611.13571 | At least 0.56146804856… in expectation if arrival times are observed or the number of edges is known |
| [030](problems/030-square-packing/) | How small a square can hold 4,829 unit squares? | Karimi, Zenodo 24519059 | The upper bound drops from 69.88243528 to below 69.87930796051681 (explicit packing, all pairs checked) |
| [031](problems/031-two-distance-coloring/) | What maximum average degree guarantees that the square of a graph of maximum degree at most 4 is 6-list-colorable? | Cranston–Erman–Škrekovski, Lemma 2.2 | Maximum average degree at most 42/17 suffices, improving the previous condition of strictly less than 22/9 (proof) |
| [032](problems/032-line-matching/) | How large must the randomized competitive ratio be for online matching on the line in the worst case over server placements? | Peserico–Scquizzato 2023, Theorem 2.3 | At least (2/5)√log₂(n+1) for every n ≥ 1, with an asymptotic lower-bound coefficient greater than 0.6236 |
| [033](problems/033-acyclic-edge-coloring/) | For graphs of maximum average degree at most 7/2, how large must the maximum degree Δ be to guarantee an acyclic edge coloring with Δ colors? | Basavaraju et al., Theorem 17 and Lemma 24, Cohen–Havet–Müller, Theorem 1.5 | Δ ≥ 14 suffices. The earlier formula gives Δ ≥ 80 for maximum average degree strictly less than 7/2 (proof) |
| [034](problems/034-disk-covering/) | What radius is needed to cover the unit disk with 57 or 45 congruent disks? | MinMax Arena, inequality (1) from the earlier 100-disk proof | For 57 disks, r ≤ 0.155328568064343211212451. For 45 disks, 0.171120001 ≤ r ≤ 0.175675624315663134838443 (explicit coverings and an area bound) |
| [035](problems/035-odd-coloring/) | What maximum average degree guarantees an odd 4-coloring for graphs with no induced 5-cycle? | Wang–Yang, Theorem 1.5 | The sufficient bound rises from 22/9 to 32/13, with equality allowed in both cases (proof) |
| [036](problems/036-slab-escape-path/) | How long must a path be to reach the boundary of a unit-thickness slab in three dimensions, regardless of starting position or orientation? | Ghomi 2018, proof of Theorem 1.1 | The lower bound rises from 3.7670429787… to strictly above 3.8031044 (proof and interval arithmetic) |
| [037](problems/037-envy-free-cake-4/) | How many physical cuts and queries suffice in the worst case to divide an entire cake envy-free among four agents? | Amanatidis et al., published version, p. 92, Theorem 1 | At most 33 physical cuts and 151 queries (54 Cut and 97 Eval), compared with 38 cuts and 171 queries for the previous protocol (proof) |
| [038](problems/038-facility-location-circle-5/) | What approximation ratio for total distance can a strategyproof-in-expectation mechanism achieve for one facility and five agents on a circle? | Farjoun–Meir, arXiv:2510.17435, Theorem 4 | An explicit mechanism improves the upper bound from 7−4√2 to 1.245834317867…, and every strategyproof-in-expectation mechanism has ratio at least 27/26 (proof) |
| [039](problems/039-graph-parity-network/) | perpane graphs versus perfect cancellation graphs | arXiv:2509.10070 | A 10-vertex counterexample has 21 edges and a perfect 30-gate network, but no perfect cancellation ordering. |
| [040](problems/040-reciprocal-quantization/) | optimal quantizers for reciprocal support | arXiv:2507.07923 | For every n at least 2001, the proposed unconstrained set is uniquely optimal; projection gives the constrained optima. |
| [041](problems/041-two-cnf-encoding/) | compact encodings of 2-CNF formulas | arXiv:2603.27774 | Every 2-CNF has an encoding with at most (1/4+o(1)) n^2/log_2 n clauses. |
| [042](problems/042-octonion-real-subrank/) | real subrank of octonion multiplication | arXiv:2503.17273 | The real subrank of the 8 by 8 by 8 octonion multiplication tensor is exactly 3. |
| [043](problems/043-limit-cycle-alternation/) | alternation of stable cycles | arXiv:2602.11315 | A rational 4 by 3 game has a stable simple 7-cycle with two consecutive row switches. |
| [044](problems/044-greedy-packet-forwarding/) | constant competitiveness of Greedy packet forwarding | arXiv:2603.06039 | Greedy has asymptotic competitive ratio at least (n+1)/2 on a line with n(n+1)/2 forwarding routers, regardless of tie breaking. |
| [045](problems/045-parking-permit/) | Is the randomized parking-permit lower bound tight? | Coester and Turoczy 2026, arXiv:2607.08262v1, Section 1.1 | Yes; the optimal ratio is $S_K$. |
| [046](problems/046-cnot-swap-6d-4/) | Is $6d-4$ the minimum CNOT count for a distance-$d$ transposition? | Lizzio Bosco et al. 2026, arXiv:2610.37045v1, Section 3 | Yes, on every coupling graph for $d>1$. |
| [047](problems/047-quantization-natural-numbers/) | Must optimal quantizers begin with $1,\ldots,n-3$? | Gomez et al. 2023, arXiv:2305.02372v1, Conjecture 1.5 | Yes, for every specified weight permutation. |
| [048](problems/048-conditional-quantization/) | Which proposed conditional quantizers are optimal? | Gonzalez et al. 2025, Mathematics 13(11), 1717, doi:10.3390/math13111717, Section 5 | Exactly $4\le n\le7$; the unique optimum is also determined for $n\ge8$. |
| [049](problems/049-best-arm-retention/) | Is $r$-BAR regret complexity of the conjectured order? | Chen, He and Zhang 2025, arXiv:2504.11866v1, Section 4.3, Conjecture 17 | No; a family with $m=n-1$ disproves the uniform upper bound. |
| [050](problems/050-random-chomp/) | Is the first-player win probability in random Chomp less than $1/2$? | Devlin and Trifonova 2024, arXiv:2401.16670v1, Section 1, Conjecture 1 | Yes; the gap is between $1/[n(n-1)]$ and $1/(2n)$. |
| [051](problems/051-growing-tree-matching/) | Can weighted growing-tree matching beat one half? | arXiv:2410.21727 | A randomized algorithm achieves 9917/19800. |
| [052](problems/052-realizable-young-tableaux/) | Does every non-realizable tableau have the conjectured obstruction? | arXiv:2302.09194 | No: an 8 by 10 tableau is a counterexample. |
| [053](problems/053-dueling-bandits/) | Can the conjectured gap-weighted strong-regret bound be attained? | arXiv:2606.01799 | Yes, for a known horizon and the stated Condorcet assumptions. |
| [054](problems/054-online-bipartite-coloring/) | Does the RandomizedLST color bound hold? | arXiv:2511.16100 | Yes: expected colors are at most 1.027 log₂ n + 21. |
| [055](problems/055-maker-breaker-ramsey/) | Does the Ramsey arrow imply a Maker win? | arXiv:2609.02588 | No: b=2, G=4K₁,₄ and H=2P₃ give a counterexample. |
| [056](problems/056-nonadaptive-matroid-prophet/) | Is the approximately 2.179 ratio tight for general truncated partition matroids? | arXiv:2607.02766 | Yes; caps at least three admit the smaller ratio 50/23. |
| [057](problems/057-kl-regularized-bandits/) | kl regularized bandits | arXiv:2603.02155 | Expected regret is at most $\eta K(19+26\log_2 T)$ in the stated range; the exact minimax regret remains open. |
| [058](problems/058-domination-game-beta4/) | domination game beta4 | arXiv:2606.04824 | We obtain $36\le\beta(4)\le40$ and $67\le\beta(5)\le74$; the exact values remain open. |
| [059](problems/059-hazard-free-formulas/) | hazard free formulas | arXiv:2411.09026 | Every function has a hazard-free formula of size $o(3^n)$; the $2^{n+o(n)}$ question remains open. |
| [060](problems/060-border-comon/) | border comon | arXiv:2411.05721 | The conjecture holds for $d\ge3$ and $n\le d+5$; the general case remains open. |
| [061](problems/061-bounded-occurrence-kcnf/) | bounded occurrence kcnf | arXiv:2405.16149 | At width four the common minima are 77, 81, 85, 89 at $q=13,12,11,10$; other cases remain open. |
| [062](problems/062-quantized-inner-product/) | quantized inner product | arXiv:2610.24890 | The conjectured coefficient $\pi/4$ holds for specified restricted readers; the unrestricted conjecture remains open. |
| [063](problems/063-periodic-vector-quantizer/) | Least normalized entropy of shift-periodic quantizers with uniform ball error | arXiv:2305.06788 | Partial: greater than $-1.533$ bits (plane) and $-2.060$ bits (space) at every covolume, improving the paper's bounds; optimality of the hexagonal and FCC lattices stays open |
| [064](problems/064-wythoff-3d/) | Do the P-positions of 3-dimensional Wythoff Nim grow in a fixed direction (Conjecture 1)? | arXiv:2412.08399 | The paper's Theorem 1 is false ($(26,51,74)$ moves to the P-position $(27,50,73)$); adjacent gaps are bounded in $[3/2,280/117]$ without assuming convergence; Conjecture 1 stays open |
| [065](problems/065-langton-highway-50/) | Is there a finite-support periodic highway of period 50 for Langton's ant? | Jillhewar 2026, Research Square doi:10.21203/rs.3.rs-10516269/v1, Theorem 10.1 | No; a nonstandard highway needs period at least 52 |
| [066](problems/066-ter-lattice-3x3x3/) | Nim-value of the removing game TER on the 3x3x3 lattice | arXiv:2505.08655 | 1, as the authors expected |
| [067](problems/067-clear-mastermind-7-3/) | Do 4 guesses always suffice in Clear Mastermind with 7 letters and 3 positions? | arXiv:2209.13147 | $F(7,3)=4$; three guesses do not suffice |
| [068](problems/068-clear-mastermind-11-4/) | Do 5 guesses always suffice in Clear Mastermind with 11 letters and 4 positions? | arXiv:2209.13147 | $F(11,4)=5$, hence $F(9,4)=F(10,4)=5$ |
| [069](problems/069-ef1-exchanges-4-2/) | Worst-case number of exchanges to reach EF1 with 4 agents holding 2 goods each, $f(4,2)$ | arXiv:2412.19264 | $f(4,2)=3$, raising the paper's lower bound from 2 to 3 |
| [070](problems/070-poly-eval-char-2/) | In characteristic 2, can polynomial evaluation with rational preprocessing use $\lfloor n/2\rfloor+1$ multiplications? | arXiv:2609.06022 | Yes in the sense of rational preprocessing, for every degree $n$ with one fixed circuit (polynomial preprocessing on all inputs for even $n$, rational on a dense open set for odd $n$) |
| [071](problems/071-scale-free-auction/) | Revenue fraction a scale-free auction can guarantee for two regular bidders | arXiv:2608.02479 | Partial: a mechanism guaranteeing $0.53045$, improving the paper's lower bound $0.524829\ldots$; the exact value stays open |
| [072](problems/072-ef1-exchanges-3-2/) | Worst-case number of exchanges to reach EF1 with 3 agents holding 2 goods each, $f(3,2)$ | arXiv:2412.19264 | $f(3,2)=2$ |

Numbers follow the order of publication; only questions that were solved or refuted by a counterexample are listed (partial results for small cases are left out).

## Verification

- Every solver first reproduces values proved in the source paper.
- Each answer is recomputed by a second program that shares no code with the first (usually a different language or design).
- Solvers that prune or use symmetry are rerun with those features switched off.

Answers settled by proof have the proof on their page.

## Reproducing

Rust (cargo) and Python 3 are needed. Run the commands in the "再現" section of a page from that page's folder, after `cargo build --release` for Rust programs.

```bash
git clone https://github.com/niparato/PSOK.git
cd PSOK/problems/008-snooker-domination
cargo build --release
sh controls.sh
```

## License

MIT License ([LICENSE](LICENSE)).
