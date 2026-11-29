# Odd four-coloring at maximum average degree 32/13 without induced five-cycles

## Question

An odd coloring is a proper vertex coloring in which every nonisolated vertex has a color occurring an odd number of times among its neighbors. An induced five-cycle consists of five vertices joined by precisely the five cycle edges. How large can the maximum average degree (the largest average degree of a nonempty subgraph) be while still guaranteeing an odd four-coloring for every finite simple graph with no induced five-cycle?

Wang and Yang characterized all exceptions at maximum average degree at most $22/9$. Each exception has a nontrivial connected component whose blocks are all five-cycles. Each such block induces a five-cycle, so there are no exceptions under the induced-cycle restriction. [Wang and Yang, Theorem 1.5](https://arxiv.org/pdf/2212.06563v2#page=3)

## Answer

Every graph in this class with maximum average degree at most **$32/13$** has an odd four-coloring. This increases the sufficient bound by $2/117$. Five internally disjoint paths of lengths $3,3,3,3,4$ between the same two vertices give a graph of girth six and maximum average degree exactly $32/13$. The optimal threshold is open. The result is a preprint. [English paper](paper/main.pdf) · [Source files](paper/)

## Proof

In a smallest counterexample, consider paths between vertices of degree at least three whose internal vertices have degree two. To restore deleted vertices, protect one odd neighbor color at each surviving nonisolated endpoint by avoiding it on every new neighbor. In particular, two degree-four vertices whose incident paths each have $0,1,3,3$ internal vertices cannot be directly adjacent.

Give each vertex 13 times its degree in initial charge. Transfers to internal vertices and to the degree-four vertices of the specified type leave every vertex with at least 32. The density bound forces equality everywhere. The paths with three internal vertices then form cycles after suppression. Orient each cycle and first color the neighbor immediately preceding each head. The remaining choices ensure an odd color at every vertex. [Full proof in Japanese](SOLUTION.md)

## Verification

The checker enumerates four-color path assignments and all 218 ways of identifying outer endpoints of the arms at two adjacent centers. Integer arithmetic with unbounded degree verifies the minimum charge and the three possible branch types at equality. The checker also examines all 8,191 nonempty vertex subsets of the example, obtaining the claimed maximum average degree and checking the induced-cycle condition. [Checker](check.py) · [Recorded output](results/run_check.txt)

## Reproduction

Run from this problem directory with Python 3.10 or later.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install z3-solver
.venv/bin/python check.py
```
