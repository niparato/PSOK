# A counterexample to alpha-LR strategyproofness

Kanellopoulos, Voudouris and Zhang claim that alpha-LR is strategyproof for every alpha (journal Algorithm 5.1 and Theorem 5.1, [SIAM J. Discrete Math. 37 (2023), 779–799](https://doi.org/10.1137/22M149908X); [accepted manuscript](https://repository.essex.ac.uk/34339/1/Two_facility_location_on_a_line_path%20%283%29.pdf)). The same claim appears in [IJCAI 2022](https://doi.org/10.24963/ijcai.2022/49), Mechanism 3 and Theorem 6, and [arXiv:2109.04234v1](https://arxiv.org/abs/2109.04234), Mechanism 3 and Theorem 5.1. This is a published theorem, not an open question in the source.

The claim is false. On nodes 1,2,3 with types (1,0),(1,1),(1,0) and alpha 1, the outcome is (1,3). The middle agent can report (1,0), changing the outcome to (2,1) and reducing her true cost from 2 to 1. Two nodes have no counterexample, and the criterion in [SOLUTION.md](SOLUTION.md) rules out two agents on any span, so both three nodes and three agents are minimal. All types are valid in the journal model. The proof's asserted symmetry misses the asymmetric empty-approval rule.

The counterexample refutes Theorem 5.1, not the maximum-cost approximation bounds of Theorems 5.3 and 5.4, the lower bound of Theorem 5.5, or the tight approximation ratio 2. The supplementary fixed-position criterion proves that the balanced mechanism is strategyproof for every span under the segment-median implementation A, consistent with the original paper. The alternative median-agent implementation B fails on six nodes; see [SOLUTION.md](SOLUTION.md). The verifier checks the witness and searches only until its first counterexample; `alr_check.py` supplies the full finite counts. The certificate-producing run's gate passed 21/21, and two other implementations and the hand trace agree. This entry has not undergone human peer review. A public-record search as of 7 December 2026 found no matching counterexample or correction; it cannot rule out unexamined or unindexed records.

From this folder, run:

```text
py -3.12 verify.py --params params.json --artifacts target
py -3.12 alr_check.py 7
py -3.12 alr_criterion.py 7
py -3.12 balanced_b.py 7
py -3.12 lr_check.py 3
```

Outputs are in [results/](results/); the short paper is in [paper/](paper/).
