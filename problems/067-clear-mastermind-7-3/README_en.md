# Clear Mastermind with 7 letters and 3 positions: F(7,3) = 4

**Question.** Li and Zhu (arXiv:2209.13147v3, Section 3) ask whether F(k+n,n) <= F(k,n)+1; with F(4,3) = 3 this means F(7,3) = 4, while their bounds give 4 <= F(7,3) <= 5.

**Answer.** F(7,3) = 4: four guesses always suffice and three do not.

**Checks.** A four-guess strategy is checked against all 343 secrets; two separately written exhaustive searches find no three-guess strategy. Two separate outside reviews found no gap; one also searched for earlier results and found none. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 search_depth3.py
py -3.12 cm_check.py 7 3 3 7 3 4
```
