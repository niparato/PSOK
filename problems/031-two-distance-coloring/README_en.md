# Six-list-coloring the square of a graph of maximum degree four

## Question

Suppose each vertex has a list of six available colors. Can one choose a color from each list so that vertices at distance one or two receive different colors? Equivalently, can one properly color the square $G^2$ from the given lists? The lists may differ from vertex to vertex.

The maximum average degree $\operatorname{mad}(G)$ is the largest average degree of a nonempty subgraph. Cranston, Erman and Škrekovski proved that $\Delta(G)\le4$ and $\operatorname{mad}(G)<22/9$ suffice. How far can the density condition be relaxed without imposing planarity or a girth bound? [Published lemma 2.2, p. 91](https://ajc.maths.uq.edu.au/pdf/59/ajc_v59_p086.pdf#page=6)

## Answer

**For every finite simple graph with maximum degree at most four and maximum average degree at most $42/17$, the square is six-list-colorable.** Relative to the cited lemma, the additional range is $22/9\le\operatorname{mad}(G)\le42/17$. For example, join each pair among three vertices by two paths, of lengths $(2,3)$, $(2,3)$ and $(3,3)$ for the respective pairs. With distinct internal vertices this gives maximum average degree $32/13$, strictly inside the interval. The optimal density threshold remains open. This result is a preprint. [English paper](paper/main.pdf) · [Manuscript files](paper/)

## Proof

In a smallest counterexample, examine paths whose internal vertices have degree two. Whenever a coloring after deletion extends to the original square, the deleted configuration is excluded. At a vertex of degree four the proof bounds the remaining lists on all four incident paths, including cases where several paths reach the same endpoint.

Give vertex $v$ initial charge $17d(v)-42$. The total is nonpositive. The path restrictions allow the vertices of degrees three and four to transfer charge to vertices of degree two until every charge is nonnegative. When there are vertices of degree three, grouping the paths between them forces a positive surplus. In their absence each vertex of degree four retains at least two units. The contradiction also covers equality at $42/17$. [Detailed proof and equality cases](SOLUTION.md)

## Verification

The verifier enumerates endpoint identifications, edges between endpoints and shared neighbors. It checks the square neighborhoods and residual list bounds in 13,567 four-arm boundaries, then checks 14, 217 and 610 labeled charge cases in degrees two, three and four. Checking all 8,191 nonempty vertex subsets of the example gives maximum average degree $32/13$. [Verifier](check.py) · [Reference output](results/run_check.txt)

Run the following command from this directory with Python 3.10 or later. It uses only the standard library.

```sh
python3 check.py
```
