# Clear Mastermind with 11 letters and 4 positions: F(11,4) = 5

**Question.** Li and Zhu (arXiv:2209.13147v3, Section 3) give 5 <= F(k,4) <= 6 for k = 9, 10, 11; their speculation F(k+n,n) <= F(k,n)+1 predicts 5.

**Answer.** F(11,4) = 5, hence F(9,4) = F(10,4) = 5 (F is nondecreasing in k).

**Checks.** A five-guess strategy is checked against all 14,641 secrets. Two separate outside reviews found no gap; one also searched for earlier results and found none. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
```
