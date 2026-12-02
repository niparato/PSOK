# The removing game TER on P3 x P3 x P3 has nim-value 1

**Question.** Benesh, Ernst, Meyer, Salmon and Sieben (arXiv:2505.08655v2, remark after Proposition 6.3) expect nim(TER) = 1 for lattices with an odd number of vertices and note that P3 x P3 x P3 seems complex.

**Answer.** The nim-value is 1, as expected.

**Checks.** Two separately written exhaustive computations (all 2^27 vertex sets; symmetry classes) agree. Two separate outside reviews found no gap; one also searched for earlier results and found none. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 small_check.py
```
