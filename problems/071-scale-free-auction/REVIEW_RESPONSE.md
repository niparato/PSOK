# Response to the outside review

The review found no gap in the mathematics of the bound $0.53045$ or of the reduction of the candidate test. Its
verdict asked for two points, both now handled.

1. **Self-contained checker.** The review received `check.py` alone, which imports the curve class `Curve` from
   `indep_check.py`. Both files are now in the problem folder and `py -3.12 check.py` runs from there; SOLUTION.md
   states the dependency (`indep_check.py` does not import `check.py`). Outputs: `results/check.txt` and
   `results/indep_check.txt`.
2. **Scope of the candidate box.** SOLUTION.md now says explicitly that the reduction is proved for every parameter in
   the box $[0.913548,0.913550]\times[2.196981,2.196983]\times[0.331176,0.331178]$, and that the paper's exact candidate
   root of (H-1) lying in this box is taken from the paper and not certified independently.

claim: For two independent bidders with the same regular value distribution, a lottery between the second-price auction and a random-favorite auction is a scale-free mechanism whose revenue is at least 0.53045 times the optimal revenue for every such distribution, improving the paper's lower bound 0.524829...; for the parameters in the stated box around the Appendix H candidate, a counterexample to the conjectured value need only be sought on curves with monopoly quantile in (0.04, 0.26) and a straight segment from the monopoly point to (1, 0).
