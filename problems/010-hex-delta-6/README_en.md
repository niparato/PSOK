# How many moves does Black need to win 6 × 6 Hex?

## Question

Black moves first and plays top to bottom; White plays left to right. There is no swap. Campbell's $\delta(6)$ counts all Black placements through victory, including the opening and stones off the winning path. How many suffice against every defense?

## Answer

**$\delta(6)=10$, or 19 individual turns under optimal play.** Exactly two openings guarantee ten: $(2,3)$ and its half-turn $(3,2)$, with rows and columns numbered from zero. No opening guarantees nine. That lower bound alone contradicts Campbell's Conjecture 20 and the prediction $\delta(n)=2n-3$ of [Casco, Pacifico and Sanhueza](https://arxiv.org/abs/2607.28138). It does not determine the separate path-length parameter $\lambda(6)$. The opening pair and 19-turn length were [predicted in 2024](https://mathoverflow.net/questions/302821); the result here is based on a bounded search. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Proof and search details](SOLUTION.md)

## Verification and reproduction

By Black's $k$th placement every winning board contains a minimal crossing of at most $k$ cells. The [checker](check_hex.cpp) enumerates those paths and asks whether Black can complete any one of them before White blocks it. Rotation pairs the 36 openings into 18 cases.

| Deadline | Minimal paths | Winning opening representatives |
|---|---:|---|
| [9 Black moves](results/path_check_9.txt) | 848 | None |
| [10 Black moves](results/path_check_10.txt) | 1,301 | $(2,3)$ only; Black also wins from each of the 35 first White replies |

The logs record outcomes, not strategy certificates. The checker searches from scratch without reading them or the older solver's output. To reproduce both runs from this directory with a C++20 compiler:

```sh
c++ -std=c++20 -O3 check_hex.cpp -o check_delta
./check_delta 9
./check_delta 10
```

Compare the path counts and the coordinate-by-coordinate decisions with the linked logs. This result has not been peer reviewed.
