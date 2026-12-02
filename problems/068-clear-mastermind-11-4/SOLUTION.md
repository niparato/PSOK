# Clear Mastermind with 11 letters and 4 positions: F(11,4) = 5, hence F(9,4) = F(10,4) = 5

**Source.** R. Li, S. Zhu, "Playing Mastermind with Wordle-like Feedback", arXiv:2209.13147v3 (18 December 2023;
American Mathematical Monthly 131 (2024)). Section 0.2 (feedback), Section 0.3 (definition of $F(k,n)$ and
Theorem 1), Section 3 (Table 1 and the open question, pp. 10-11):

> However, we do not know whether the speculation \(F(k+n,n) \le F(k,n)+1\) is true.

Table 1 gives $F(5,4)=F(6,4)=F(7,4)=4$ and Theorem 1 gives $5\le F(k,4)\le6$ for $k=9,10,11$, so the speculation at
$(k,n)=(5,4),(6,4),(7,4)$ says exactly $F(9,4)=F(10,4)=F(11,4)=5$.

**Result.** $F(11,4)=5$. Since $F(k,n)\le F(k+1,n)$ and Theorem 1 gives the lower bound 5, also
$F(9,4)=F(10,4)=5$. The speculation holds at $(k,n)=(5,4),(6,4),(7,4)$.

## Definitions

As in the source (and in problem 067): words are sequences in $[k]^n$; all $k^n$ words are secrets and legal guesses.
After a guess $x$ against the secret $y$, positions with $x_i=y_i$ are Green; among the other positions, for each letter
$j$ the first $\min(n_j,m_j)$ unmatched guess positions holding $j$ (in increasing order) are Yellow, where $n_j$ and
$m_j$ count the unmatched secret and guess positions holding $j$; all others are Black. $F(k,n)$ is the least $d$ such
that an adaptive strategy finds every secret within $d$ guesses, counting the final all-Green guess.

## Proof

**Five guesses suffice for $k=11$.** `artifacts/witness.json` is a strategy tree of depth 5. `verifier/verify.py`
plays it against every one of the $11^4=14641$ secrets with the feedback rule above (no symmetry reduction, no
restriction on guesses) and checks that each secret is guessed, all Green, within 5 guesses; finding the secret only
by elimination does not count.

**Monotonicity.** The source states in Section 3 that $F(k,n)\le F(k+1,n)$. So $F(9,4)\le F(10,4)\le F(11,4)=5$, and
Theorem 1 gives $F(9,4),F(10,4)\ge5$.

## Reproduction

```text
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
```

The output is in `results/verify.txt`.

## What stays open

The speculation $F(k+n,n)\le F(k,n)+1$ in general.
