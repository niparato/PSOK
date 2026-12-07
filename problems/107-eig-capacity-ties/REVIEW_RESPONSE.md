claim: The printed EIG rule can exceed capacity and disagree with InnerChoice; an index-count repair is feasible and agrees with InnerChoice.

1. Scope: SOLUTION distinguishes the feasibility and output-identity counterexamples from Theorems 8, 9, 11 and 12 and does not claim to refute their costs.
2. Co-location: SOLUTION explicitly gives a feasible allocation and shows that distances are unchanged.
3. Repair: SOLUTION proves feasibility and InnerChoice equality for all real inputs, and gives the review's n=5 rerouting example with social-cost ratio 2 versus 1.
4. Journal: SOLUTION identifies the direct ScienceDirect reading recorded in the supplied note and distinguishes it from the outside review, which could not access the text.
5. Both agent-multiplicity and distinct-position readings fail; explicit examples are given.
6. EIG originated in the 2024 paper; equal capacities make placement immaterial and coincide with InnerGap, so the defect concerns the unequal-capacity case.

## Review round 2

The second review confirmed the counterexamples, the repair and its cost preservation, and recomputed the whole enumeration table. It asked to state which InnerChoice the repair equals.

1. InnerChoice: the repair equals InnerChoice as restated in Section 4.1 of the 2024 paper (larger capacity at x_k iff delta1 <= delta2, nearest assignment), which is the mechanism the paper compares with EIG. Walsh's original definition (IJCAI 2022, pp. 527-533, doi:10.24963/ijcai.2022/75; read in the proceedings PDF) uses the strict test x_{k+1}-x_k < x_{k+2}-x_{k+1} and allocates agents left to right up to the capacities, so it places the larger capacity on the other side when delta1 = delta2. SOLUTION.md, both READMEs and the paper now say so; Walsh's paper is cited.
2. Co-location: the statement that both place the larger capacity left is made under the 2024 restatement, and the enumeration's completion of the unspecified co-located assignment (fill the left facility first) is stated in the paper; no counterexample uses that case.
3. The first author's given name in the bibliography is corrected to Gennaro.

## Review round 3

The third review confirmed the counterexamples, the repair, its capacity guarantee for all real reports, and the round-2 distinction between Walsh's definition and the 2024 restatement. Its one remaining point: the README's output-equality sentence lacked the condition that SOLUTION.md states. Both READMEs now say that the outputs coincide when the repaired rule and the restated InnerChoice use the same midpoint and co-location assignment conventions.
