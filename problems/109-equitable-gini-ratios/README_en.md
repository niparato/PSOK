# Corrected equitable facility-location ratios

Walsh, “Equitable Mechanism Design for Facility Location,” IJCAI 2025, 275–283, [doi:10.24963/ijcai.2025/32](https://doi.org/10.24963/ijcai.2025/32), arXiv:2506.10460v1, Theorems 4, 6 and 7 make claims about maximizing the complemented Gini index of utilities. This is a correction of published claims, not a solution of a question posed as open in the paper.

Theorem 4's bound fails for every n≥4: (0,0,1/2,1/2) gives 6/5>20/17, and (0,0,0,1/2,1/2) gives 35/29>6/5. At γ=1/4, Theorem 7's 15/14 fails: (0,0,1/4,1/4) gives 14/13. ENDPOINT at (0, seven agents at 1/2, four at 1) has ratio 204/169>35/29, refuting Theorem 6 and Theorem 7's global upper end. For n≥3 its exact worst ratio is R_E(n)=max_{1≤k≤n−2} n(2n−k)/[n(2n−k)−k(n−k)], with limit (1+√2)/2; n=12 is the first to exceed 35/29. More precisely, R_E(n)>35/29 exactly when n=7a+5b for integers a,b≥1 (the condition is 4/7<k/n<3/5): n=12, 17, 19, 22, 24, 26, 27, 29, 31, 32, 33, 34 and every n≥36, while 35 is the largest n that does not exceed it. The exact corrected ratios and proof for all real profiles are in [SOLUTION.md](SOLUTION.md), and a short paper is in [paper/](paper/).

Run from this directory:

```text
py -3.12 equitable_check.py 5
py -3.12 verify.py --params params.json --artifacts target
py -3.12 ratios.py
py -3.12 endpoint_check.py
```

The finite verifier checks the witness and input gate and stops on finding a violation; it does not count all violations. The other scripts calculate grid worst ratios or ENDPOINT examples; endpoint_check.py also checks, for n=3..100, that the n exceeding 35/29 are exactly those of the form 7a+5b, and raises on any mismatch. Grid checks do not prove the continuous result. Theorem 9 concerns LRM and has a faulty intermediate extremal claim, but its stated bounds have not been found violated; Theorem 10 is a randomized lower bound and Theorems 11–14 concern Nash welfare. Theorem 7's proof also has an incorrect comparison facility. Strategyproofness is not refuted; other γ values are not characterized for fixed n. This correction has not undergone human peer review. Independent mathematical checking and a public literature search on 7 December 2026 found no matching prior correction in the sources examined; inaccessible or unpublished material is not excluded.
