# The shortest forced path on the 6-by-6 Hex board has eight cells

## Question

In Campbell's length-limited game Black needs a top-to-bottom path of at most $L$ black cells, including the endpoints. A longer connection need not end play. Campbell conjectured that Black needs $L=9$ on the 6-by-6 board; [Casco, Pacifico and Sanhueza](https://arxiv.org/abs/2607.28138) discuss the unresolved length and move-count questions.

## Answer

**$\lambda(6)=8$.** At seven, White can block all 306 minimal targets for the entire game, for all 18 openings up to half-turn symmetry. At eight, opening at (2,3) in zero-based coordinates, Black can force a short path at its *first* connection by its tenth stone, against all 35 first replies. A long first connection counts as failure in this upper-bound search. This gives only $\delta(6)\le10$ for ordinary Hex; it does not require every path at first connection to be short.

[English paper (PDF)](paper/main.pdf) · [Source and bibliography](paper/) · [Search details](SOLUTION.md). This result has not been peer reviewed.

## Verification

From this directory, rebuild the [checker](check_hex.cpp) and recompute the [unrestricted lower bound](results/check_L7.txt) and the [ten-stone upper bound](results/check_L8.txt):

```sh
c++ -std=c++20 -O3 check_hex.cpp -o check_hex
./check_hex 7
./check_hex 8
```
