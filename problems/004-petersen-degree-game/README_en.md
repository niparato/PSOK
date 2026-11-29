# The 1-degree game on the Petersen graph

## Question

Maker and Breaker alternately take one free edge, Maker first. Can Maker take all three edges at a vertex before Breaker takes at least one at every vertex? [Győrffy, Observation 10](https://arxiv.org/abs/2608.11007v1) conjectures that Maker wins on the Petersen graph.

## Answer

**Maker can force a win by her sixth move, but not by her fifth.** A search using edge masks decides the winner in 105,074 cached positions. A separate search using tuples of edge owners computes the time to win by minimizing over Maker's choices and maximizing over Breaker's replies. [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/). This result has not been peer reviewed.

## Verification and reproduction

Run both searches from this directory with Python 3 (standard library only):

```sh
python3 degree_game.py
python3 check.py
```

The [winner log](results/run_degree_game.txt) also reproduces the known outcomes on five comparison graphs. The [move-count log](results/run_check.txt) gives a Breaker win on the cube and a five-move Maker win on the Möbius ladder with ten vertices.
