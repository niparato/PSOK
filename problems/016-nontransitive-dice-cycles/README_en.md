# Long cycles of dice with minimal winning advantage

## Question

Each die has $n$ faces labeled in $[n]$, with repetitions allowed. Draw an edge when the first die strictly wins on exactly $\lfloor n^2/2\rfloor+1$ of the ordered face pairs. [Easlick, Conjecture 1](https://arxiv.org/abs/2610.40321v3) asks whether six is the largest size at which the longest simple directed cycle has length exactly $n$.

## Answer

**Yes.** Three families give a cycle of length $3\lfloor n/2\rfloor$ for odd $n\ge9$ and even $n\ge14$. Changing a face label within its family does not change the win count against the next family. Published $(n+1)$-cycles cover $7,8,10,12$; the maximum at six is Easlick's Theorem 4. [English paper (PDF)](paper/main.pdf) · [Construction and bibliography](paper/)

## Verification and reproduction

Run `python3 check_dice.py 60` from this directory. The [checker](check_dice.py) counts all ordered rolls on all edges of six published cycles and tests every cross-family pair in the construction through size 60. [Recorded run](results/run_check.txt)
