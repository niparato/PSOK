# Clear Mastermind with 7 letters and 3 positions: F(7,3) = 4

**Source.** R. Li, S. Zhu, "Playing Mastermind with Wordle-like Feedback", arXiv:2209.13147v3 (18 December 2023;
American Mathematical Monthly 131 (2024)). Section 0.2 (feedback), Section 0.3 (definition of $F(k,n)$ and
Theorem 1), Section 3 (Table 1 and the open question, pp. 10-11):

> However, we do not know whether the speculation \(F(k+n,n) \le F(k,n)+1\) is true.

Table 1 gives $F(4,3)=3$ and Theorem 1 gives $4\le F(7,3)\le5$, so the speculation at $(k,n)=(4,3)$ says exactly
$F(7,3)=4$.

**Result.** $F(7,3)=4$: four guesses always suffice, and three do not. The speculation holds at $(k,n)=(4,3)$.

## Definitions

Words are sequences in $[k]^n$; all $k^n$ words are possible secrets and legal guesses (a guess need not agree with
earlier feedback). After a guess $x$ against the secret $y$, each position with $x_i=y_i$ is Green. Among the other
positions, for each letter $j$ let $n_j$ be the number of unmatched secret positions holding $j$ and $m_j$ the number
of unmatched guess positions holding $j$; the first $\min(n_j,m_j)$ unmatched guess positions holding $j$, in
increasing order of position, are Yellow, and all others are Black. $F(k,n)$ is the least $d$ such that some
adaptive strategy guesses every secret within $d$ guesses, counting the final all-Green guess.

## Proof

**Four guesses suffice.** `artifacts/witness.json` is a strategy tree of depth 4 (385 nodes). `verifier/verify.py`
plays it against every one of the $7^3=343$ secrets with the feedback rule above and checks that each secret is
guessed (all Green) within 4 guesses.

**Three guesses do not.** Let $W(S,r)$ say that every secret in the set $S$ can be found within $r$ further guesses.
$W(\emptyset,r)$ holds; $W(S,0)$ fails for nonempty $S$; $W(S,1)$ holds only for a singleton. In general $W(S,r)$
holds iff some legal guess $g$ (any of the $k^n$ words) splits $S$ into feedback cells such that every cell other than
the all-Green cell $\{g\}$ satisfies $W(\text{cell},r-1)$. Taking the root of a strategy shows necessity and
attaching strategies to the cells shows sufficiency. Evaluating this recurrence with memoization on $(S,r)$ over all
343 guesses shows that $W([7]^3,3)$ is false. Two programs written separately do this:
`verifier/search.py` and `cm_check.py`; both find no strategy of depth 3, and `cm_check.py` also finds and checks a
strategy of depth 4.

**Checks.** Run without arguments, `cm_check.py` recomputes $F(k,n)$ for the small cases of the source's Table 1
and agrees with every value there.

## Reproduction

```text
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 search_depth3.py
py -3.12 cm_check.py 7 3 3 7 3 4
```

The outputs are in `results/`. `search_depth3.txt` (the verifier's search) and `cm_check.txt` both print
`(7, 3, 3) none`; `cm_check.txt` also prints `(7, 3, 4) exists None`, where `None` means the found tree passed the
check.

## What stays open

The speculation $F(k+n,n)\le F(k,n)+1$ in general.
