# Review response

claim: For greedy two-choice linear probing, the infimum of admissible joint exponents lies in [1/10, 2/3] in the source paper's asymptotic regime.

- Correct query implementation: the original fixed-chosen-hash ordering cannot simply be combined with the paper's ambiguity convention at query time. The solution adds the counterexample and a single-scan insertion that maintains effective-hash order.
- Transfer of the bounds: the new comparison establishes common occupancy and run key sets, domination of effective-hash query scans by ideal scans, order-invariance of the original-hash displacement potential, and agreement in unambiguous runs. The upper and lower exponents therefore remain as stated under the specified implementation.
- Scope and previous work: the solution distinguishes the source theorem's upper bounds from exact power laws and leaves the exact exponent and its comparison to 1/2 open.
- Verification at that stage: the recorded run was stopped after 30 minutes without completion. It was not a successful verification; the new completed run supersedes that record. Its small ordered-state test concerns fixed chosen hashes and does not test the ambiguity correction.