# No finite-support periodic highway of period 50 for Langton's ant

**Question.** Jillhewar (Research Square doi:10.21203/rs.3.rs-10516269/v1, Theorem 10.1 and Problem 11.2) shows there is no finite-support periodic highway of period at most 48 and leaves periods 50, 52, ..., 102 open.

**Answer.** There is none of period 50, so a nonstandard highway needs period at least 52.

**Checks.** Two independently written exhaustive searches agree; the search reproduces the paper's Table 1 for periods 42-48 and recovers the standard highway from half of its word. Two separate outside reviews found no gap; one also searched for earlier results and found none. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 ant_check.py
```
