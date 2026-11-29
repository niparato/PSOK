# A strongly connected two-player preference graph without a four-cycle

## Question

A strategy profile points to another if just one player changes strategy and receives at least as much payoff. Ties give arcs both ways. If every profile can reach every other by following arcs, must four distinct profiles form a directed cycle of length four? [Biggar and Shames, Conjecture 4.11 (v1)](https://arxiv.org/abs/2502.03546v1)

## Answer

**No.** In this game each entry lists the row and column player's payoffs, respectively:

| Row | Column 0 | Column 1 | Column 2 | Column 3 | Column 4 |
|---|---|---|---|---|---|
| 0 | (0,2) | (1,0) | (3,1) | (3,3) | (2,4) |
| 1 | (1,1) | (2,4) | (1,0) | (0,2) | (3,3) |
| 2 | (2,4) | (3,2) | (2,3) | (1,0) | (0,1) |
| 3 | (3,3) | (0,2) | (0,1) | (2,4) | (1,0) |

All 380 ordered pairs of distinct profiles are reachable, yet there is no directed four-cycle. Assuming $2\le m\le n$, the possible dimensions are $3\times n$ for $n\ge8$ and $m\times n$ for $m\ge4$, $n\ge5$. Allowing ties does not change the answer. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/) · [Japanese proof](SOLUTION.md). This result has not been peer reviewed.

## Proof and verification

A second payoff table gives a strict $3\times8$ example. Cloning a row or column and placing its copy immediately above the original in the relevant rankings preserves both properties. Two-row strict games are ruled out by the favorite column in each row. Two finite exclusions, $3\times7$ and $4\times4$, then suffice for minimality. The paper explains how to regenerate and verify their SAT refutations; the repository includes the run logs, not the original proof files.

To check both positive certificates without a SAT solver, run the following in this directory with Python 3. The checker builds the graph, computes its transitive closure and counts all directed four-cycles. [Recorded output](results/verify.txt)

```sh
python3 verify_game.py results/ex_4x5_strong.json results/ex_3x8_strong.json
```
