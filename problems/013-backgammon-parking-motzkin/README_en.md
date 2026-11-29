# Backgammon parking with an increasing prefix

## Question

Each arriving car takes its preferred space; a displaced car goes to the first empty space. [Clifton, Harris and Khaqan, Question 5.2](https://arxiv.org/abs/2611.29890v1) ask how many preference lists produce $1,\ldots,k,n,\ldots,k+1$. Motzkin formulas were known for $k=0,1,2$.

## Answer

For every $n\ge k\ge1$, the count equals the number of Motzkin excursions of length $n+k$ with at least $k$ rises and no level step before the $k$th rise. Cutting there gives an integer combination of $M_{n-k+1},\ldots,M_{n+k}$ with coefficients depending only on $k$. The proof matches a recurrence that removes the last car to one that cuts a path at its next rise.

[English paper (PDF)](paper/main.pdf) · [Source and bibliography](paper/) · [Proof in Japanese](SOLUTION.md). This result has not been peer reviewed.

## Verification

Run `python3 check_proof.py` in this directory to compare the path formula with all 66 [forward counts](results/run_n1_11.txt) through $n=11$ and all 190 [reverse counts](results/run_backward_19.txt) through $n=19$. The [checker](check_proof.py) also tests intermediate identities; the paper gives commands to regenerate both tables. [Recorded output](results/check_proof.txt)
