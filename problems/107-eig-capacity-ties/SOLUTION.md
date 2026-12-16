# The printed Extended InnerGap rule can exceed capacity

## Source and statement

G. Auricchio, Z. Wang and J. Zhang, “Facility Location Problems with Capacity Constraints: Two Facilities and Beyond,” IJCAI 2024, 2651–2659, [doi:10.24963/ijcai.2024/293](https://doi.org/10.24963/ijcai.2024/293), [arXiv:2404.13566v1](https://arxiv.org/abs/2404.13566), Section 2, Mechanism 3, Table 2, Theorems 8–9 and Section 4.1. The problem here is not an open question posed by the authors: it tests printed claims about their mechanism. The framework requires each agent to be assigned once, facility loads to respect the permuted capacities, total capacity at least n, and floor(n/2) ≤ c1,c2 ≤ n−1.

> Mechanism 3 (Extended InnerGap Mechanism). Let c̄ := max{c1, c2} and let x⃗ ∈ Rⁿ be the vector containing the agents’ report ordered from left to right. Let us fix y1 = x_{n−c̄}, y2 = x_{c̄+1}, and z = (y1+y2)/2, let n1 be the number of agents in [y1, z] ∩ {xi}_{i∈[n]} and n2 be the number of agents in (z, y2] ∩ {xi}_{i∈[n]}. Finally, the output of the EIG over x⃗ is (i) to place the facility with the largest capacity at y1 and the other at y2 if n1 ≥ n2; or (ii) to place the facility with the lowest capacity at y1 and the other at y2 if n2 > n1. In both cases, every agent is assigned to the facility closer to its report.

Table 2 says: “The EIG (Exended InnerGap) Mechanism is the only mechanism capable of working under no further restriction.” Section 4.1 says “for every x in R^n, the output of EIG and IC are the same” in the InnerChoice setting.

The journal version is G. Auricchio, Z. Wang and J. Zhang, “On the design of truthful mechanisms for the capacitated facility location problem with two and more facilities,” *Artificial Intelligence* 348 (2025), 104390, [doi:10.1016/j.artint.2025.104390](https://doi.org/10.1016/j.artint.2025.104390). Its open-access text was read on ScienceDirect on 2026-12-07: its framework (floor(n/2) ≤ c2, c1 ≤ n−1) and Mechanism 3 are word for word the same, including the counts n1, n2, the two placement cases and the nearest-facility assignment. The earlier mechanisms are discussed in its Section 4.2.

## Counterexamples and scope

For n=5, capacities (3,2), and sorted reports (0,0,1,1,2), c̄=3, y1=x2=0, y2=x4=1, z=1/2. Counting agents with multiplicity gives n1=n2=2; counting distinct positions gives n1=n2=1. Both readings put capacity 3 at 0 and 2 at 1. The three agents at 1,1,2 are strictly nearer 1, giving loads (2,3), so the right capacity is exceeded. There are no midpoint ties. InnerChoice instead places capacity 3 at 1, so the claimed output identity also fails. Its gap comparison is (δ1,δ2)=(1,0).

For n=8, capacities (5,4), reports (0,0,0,1,1,1,2,2), the counts are (3,3) and loads (3,5); total capacity is strictly greater than n. For n=7, capacities (4,3), reports (0,0,0,1,1,2,2), counts are (3,2) and loads (3,4): changing only the equal-count branch cannot fix the rule. For the distinct-position reading n=3, capacities (1,2), reports (0,1,1) already fails.

These examples refute unrestricted capacity feasibility (Table 2 and Section 4) and the Section 4.1 EIG=IC output identity. They do not disprove the cost statements or numerical ratios of Theorems 8, 9, 11 and 12. A distance ratio for an infeasible output is not itself a guarantee by a feasible mechanism. EIG first appears in the 2024 paper; the counterexamples concern its new unequal-capacity case. Equal capacities make the capacity placement immaterial and EIG agrees with InnerGap.

## Minimality over all real reports

Count agents with multiplicity, assign an agent exactly at the midpoint z to the left facility (as the repair below does, matching the closed interval [y1,z] of n1), and let co-located facilities use any feasible allocation. Write c̄ ≥ c for the two capacities. Then no instance with n ≤ 4 exceeds a capacity, for any real reports, so n=5 above is the smallest violation.

Proof. If y1=y2 the allocation is feasible by convention. Otherwise y1<z<y2. Let L=#{i: x_i ≤ z}, the left load, and R=n−L. Every i ≥ c̄+1 has x_i ≥ y2 > z, so L ≤ c̄; every i ≤ n−c̄ has x_i ≤ y1 < z, so R ≤ c̄. Hence if c=c̄ both loads fit whichever side receives which capacity. If c̄=n−1, then y1=x_1 and y2=x_n, so n1=L and n2=R exactly: the larger capacity goes to the side with more agents, and the other side receives min(L,R) ≤ floor(n/2) ≤ c agents. A violation therefore needs floor(n/2) ≤ c < c̄ ≤ n−2, which has no solution for n ≤ 4; for n=1 no capacity pair satisfies the framework. The n=5 example has no agent at its midpoint, so it violates capacity under every midpoint rule.

The midpoint convention matters. For capacities (2,1) and reports (0,1,2), EIG has counts (2,1) and places capacity 2 at 0 and capacity 1 at 2, and the agent at the midpoint 1 is equidistant. Assigning it left gives loads (2,1); sending it right gives load 2 at the capacity-1 facility. Under that right convention three agents are the minimum: for n=2 the capacities must be (1,1), and the bounds L ≤ c̄ and R ≤ c̄ above hold for either midpoint rule, because every i ≤ n−c̄ has x_i < z and every i ≥ c̄+1 has x_i > z. For the distinct-position reading the same argument covers n=2, where the capacities must be (1,1), and the n=3 example has no agent at its midpoint, so 3 is the smallest violation over all real reports for that reading.

## Repair and proof

Use one-based sorted indices, q=n−c̄−1, and replace the printed counts by n1′=#{i ≥ n−c̄: x_i ≤ z}, n2′=#{i ≤ c̄+1: x_i > z}; keep the same comparison, locations and nearest assignment, with midpoint ties assigned left. This is a change of rule, not merely a choice of interpretation.

If y1<y2, let L=#{i:x_i≤z} and R=n−L. The first q indices lie at or left of y1, and the last q indices at or right of y2. Thus n1′=L−q, n2′=R−q, so the larger capacity is assigned to the more heavily loaded side. Since x_{n−c̄}≤z<x_{c̄+1}, both L and R are at most c̄. Their minimum is at most floor(n/2), hence at most the smaller capacity. Both loads are feasible. If y1=y2, choose any feasible allocation, for example fill the left facility up to its capacity and put the rest on the right. Total capacity is at least n, and all agents have the same distance to both facilities, so costs are unaffected.

For n=2k+1 and capacities (k+1,k), L≥R iff L≥k+1 iff x_{k+1}≤z, equivalently δ1≤δ2. Thus the repaired placement is that of InnerChoice as restated in Section 4.1 of the 2024 paper (larger capacity at x_k iff δ1≤δ2, then nearest assignment), and the repaired outputs equal that restatement's outputs when both use the same midpoint and co-location conventions. For co-located facilities both gaps are zero and, under that restatement, both place the larger capacity left. Walsh's original definition (T. Walsh, "Strategy Proof Mechanisms for Facility Location with Capacity Limits", IJCAI 2022, pp. 527–533, doi:10.24963/ijcai.2022/75) uses the strict test x_{k+1}−x_k < x_{k+2}−x_{k+1} and allocates agents left to right up to the capacities; when δ1=δ2 it places the larger capacity on the other side. The identity is therefore claimed only for the 2024 restatement, which is also the mechanism the paper's Section 4.1 compares with EIG. For equal capacities, labels are immaterial. The proof holds for arbitrary real reports, not only a finite grid.

The repair preserves positions and each agent's nearest distance for every report, including ties and co-location. Therefore any cost-based group-strategyproofness inequality and SC/MC approximation ratios proved for the printed nearest-distance rule transfer to the feasible repair, relative to the same optima; this transfer observation alone is not an independent reproof. An independent proof of individual and strong group strategyproofness is given below; the approximation arguments are not independently reproved. By contrast, retaining the original placement and routing excess agents to the farther facility does not preserve the stated ratio: in the n=5 example the social cost rises from 1 to at least 2, whereas the feasible optimum is 1 and Theorem 9's claimed ratio is 1 for these capacities. The degenerate n=2 equal-capacity case has zero optimum everywhere and requires separate treatment when interpreting ratios.

## Independent strategyproofness proof for the repaired EIG

### Model and quantifiers

Fix an admissible capacity pair and put `k = n−c̄`, `l = c̄+1` (one-based, `1 ≤ k < l ≤ n`). Use agent identities throughout: `x_i` is agent i's true position, `r_i` its report, and `r_(j)` the j-th smallest report, counting multiplicity. Write `a(r) = r_(k)` and `b(r) = r_(l)`. Let `p_i(r) ∈ {a(r), b(r)}` be the coordinate of the facility actually assigned to i by the repaired rule, so that

```text
|r_i − p_i(r)| = min(|r_i − a(r)|, |r_i − b(r)|).
C_i(x_i; r) = |x_i − p_i(r)|.
```

The second line, distance from the true position to the **assigned** facility, is the cost in the paper (Section 2, p. 2653); it is not in general the minimum true distance to the two locations after a misreport. At truthful input the two expressions coincide. All reports and true positions are real. Repeated positions, midpoint ties and arbitrary feasible co-location allocations are allowed. The capacity proof above ensures that this nearest-report assignment is feasible. For a right-midpoint variant, compute the actual left load using the strict inequality `r_i < z` and the right load using `r_i ≥ z`, and use those same inequalities in the repaired counts. Then `n1′ = L−q` and `n2′ = R−q` still hold when the locations differ. This variant is feasible by the same load bounds; merely assigning ties right while retaining the old left-tie counts need not be feasible.

### Individual strategyproofness: order-statistic projection

Fix the reports of all agents other than i, sorting them as `u_1 ≤ ... ≤ u_(n−1)`, with sentinels `u_0 = −∞` and `u_n = +∞`. For every rank j, the j-th order statistic of these n−1 reports together with a variable report t is

```text
s_j(t) = max(u_(j−1), min(t, u_j))
       = projection of t onto [u_(j−1), u_j].
```

This follows by inserting t in the sorted list: below the interval the rank is its lower endpoint, inside it the rank is t, and above it the rank is its upper endpoint. The infinite sentinels denote unbounded intervals, not facility positions. In particular, for a truthful report t = x_i and any alternative t′, projection minimizes distance to x_i on that fixed interval:

```text
|x_i − s_j(x_i)| ≤ |x_i − s_j(t′)|,  j = k,l.
```

Taking the minimum of the two inequalities and then using the assigned-facility cost gives

```text
C_i(x_i; (x_i,r_−i))
  = min_{j∈{k,l}} |x_i − s_j(x_i)|
 ≤ min_{j∈{k,l}} |x_i − s_j(t′)|
 ≤ C_i(x_i; (t′,r_−i)).
```

This proves dominant-strategy individual strategyproofness, independently of Theorem 8. The other agents' reports need not be truthful. No capacity-label or tie-breaking preference enters the cost.

### Strong group strategyproofness: a crossing lemma

Let S be any nonempty coalition and let r agree with x outside S. Members of S may also retain their truthful reports. In particular, do not assume a minimal coalition, distinct locations or that every coalition member changes its report. Set `(a,b) = (a(x),b(x))` and `(a′,b′) = (a(r),b(r))`.

**Order-statistic crossing lemma.** If the j-th order statistic moves from v to v′ < v, there exists an identity i with `x_i ≥ v` and `r_i ≤ v′`. Indeed there are fewer than j truthful positions at most v′, but at least j reports at most v′. At least one of the latter identities must have a true position at least v: otherwise all those j identities would have truthful positions strictly below v, impossible for the j-th order statistic v. Similarly, if v′ > v, there exists i with `x_i ≤ v` and `r_i ≥ v′`, since at most n−j truthful positions are strictly above v but at least n−j+1 reports are at least v′. Each witness strictly changes its report and therefore belongs to S.

**Endpoint-movement lemma.** If either facility coordinate changes, some member of S has strictly higher assigned-distance cost. The four possibilities, using the crossing lemma with rank k or l, are:

| Movement | Witness | Reason for strictly increased cost |
| --- | --- | --- |
| a′ < a | x_i ≥ a, r_i ≤ a′ | Assigned coordinate is a′: the report is at or left of the leftmost facility. New cost x_i−a′ > x_i−a ≥ old cost. |
| a′ > a | x_i ≤ a, r_i ≥ a′ | Both new facilities are at least a′. New cost ≥ a′−x_i > a−x_i = old cost. |
| b′ < b | x_i ≥ b, r_i ≤ b′ | Both new facilities are at most b′. New cost ≥ x_i−b′ > x_i−b = old cost. |
| b′ > b | x_i ≤ b, r_i ≥ b′ | Assigned coordinate is b′: the report is at or right of the rightmost facility. New cost b′−x_i > b−x_i ≥ old cost. |

In the first and fourth cases the indicated assignment is forced if the new coordinates differ; if they coincide both assignments have the indicated coordinate. The inequalities for the old cost use truthful nearest assignment. None of the four arguments assumes the other endpoint is fixed.

**Theorem.** The repaired EIG is strong group strategyproof in the paper's sense (Section 2, p. 2653), i.e. forbids a deviation with every member's cost weakly decreasing and at least one member's cost strictly decreasing.

Suppose every member of S weakly improves. The endpoint-movement lemma forces a′ = a and b′ = b, since any movement would strictly worsen a coalition member. With the coordinates unchanged, every i in S has

```text
C_i(x_i; r) ≥ min(|x_i−a|, |x_i−b|) = C_i(x_i; x).
```

By the assumed weak improvement equality holds for all i in S, so no strict improvement is possible. This gives the desired contradiction. The result also holds if the outsiders' reports are held fixed at arbitrary values rather than truthful ones: apply the counting argument to the baseline report profile in which only the coalition is truthful; the crossing witness must be a changed identity in S, where the baseline report is the true position.

Thus the proof actually establishes endpoint rigidity under a weakly non-harming deviation and, at a truthful baseline, invariance of the whole vector of agents' costs (outsiders still report truthfully). The proof uses only two fixed order-statistic locations and nearest-to-report assignment, not the capacity orientation, arithmetic midpoint or any restriction on the ranks beyond their validity. The capacity argument supplies precisely the additional feasibility property required to turn this into a valid capacitated mechanism. This is an independent all-real-input proof; it does not assume the truth of the paper's Theorem 8 or its proof.

### Distinguishing incentive notions

With Δ_i = C_i(x_i; r) − C_i(x_i; x), the results are as follows (the inequalities disambiguate terminology).

| Forbidden deviation/property | Result |
| --- | --- |
| Individual strict benefit (Δ_i < 0, only i changes its report) | Impossible. |
| Weak GSP: Δ_i < 0 for every i ∈ S | Impossible. |
| Strong GSP: Δ_i ≤ 0 for every i ∈ S and Δ_j < 0 for some j ∈ S | Impossible, including truthful coalition members. |
| Weakly non-harming deviation moves either endpoint | Impossible. |
| Weakly non-harming deviation changes any agent's distance cost, at a truthful baseline | Impossible. |
| Every false report must strictly hurt / full-output nonbossiness | False. |
| A coalition can never lower its sum of costs (e.g. with transferable utility) | False. |

For the last two rows, consider explicit feasible outputs. With n=3, capacities (2,1), x=(0,1,2) and r=(0,2,2) under left midpoint ties, the middle agent alone changes its report, remains at cost 1, and moves its assignment from facility 0 to facility 2; the larger capacity moves from left to right. The whole cost vector is unchanged. With right ties, r=(0,0,2) instead gives the symmetric example. Thus indifference can change labels and assignments, even though the ordered location pair and all agents' costs are invariant.

With n=4, capacities (3,2), x=(0,4,4,8) and r=(0,3,5,5), both midpoint conventions give true costs (0,4,4,0) before and (0,1,1,3) after. The last three agents all change their reports, and their aggregate cost falls from 8 to 5, at the expense of the final agent. This is not a strong-GSP violation because that agent is strictly worse off.

The assignment model matters even if one ignores capacity violations. For n=4, capacities (2,2), x=(1,2,2,2), r=(0,1,2,2), the coordinates change from (2,2) to (1,2). The first two agents form a coalition and both change reports. Under actual assignments, their costs change from (1,0) to (0,1), so this is not beneficial to both. If instead their costs were measured by the minimum distance to either new facility from their true positions, without respecting the mechanism's assignment, their costs would become (0,0). The latter, different cost model is not strong GSP (and may not respect capacities).

### Independent finite reproduction

`py -3.12 verify_eig_strategyproofness.py` (standard library only; its JSON output is `results/eig_strategyproofness_results.json`) implements the repaired rule independently of `eig.py`. It enumerates n=2,...,5, every sorted true-position multiset on {0,1,2,3}, every labeled report vector on the same grid, and every unordered admissible capacity pair. Sorting only the true profile is without loss for this distance-cost check by relabeling agents (co-location allocations all have the same coordinate); the alternative reports retain identities. Each midpoint convention covers 316,320 profile pairs including identity reports. For every nonidentity pair it enumerates all coalitions containing the changed identities, not just the set of identities that misreport. Thus unchanged coalition members and their possible gains are explicitly tested.

| Checks (per midpoint convention) | Count | Violations |
| --- | ---: | ---: |
| Profile pairs | 316,320 | — |
| Nonidentity pairs | 315,885 | — |
| Unilateral deviations | 5,880 | 0 SP |
| Coalition/deviation pairs with at least one changed report | 934,875 | 0 weak GSP, 0 strong GSP |
| Pairs with changed endpoints | 252,362 | 0 missing crossing witnesses |
| Pairs in which every changed identity weakly improves | 4,928 | 0 changes of endpoints or whole cost vector |

The program checks capacity feasibility and nearest-report assignment for each outcome, the rank-count formula for distinct endpoints, and the single-coordinate projection inequality; it also verifies the explicit boundary examples above. Both midpoint rules are tested separately (632,640 profile pairs and 1,869,750 coalition/deviation pairs in total). These are finite regression checks, not substitutes for the general proofs.

## Computation and limitations

`py -3.12 selftest.py` checks the examples, co-location and exact optima by enumerating assignments and optimizing each group at a median (SC) or midrange (MC). `py -3.12 enumerate.py` enumerates sorted multisets from {0,1,2,3,4}, 2≤n≤9, and every ordered capacity pair in [floor(n/2),n−1] with sum at least n. Sorting loses no coordinate multiset; both capacity orders are counted. The program tests feasibility, cost preservation, and equality to IC where IC is defined. With multiplicity the first violation occurs at n=5 within this finite domain; distinct-position counting fails at n=3. Both agree with the minimality proved above for all real reports; the real-input results are proved analytically, not inferred from the grid. `selftest.py` also checks the three-agent midpoint example under both midpoint rules. Results are in `results/`. An outside review independently checked the examples and searched for earlier reports without finding one; it could not open the journal text, which was read separately as stated above. No person has reviewed this result. Individual and strong group strategyproofness of the repair are independently established above; the paper's SC/MC approximation proofs are not independently established here.
