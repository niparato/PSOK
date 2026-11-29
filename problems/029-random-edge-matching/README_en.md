# A 0.56146804856… guarantee for online bipartite matching with random edge arrivals

Each edge of an unknown finite, simple, unweighted bipartite graph arrives at an independent uniform time in $[0,1]$. On seeing the endpoints and time, an algorithm must accept or reject the edge irrevocably and keep a matching. What fraction of a maximum matching can it guarantee in expectation? The optimal fraction remains open.

If $M$ is the output and $\nu(G)$ is the maximum matching size, the algorithm below guarantees

$$
\mathbb E|M|\ge\frac{20421985367039}{36372480000000}\,\nu(G)
=(0.56146804856\ldots)\,\nu(G).
$$

Feng, Li and Yang proved a guarantee of 0.5535 for triangle-free graphs, including bipartite graphs. The minimum in their evaluation before rounding is 0.55351918094…. Our guarantee applies to bipartite graphs and is a preprint result. [Theorem 1.2](https://arxiv.org/pdf/2611.13571v1#page=3) · [Appendix B.3](https://arxiv.org/pdf/2611.13571v1#page=28)

With probability $10/37$, take every edge whose endpoints are free. Otherwise, pass over some eligible early edges and reserve their endpoints for late arrivals. Bipartiteness lets us compare the outcomes for the endpoints and their neighbors when one such edge is reserved or kept. The algorithm needs neither the edge count nor the bipartition when times are visible. A uniform random order suffices if the edge count is known. [English paper (PDF)](paper/main.pdf) · [Paper source](paper/) · [Japanese proof](SOLUTION.md)

The checker compares vertex prices in nine cases and evaluates the first 14 terms of a survival-probability expansion using rational arithmetic. Successive-term inequalities cover the tail. The least certified value occurs at index 6. On nine small graphs, an exact calculation also checks expected matching sizes and the price on each edge. [Checker](check.py) · [Certificate](results/revised.csv) · [Run transcript](results/run.txt)

Run the following commands from this directory with Python 3.10 or later. Both use the standard library. The first reads the certificate. The second also checks the small graphs, regenerates result tables and ends with `PASS`.

```sh
python3 -B paper/verify.py
python3 -B check.py
```
