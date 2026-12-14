# Fixed-priority policy iteration on small strongly connected components

## Question

Bruno Loff, Mateusz Skomra, Smoothed Analysis of Policy Iteration and Value Iteration for Deterministic Discounted and Mean-Payoff Games Played on Any Graph, arXiv:2610.22149v1, Section 9, future work item 1. See the exact quotation in [SOLUTION.md](SOLUTION.md).

## Answer and method

This is a partial result for deterministic two-player zero-sum discounted games on $n$ vertices and $m$ edges, with no dead ends. Rewards are independent $N(\bar r_e,\rho^2)$ with $|\bar r_e|\le1$, $\rho>0$. Fix an edge order and initial Max policy before perturbation. Evaluate each Max policy against an exact all-state minimizing response and switch the first strictly improving edge. Let $d_i$ be the full outdegree of vertex $i$ and $P=\max_C\prod_{i\in C}d_i$ the maximum local policy-pair count over SCCs, including exits, $H=nP$ and $B=2H+8nH(1/\rho+m)$. The number of outer switches satisfies $\mathbb ET\le nP+mP^2B$, uniformly for $0\le\gamma<1$. With local enumeration for exact responses, polynomially bounded $P$ gives expected arithmetic complexity polynomial in $n,m,1/\rho$, not a bit-cost bound.

The proof projects the run downstream of each component, freezes blocks of identical local sign tables, and bounds conditional threshold crossings using monotonicity, cycle-centered intervals, and Gaussian density and moment estimates. See [SOLUTION.md](SOLUTION.md) and [paper/](paper/).

## Comparisons

In the source, Theorems 7.12 and 7.13 bound direct Howard and Dantzig iteration at a fixed discount and depend on $1/(1-\gamma)$. Theorem 7.14 gives condition-number bounds for increasing-discount algorithms; the policy-iteration part of Theorem 8.13 gives their Gaussian high-probability bounds. Only the latter two are the discount-independent increasing-discount results compared here.

Qiao and Yao, arXiv:2611.22977v1, Theorem 6.4, give a worst-case SCC bound for arbitrary strictly improving single-Max-state switches with exact all-state best responses. It uses local Max policy counts and a geometric sum in component-DAG height, potentially exponential in that height. Our fixed-priority Gaussian expectation bound uses both players' local policy-pair counts and has no height term.

Asadi, Chatterjee and Luo, Algorithms with Smoothed Polynomial-Time Complexity for Deterministic Discounted-sum and Mean-payoff Games, arXiv:2610.14150v1, Theorem 16, give expected smoothed polynomial time on general graphs for restarting policy iteration (RePI). Its discount thresholds, restarts, optimality tests and fallback distinguish it from a direct Bland run at a fixed target discount. We do not claim the first expected-time smoothed guarantee. Disser–Mosis, A unified worst case for classical simplex and policy iteration pivot rules, and Disser et al., Lower bounds for ranking-based pivot rules, concern worst-case lower bounds rather than the restricted Gaussian expectation considered here.

## Reproduction and checks

Run `py -3.12 check.py` from this folder. The rerun completed: 3,120 outer runs, 2,406 pivots, 2,054 table changes, 34,272 conditional tests, 2,812 exceptional steps tested, and 204 nested calls checked. See [results/check.txt](results/check.txt). It exhausts non-dead-end simple directed graphs on one and two vertices, all binary rewards, ownership assignments and initial Max policies, with two scan orders (not all priority permutations), plus specified five-vertex examples. Conditional crossing indicators are integrated exactly for a uniform test variable; Gaussian expectations are not sampled.

The separately written independent checker [check/](check/) shares no code with `check.py`. It exhausts all 343 non-dead-end three-vertex simple directed graphs, allowing loops, with two rational reward profiles, every ownership and initial Max policy, three discounts (including zero), all edge priorities when there are at most four edges and three seeded orders otherwise. It also includes 36 seeded four-to-six-vertex graphs. The record contains 355,851 runs, 359,762 switches, 242,168 SCC block checks, 22,564 local policy-pair tables and 55,408 conditional tests. Exact rational checks cover all-state minimizing responses, monotonicity, termination and final optimality, downstream projection and boundary independence under reward changes, and the deterministic center, interval and threshold-variation bounds. Gaussian expectations are not sampled. Run `py -3.12 check/independent_check.py` from this folder; see [results/independent_check.txt](results/independent_check.txt).

## Limitations

Bland/fixed-priority is not the Laurent-expansion lexicographic rule for Blackwell optimality. In general $P$ can be exponential. The unrestricted question, that lexicographic rule, Howard, RandomFacet, mean payoff, and value-iteration variants remain unresolved here. The nested fixed-priority evaluator, restarted from the same predetermined Min policy each time, has a high-probability combined-switch bound, not a proved expected-work bound. The graph family is already solvable without perturbations by downstream local enumeration; the contribution is a bound on the prescribed global direct trajectory. This work has not been peer reviewed by a person.
