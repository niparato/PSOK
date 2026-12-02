# Polynomial evaluation with rational preprocessing in characteristic two

**Question.** Ahle and Knudsen (arXiv:2609.06022v1, Section 6) ask whether one fixed circuit topology with rational preprocessing achieves floor(n/2)+1 multiplications in characteristic 2; they give schedules for odd degrees up to 25 and conjecture every degree is possible.

**Answer.** Yes, in the sense of rational preprocessing, for every degree n >= 1: one fixed circuit with at most floor(n/2)+1 multiplications and a rational section defined on a dense open set (for even n, a polynomial section defined on all monic polynomials).

**Checks.** Symbolic and exhaustive checks over small fields (check.py up to degree 16 over F_4; independent indep_check.py through degree 34). An outside review found no gap in the mathematics and asked for corrections of the comparison with the paper (REVIEW_RESPONSE.md); the corrected version was reviewed again. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 check.py
py -3.12 indep_check.py
```
