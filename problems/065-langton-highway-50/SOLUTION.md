# No finite-support periodic highway of period 50 for Langton's ant

**Source.** A. Jillhewar, "Finite-Support Periodic Highways of Langton's Ant", draft of 17 August 2026
(author's PDF), Research Square doi:10.21203/rs.3.rs-10516269/v1. Theorem 10.1 (p. 23), Table 1 (p. 24),
Problem 11.2 (p. 25). There is no arXiv version.

> No finite-support periodic highway of nonzero drift has period at most 48. Consequently any nonstandard
> finite-support periodic highway has even period at least 50 (the standard highway has period 104; periods 50,
> 52, ..., 102 are not addressed here).

**Result.** There is no finite-support periodic highway of nonzero drift with period 50. Hence any nonstandard
finite-support periodic highway has even period at least 52. The question for periods 52, ..., 102 stays open.

## Definitions

Langton's ant moves on the square grid. A state is $(B,p,q)$: the finite set $B$ of black cells, the ant's cell
$p$ and its heading $q\in\mathbb Z/4$ (0 = N, 1 = E, 2 = S, 3 = W). At a white cell the ant turns right, at a
black cell left; it flips the colour of its cell and steps forward. The trace of an orbit is the infinite word of
its turns over $\{R,L\}$. A finite-support periodic highway of period $N$ is an orbit whose trace is eventually
periodic with a period word $w$ of length $N$, such that after each period the configuration around the ant
repeats up to the translation by the drift $d\ne0$. A period is a word length, not necessarily the least period.

For a nonempty word $w=w_0\cdots w_{N-1}$ the induced path from heading $q_0=0$ is $p_0=(0,0)$,
$q_{i+1}=q_i+e_i$, $p_{i+1}=p_i+u_{q_{i+1}}$ with $e_i=+1$ for $R$ and $-1$ for $L$. The word is
heading-resetting if $q_N=q_0$ (that is, $\#R-\#L\equiv0\pmod 4$), and its drift is $d=p_N-p_0$.

The source's Theorem 3.1 turns periodic realisability into a finite test on $w$: a heading-resetting word with
drift $d\ne0$ is the period word of a finite-support periodic highway if and only if the colour each step needs
(white for $R$, black for $L$) agrees with the colour left there by earlier visits along the infinite periodic
path, which reduces to finitely many congruence classes of visits along the drift; it also gives the finite black
seed. We use the theorem exactly as stated in the source and nothing else from it.

## Proof

By Theorem 3.1 it suffices to show that no word of length 50 passes the finite test. Two independently written
exhaustive searches over all words of length 50 were run, each applying the test of Theorem 3.1 incrementally while
the word is built letter by letter and abandoning a prefix as soon as some visited cell needs a colour that the
earlier visits of the same congruence class forbid:

1. The verifier's search (`verifier/search.cpp`, driven by `verifier/verify.py`) enumerates words up to rotation
   (one representative of each necklace) and also prunes by the number of $R$ letters, which is fixed modulo 4 by
   the heading condition. It returns NONE only after all branches are exhausted.
2. The original solver's search (not included here) enumerates all words without merging rotations. It also found
   none.

Both searches use exact integer arithmetic. A word found by a search would be checked again by the literal Python
implementation of Theorem 3.1 in `verifier/verify.py`, which also builds the finite seed and replays three periods.

**Checks of the search.** The search program takes a period and a fixed prefix (`search.exe N PREFIX`). With an empty
prefix it finds no highway for the periods 42 to 48, as in the source's Table 1. Given the first 50 letters of the
standard period-104 word, it completes the standard word, so the pruning does not cut off a real highway.
`ant_check.py` checks the standard highway from its seed (30 replayed periods) and that no single-letter change of
the standard word still passes; `ant_more.py` prints further consistency data.

## Reproduction

```text
py -3.12 verifier/build.py
py -3.12 verifier/verify.py --params params.json --artifacts artifacts
py -3.12 ant_check.py
py -3.12 ant_more.py
```

`verifier/build.py` compiles `verifier/search.cpp` with clang++. The
outputs are in `results/`. The exhaustive search for period 50 takes about a minute.

## What stays open

Periods 52, 54, ..., 102. Extending the verifier's search costs roughly a factor 2.7 per step of 2 in the period.
