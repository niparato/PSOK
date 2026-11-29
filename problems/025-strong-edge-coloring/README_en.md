# Five colors suffice for strong edge-coloring of subcubic planar graphs of girth at least 28

## Question

Two edges must receive different colors if they share a vertex or an edge joins one endpoint of each. For finite simple planar graphs of maximum degree at most three, what girth guarantees a strong edge-coloring with five colors? Girth is the length of a shortest cycle, with infinity assigned to forests. DeOrsey et al. proved that girth at least 30 suffices. [Published Theorem 8(2), p. 5](https://www.combinatorics.org/ojs/index.php/eljc/article/download/v25i3p18/pdf/#page=5)

## Answer

**Girth at least 28 suffices.** Five colors are necessary in this class. Attach a leaf to each of two adjacent vertices of a 28-cycle. The five edges incident with those vertices require distinct colors. The smallest sufficient girth remains open. This result is a preprint. [English paper (PDF)](paper/main.pdf) · [Source and bibliography](paper/)

## Proof

Take the Petersen graph on the two-element subsets of the five colors, joining disjoint subsets. A homomorphism that sends the neighbors of each vertex to distinct neighbors of its image gives a strong edge-coloring. The color of an edge is the unique color missing from both endpoint images.

In a smallest counterexample, we determine which prescribed images at the ends of a path between two degree-three vertices admit an extension. Give each degree-three vertex a charge equal to the total number of internal vertices on its three incident paths. After excluding configurations whose maps always extend, charge can be redistributed so that every vertex of degree three has charge at most 11. With $B$ vertices of degree three and $I$ of degree two, this yields $2I\le 11B$. The average degree is then at least $2+B/(B+I)\ge 28/13$. Euler's formula gives average degree strictly below $28/13$ for every nonempty subgraph of a planar graph of girth at least 28. [Full proof and boundary tables (Japanese)](SOLUTION.md)

## Verification

The checker starts with the 30 directed edges of the Petersen graph and recomputes extension counts and 36 minima using all 900 ordered boundary pairs. It enumerates the 50 possible types with initial charge at least 12 and checks the numerical bounds used to limit the final charge to 11. [Checker](check.py) · [Recorded run](results/run_check.txt)

## Reproduction

Run the following command in this directory using Python 3.10 or later. Only the standard library is required.

```sh
python3 check.py
```
