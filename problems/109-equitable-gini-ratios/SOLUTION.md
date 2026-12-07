# Correcting two facility-location Gini ratios

## Source and statements

T. Walsh, “Equitable Mechanism Design for Facility Location,” Proceedings of IJCAI 2025, 275–283, [doi:10.24963/ijcai.2025/32](https://doi.org/10.24963/ijcai.2025/32), arXiv:2506.10460v1 (12 June 2025), Sections 2–5. The proceedings and preprint contain the same statements. This is a correction of published claims, not an open question posed in the paper.

The paper (§2) states: “The problem generalizes to locating two (or more) facilities, in which case we suppose agents are served by the nearest facility.” It assumes agents and facilities lie in [0,1], with distance d_i and utility u_i=1−d_i. For a maximization objective, its definition is: “the approximation ratio is the maximum ratio of O_opt/O_approx”, with O_opt optimal and O_approx returned by the mechanism. In §3 its utility Gini index is G_u=Σ_iΣ_j|u_i−u_j|/(2nΣ_i u_i), and its complemented index is 1−G_u. The latter is at most 1.

For sorted x_1≤⋯≤x_n, §2 defines MIDORNEAREST to locate at x_n if x_n<1/2, at 1/2 if x_1≤1/2≤x_n, and at x_1 if x_1>1/2. Section 5 defines ENDPOINT_γ, γ∈[0,1/2]: for n≤2 locate at x_1 and x_n; otherwise locate at min(max(x_1,γ),x_n) and max(x_1,min(1−γ,x_n)). Coincident facilities are allowed.

**Theorem 4** (§4), verbatim: “The MIDORNEAREST mechanism (n²+n)/(n²+1)-approximates the optimal complemented Gini index of utilities for n agents (n ≥ 1). The worst case is n = 2 or n = 3 when it provides a 6/5-approximation.” Its proof says: “The most inequitable outcome returned then is when u_i = 1/2 for i < n and u_n = 1.”

**Theorem 7** (§5), verbatim: “The ENDPOINT_γ mechanism is strategy proof, and α-approximates the optimal complemented Gini index of utilities where α ∈ [15/14, 35/29] and α depends on γ. The ratio is minimized for γ = 1/4 when α = 15/14 (≈1.07), and maximized for γ = 0 when α = 35/29 (≈1.21).” Its proof says: “Then the minimum complemented Gini index of utilities is when n−2 agents have utility 1/2 + γ, one agent has utility 1−γ, and the final agent has utility 1.” It also says: “For γ = 1/4, the complemented Gini index of utilities takes a minimum of 14/15.”

**Theorem 6** (§5) claims that “The ENDPOINT mechanism 35/29-approximates the optimal complemented Gini index of utilities (≈ 1.21).”

## Counterexamples

For n=4 at (0,0,1/2,1/2), MIDORNEAREST chooses 1/2 and utilities are (1/2,1/2,1,1). Their sum is 3 and the ordered difference sum is 4, so the Gini index is 1/6 and the complemented Gini index is 5/6. At 1/4 all utilities are 3/4, so the optimum is 1. The ratio 6/5 exceeds the claimed 20/17. For n=5, (0,0,0,1/2,1/2) similarly gives a complemented Gini index of 29/35 and an optimal complemented Gini index of 1, hence a ratio of 35/29>6/5, contradicting the claimed worst case.

For n=4 at (0,0,1/4,1/4), ENDPOINT_1/4 places both facilities at 1/4. Utilities (3/4,3/4,1,1) yield a Gini index of 1/14 and a complemented Gini index of 13/14. Facilities at 0 and 1/4 yield a complemented Gini index of 1. The ratio 14/13 exceeds 15/14; 13/14 also disproves the proof's asserted minimum 14/15.

For n=12, one agent at 0, seven at 1/2 and four at 1 give ENDPOINT utilities (1/2 seven times, 1 five times), complemented index 169/204, and optimum 1 at facilities 1/4 and 3/4. Thus the ratio 204/169 exceeds 35/29, refuting Theorem 6 and Theorem 7's global upper end.

## Exact corrected ratios and proof

For n≥2 define

R(n) = max_{1≤k≤n−1} n(2n−k)/[n(2n−k)−k(n−k)].

For n≥3 define

R_q(n) = max_{1≤k≤n−1} n(4n−k)/[n(4n−k)−k(n−k)].

For n≥3 the exact worst ratio of ENDPOINT is

R_E(n) = max_{1≤k≤n−2} n(2n−k)/[n(2n−k)−k(n−k)].

For n≤2 it is 1. For n=3,...,16 the values are 15/13, 6/5, 35/29, 6/5, 35/29, 88/73, 117/97, 35/29, 88/73, 204/169, 117/97, 35/29, 35/29, 368/305. Thus 12 is the first n above 35/29. Its limit is (1+√2)/2.

The exact worst ratios of MIDORNEAREST and ENDPOINT_1/4 are respectively R(n) and R_q(n); for one agent both are 1, and for two agents ENDPOINT_1/4 has ratio 1. In particular R(2)=R(3)=R(4)=6/5 and R(5)=35/29; R_q(3)=15/14, R_q(4)=14/13, R_q(5)=85/79. Their limits are (1+√2)/2 and (3+2√3)/6, respectively.

Proof. MIDORNEAREST always gives each utility at least 1/2: if the profile straddles 1/2 the facility is there; otherwise it is the extreme closest to 1/2 and the profile's diameter is less than 1/2. ENDPOINT_1/4 always gives utility at least 3/4: if the profile is entirely left of 1/4, both facilities are at x_n and every agent is within x_n−x_1<1/4 of them, and symmetrically, if it is entirely right of 3/4, both facilities are at x_1; otherwise, if an extreme is clipped its distance to the corresponding facility is at most 1/4, and the gap between the two facilities is at most 1/2, so every point between them is within 1/4 of one of them. Points outside the facilities are no farther than the corresponding extreme. For n≤2 both extremes are facilities.

On [a,1]^n with a>0, G(u)=Σ|u_i−u_j|/(2nΣu_i) is quasi-convex: for u=tv+(1−t)w, convexity of the numerator and positive linearity of the denominator give G(u)≤max(G(v),G(w)). Every point of the box is a convex combination of vertices, so repeated application shows a maximum occurs at a vertex. At a vertex with k entries a and n−k entries 1, G=k(n−k)(1−a)/[n(ka+n−k)]. Substituting a=1/2 or 3/4 yields respectively k(n−k)/[n(2n−k)] or k(n−k)/[n(4n−k)]. Since the optimum index is at most 1, the reciprocal of the smallest mechanism index bounds the approximation ratio, yielding the two displayed maxima.

These upper bounds are attained simultaneously with optimum 1: put k agents at 0 and n−k at 1/2 for MIDORNEAREST, whose facility is 1/2; the comparison facility 1/4 equalizes utilities. For ENDPOINT_1/4 put k agents at 0 and n−k at 1/4; both mechanism facilities are 1/4, while facilities 0 and 1/4 equalize utilities. This proves the formulas for every real profile, not just grid profiles.

For ENDPOINT, every agent is within half the distance between the extremes of one of them, so utilities lie in [1/2,1]. The two extreme agents have utility 1 (if the extremes coincide all utilities are 1). Quasi-convexity on the remaining coordinates bounds G by a vertex with k≤n−2 entries 1/2, giving R_E. This is attained with k agents at 1/2 and the rest split between 0 and 1, with at least one at each end: ENDPOINT yields precisely those utilities, while facilities 1/4 and 3/4 equalize all utilities at 3/4, proving optimality. The restricted grids still approach t=2−√2, giving the stated limit.

For the limits put t=k/n. The Gini values to maximize become t(1−t)/(2−t) and t(1−t)/(4−t). Differentiation gives the unique interior maximizers t=2−√2 and t=4−2√3. Grid points k/n approach them; continuity and the continuous upper bound give the stated limits after taking 1/(1−G). The MIDORNEAREST term k=n−1 is exactly the printed ratio. For n≥4 the term k=n−2 is strictly larger: 2(n−2)(n+1)>(n−1)(n+2), equivalent to n²−3n−2>0. Thus Theorem 4's bound fails for every n≥4.

## Uniform parameter comparison

As an additional result, over all n and profiles the exact supremum for ENDPOINT_γ is A_γ=(1+1/√a_γ)/2, where a_γ=min{1/2+γ,1−γ}. Indeed its utilities are at least a_γ: outside the facilities an agent is at most γ away, while between them the distance to the nearer facility is at most (1−2γ)/2; profiles entirely outside the clipping interval have smaller span. The vertex argument bounds G by max_t t(1−t)(1−a)/(1−t(1−a))=(1−√a)/(1+√a), giving A_γ. For γ≤1/4 put low-utility agents at 1/2 and the rest at both γ and 1−γ; facilities 1/4+γ/2 and 3/4−γ/2 equalize utilities. For γ≥1/4 put agents at 0 and γ; the mechanism places both facilities at γ and comparison facilities at 0 and γ yield index 1. In either construction, proportions can approach the maximizing t=1/(1+√a). Thus the uniform ratio is minimized at γ=1/4 with value (3+2√3)/6, and maximized at both γ=0 and γ=1/2 with value (1+√2)/2. This does not claim a fixed-n formula for general γ.

## Verification and scope

With the configuration specified in README.md, verify.py checks the strict n=5 counterexample to the 6/5 bound for MIDORNEAREST. It validates the input schema, grid membership, dimensions, and strict comparison inequality, and independently searches for a violating profile on the 1/12 agent grid with comparison facilities on the 1/24 grid. This is an existence check and stops when a violation is found.

equitable_check.py reports the worst ratios and violation counts on these finite grids. ratios.py independently recomputes the grid worst ratios for n=2,...,5 and compares them with the displayed formulas. The hand calculations above establish the explicit counterexamples, and the mathematical proof establishes the results for all real profiles. No claim about continuous profiles relies on the finite enumeration alone. See results/ and the commands in README.md.

The main counterexamples and exact finite-n formulas concern Theorem 4 and the γ=1/4 approximation claim in Theorem 7. They do not refute Theorem 3's bound for MEDIAN, Theorem 5's lower bound, Theorem 7's strategyproofness claim, or the Nash-welfare statements in Theorems 11–14.

Theorem 6's 35/29 bound and Theorem 7's claimed global upper bound of 35/29 are also false, as shown by a separate 12-agent example: put one agent at 0, seven at 1/2, and four at 1. ENDPOINT, equivalently ENDPOINT_0, returns facilities at 0 and 1. Its utilities consist of seven entries 1/2 and five entries 1, giving a complemented Gini index of 169/204. Facilities at 1/4 and 3/4 give every agent utility 3/4, so the optimum is 1 and the ratio is 204/169>35/29.

The same incorrect utility-box extremal assertion also appears in the proof of Theorem 9. For example, the midpoint outcome for (0,1/2,1/2,1) has complemented Gini index 5/6<17/20. This disproves that intermediate assertion, but does not by itself disprove Theorem 9's final approximation bounds. No violation of those bounds was found. Theorem 9 concerns LRM's expected complemented Gini index, while Theorem 10 is a randomized strategyproof lower bound.

The proof of Theorem 7 also incorrectly claims that facilities (3/8,5/8) equalize utilities for (0,1/2,3/4): they give (5/8,7/8,7/8), with index 53/57. Instead (1/8,5/8) equalizes them. Our proofs do not rely on that comparison.

The supplied computational checks concern MIDORNEAREST and ENDPOINT_1/4 on the stated finite grids. They do not test strategyproofness, lower bounds for arbitrary mechanisms, MEDIAN, randomized mechanisms, or Nash welfare. No general finite-n characterization for other γ values is claimed in the main results. In addition, R_E above characterizes γ=0; endpoint_check.py records its values and the 12-agent example.

This correction has not undergone human peer review. Independent AI-assisted mathematical checking, exact computation, and a search of publicly available literature were performed on 7 December 2026. No prior correction or matching counterexample was found in the IJCAI page, the arXiv version history, the M-PREF 2024 version, the accessible later papers, or the public search results examined. This does not establish the absence of unpublished observations or inaccessible material.
