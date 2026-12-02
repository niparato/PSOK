# Three-dimensional Wythoff Nim: a counterexample to Theorem 1 and bounds without convergence

**Question.** Akiyama (arXiv:2412.08399v3, Section 5, Conjecture 1) asks whether the limit of v(n)/n exists for the rows of a mex construction that Theorem 1 identifies with the P-positions.

**Answer.** Partial, with a counterexample to Theorem 1: row 14 is (26,51,74), which moves by (-1,1,1) to the P-position (27,50,73). A recurrence generates exactly the P-positions; for both constructions the normalized adjacent gap has lower limit >= 3/2 and upper limit <= 280/117 without assuming convergence. Conjecture 1 stays open.

**Checks.** An independent checker written from the source's definitions agrees, and two separate outside reviews found no gap; one of them also searched for earlier results and found none. No person has reviewed this result.

See the [English paper](paper/main.pdf), the [full proof](SOLUTION.md) and the [outputs](results/).

## Reproduction

```text
py -3.12 check.py
py -3.12 indep_check.py
```
