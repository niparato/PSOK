# Leftmost with colocated facilities: Theorem 5.5 is false

## Source and statement

P. Kanellopoulos, A. A. Voudouris and R. Zhang, “Truthful two-facility location with candidate locations,” *Theoretical Computer Science* 1024 (2025), 114913, [doi:10.1016/j.tcs.2024.114913](https://doi.org/10.1016/j.tcs.2024.114913), [published PDF](https://repository.essex.ac.uk/39422/1/1-s2.0-S0304397524005309-main.pdf); conference version SAGT 2023; [arXiv:2305.07525v4](https://arxiv.org/abs/2305.07525v4), 9 January 2024. The direct target is Theorem 5.5 in Section 5.2 of the journal article, on page 20. The same statement and proof appear in arXiv:2305.07525v4. The SAGT 2023 paper is a preliminary version; its publicly available accepted manuscript does not contain this Theorem 5.5. This is a theorem in a published paper, not an open question posed there.

Section 5 says: “In this last section we explore the simpler model in which the two facilities can be placed at the same candidate location; this can be thought of as the set C of candidate locations being a multiset that includes every distinct element twice.” Section 2 says: “In addition, for any agent i we denote by t(i) and s(i) the closest and the second closest, respectively, candidate location to i.” It defines “The max cost of a solution w is the maximum individual cost over all agents”, with individual cost the sum of distances to approved facilities.

Section 5.2, immediately before Theorem 5.5, says: “For general instances, it is not hard to obtain a tight upper bound of 3. The lower bound follows again by the fact that with singleton preferences the problem is equivalent to two independent single-facility location problems, while the upper bounds follows by the variant of the Leftmost mechanism that places F_j at the leftmost agent l_j in N_j.” Theorem 5.5 states: “For general instances, the approximation ratio of Leftmost is at most 3.” Its proof says: “Let i be the agent that determines the max cost of the mechanism. By the triangle inequality and the definition of t(.), we have” the chain

\[
 MC(w)=\sum_{j:i\in N_j}d(i,w_j)
 \le \sum_{j:i\in N_j}(d(i,o_j)+d(l_j,o_j)+d(l_j,w_j))
 \le \sum_{j:i\in N_j}(d(i,o_j)+2d(l_j,o_j))\le3MC(o).
\]

Here Leftmost places facility j at the candidate t(l_j), where N_j is its set of approvers and l_j is a leftmost agent in N_j. If N_j=∅, place that facility at an arbitrary fixed candidate; its location does not affect any agent's cost. The pair o is optimal over all candidate pairs, including colocated pairs. The paper does not specify a tie rule for t. Here “tie-free” means that the nearest candidate coordinate is unique; duplicate copies at the same coordinate are not distinguished. All counterexamples below except the explicitly tied one have unique nearest candidate coordinates for the agents determining the outcome.

## Counterexamples and the failed step

With C={0,1}, agents at 7/16 approving only F1, 3/8 approving only F2, and 1 approving both, Leftmost chooses (0,0). Its maximum cost is 2. The maximum costs of (1,1), (0,1), and (1,0) are respectively 5/8, 1, and 1. Thus OPT=5/8 and the ratio is 16/5.

With C={0,6}, agents at 5/2 approving only F1, 5/2 approving only F2, and 31/4 approving both, Leftmost chooses (0,0), with maximum 31/2. The pair (6,6) has maximum 7/2, and either mixed pair has maximum at least 31/4, while (0,0) has maximum 31/2. Hence OPT=7/2 and the ratio is 31/7. In both examples each relevant nearest candidate is unique.

The final inequality in the printed chain is invalid: the terms d(l_1,o_1) and d(l_2,o_2) can be costs of two different agents, so their sum need not be bounded by MC(o). In the first example they are 9/16 and 5/8, whose sum exceeds OPT=5/8.

## Correct upper bound and sharpness

For any i and approved j, nearestness and the triangle inequality give

\[d(i,w_j)\le d(i,o_j)+d(l_j,o_j)+d(l_j,w_j)\le d(i,o_j)+2d(l_j,o_j).\]

Let i attain MC(w) and put M=MC(o). Because l_j approves j, d(l_j,o_j)≤cost_{l_j}(o)≤M. Summing over the facilities approved by i, of which there are at most two, gives MC(w)≤cost_i(o)+2∑_{j:i∈N_j}d(l_j,o_j)≤M+4M=5M. This remains true for any nearest-candidate tie rule, and also covers M=0.

For sharpness take C={0,4}, a at 2−ε approving F1 only, b at 2−2ε approving F2 only, and c at 5 approving both, with 0<ε<1/2. Both selected nearest candidates are uniquely 0; Leftmost has maximum 10. At (4,4) the maximum is 2+2ε, whereas either mixed pair has maximum 6 and (0,0) has 10. Therefore OPT=2+2ε, and the ratio 10/(2+2ε) tends to 5. At ε=0, if ties are resolved to the left, the same instance attains 5. Thus 5 is the exact worst-case supremum for Leftmost, independently of the tie rule, and is attained for that specified rule.

## Two agents

Let i attain the mechanism maximum. If i approves only j, the first inequality above gives cost_i(w)≤cost_i(o)+2cost_{l_j}(o)≤3M. Suppose i approves both. If l_1=l_2=k, the two distance terms together equal cost_k(o), and the same chain yields at most 3M. Otherwise, among only two agents, i must be a leftmost approver of at least one facility j. For that facility d(i,w_j)≤d(i,o_j) by nearestness. Applying the triangle bound to the other facility gives cost_i(w)≤cost_i(o)+2d(l_{3-j},o_{3-j})≤3M. The argument applies to whichever agents are selected as l_1 and l_2 when positions coincide. In particular, if x_i=x_{l_j}, then d(i,w_j)=min_{c∈C}d(i,c)≤d(i,o_j), regardless of which nearest candidate is selected. This proves the bound for arbitrary two-agent positions, candidates and nearest-candidate tie choices.

## Computation and scope

Run `py -3.12 verify.py --params params.json --artifacts target` and `py -3.12 leftmost_check.py` from this directory. The verifier checks the supplied counterexample with exact rational arithmetic and independently applies a complete existence test to the stated finite domain, stopping at the first counterexample found. The supplied results/verify.txt records VERIFIED: PASS.

For the target run, the parameters are max_agents=3 and threshold=4. The target has C={0,6} and agents (11/4,F1), (11/4,F2), and (15/2,both); its ratio is 60/13. The permitted instances for this run have two or three distinct integer candidate coordinates in 0,…,8, positions on the quarter-grid in [0,8], two or three agents, at least one approver of each facility, and unique nearest candidate coordinates at the two leftmost approver positions. The verifier evaluates every candidate pair, including colocated pairs, when checking the cost and optimum of a witness.

For its finite search, the verifier scales coordinates by four and enumerates 99 position/approval types. It enumerates candidate sets, the two leftmost positions, a comparison pair v, and possible bound B equal to a type cost at v. Eligible types respect the leftmost positions and have cost at v at most B. Three roles must be covered: an approver at each leftmost position and an agent whose Leftmost cost exceeds the threshold times B. Three representatives suffice; for two agents, some pair of roles must intersect. Any violating instance supplies these roles with v optimal and B=OPT, and any selected cover yields a violation because OPT≤B. Thus the enumeration is exhaustive for the stated finite space, not a proof of the continuous upper bound.

The separate exact-fraction checker enumerates candidate sets of 2 or 3 integers in 0..8, sorted position tuples and all approval assignments, all facility pairs, and excludes ties at selected leftmost positions. On the quarter grid for two agents its worst ratio is 31/11 and none exceeds 3; on the half grid for three agents its worst ratio is 13/3 and 1852 enumerated profiles exceed 3. This count is not reduced by isomorphisms such as reflection or swapping agents at the same position. It also checks both hand examples. These grid computations do not establish the general upper bound; the proofs above do.

The counterexample refutes the bound of 3 for the facility-by-facility Leftmost mechanism in Theorem 5.5. It does not refute the optimal ratio of 3 for deterministic strategyproof mechanisms in this model. That optimal ratio can be preserved by the following different mechanism.

Fix a public order of the agents and a public order of candidate coordinates to resolve nearest-candidate ties. If D=N_1∩N_2 is nonempty, select its first agent d and place both facilities at t(d). Otherwise, for each nonempty N_j select its first agent d_j and place facility j at t(d_j); place any unused facility at a fixed candidate. These choices depend only on public approvals and the fixed order, not reported positions. An unselected agent cannot affect the outcome. A selected agent controls only the nearest candidate to its own reported position: truthful reporting minimizes its true distance to that candidate. If d is selected, its cost is twice this distance; if d_j is selected in the other case, it approves only j and its cost is that distance. Hence no agent can benefit by misreporting its position, and the mechanism is deterministic and strategyproof.

Let o be optimal and M=MC(o). If D is nonempty, nearestness gives 2d(d,t(d))≤d(d,o_1)+d(d,o_2)≤M. For a doubleton i, triangle inequality gives cost_i(w)=2d(i,t(d))≤cost_i(o)+cost_d(o)+2d(d,t(d))≤3M. For a singleton i approving j, d(i,t(d))≤d(i,o_j)+d(d,o_j)+d(d,t(d))≤M+cost_d(o)+d(d,t(d))≤5M/2≤3M. If D is empty, every agent approves at most one facility, and for each i∈N_j, d(i,t(d_j))≤d(i,o_j)+2d(d_j,o_j)≤3M. Thus this mechanism has approximation ratio at most 3. Together with the existing lower bound of 3, this preserves the optimal ratio and the corresponding General/Max cost entry in Table 2. The exact worst-case supremum of 5 applies to the facility-by-facility Leftmost mechanism itself.

This counterexample does not establish any further error in the distinct-location results or the social-cost results. The notation discrepancy in Mechanism 6 of arXiv v4 and the separate Stronger-Majority-Median issue are outside the scope of this counterexample. As of 7 December 2026, a search of the published article, arXiv version histories, the publicly available SAGT 2023 accepted manuscript, subsequent work by the authors, related papers, and public discussion sites found no prior correction of this Theorem 5.5, no matching counterexample, and no prior determination of the exact supremum 5 for this colocated Leftmost mechanism. The corrections discussed by Lotfi and Voudouris (ORL 2024) and in arXiv:2610.18006v1 concern different social-cost claims in the distinct-location model. This result has not undergone human peer review.
