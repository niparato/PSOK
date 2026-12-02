# A scale-free auction guaranteeing 0.53045 of the optimal revenue for two regular bidders

**Question.** Anunrojwong (arXiv:2608.02479v2, Section 8) asks for the exact best guaranteed revenue ratio of scale-free mechanisms for two regular bidders; the paper shows 0.524829... <= value <= 0.532136... and conjectures the upper bound.

**Answer.** Partial: a lottery between second price and a random-favorite auction guarantees 0.53045. For the parameters in a box around the paper's candidate, a counterexample to the conjecture needs a monopoly quantile in (0.04, 0.26) and a straight revenue curve after the monopoly point.

**Checks.** Exact rational interval certificates in check.py and in the separately written indep_check.py. An outside review found no gap in the mathematics and asked for the points in REVIEW_RESPONSE.md; the corrected version was reviewed again. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 check.py
py -3.12 indep_check.py
```
