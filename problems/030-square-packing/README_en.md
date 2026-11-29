# Packing 4,829 unit squares in a square

How small can a square be if it contains 4,829 unit squares? Each square may rotate independently. Boundaries may touch, and interiors must be disjoint. Write $s(4829)$ for the minimum side length.

| Number of squares | Previous tabulated upper bound | New upper bound |
|---:|---:|---:|
| 4,829 | $69.88243528$ | $s(4829)\le S<69.87930796051681$ |

Karimi’s union table of 25 November 2026 selects the V5 packing. The unrounded geometric side for its parameters is $99862/1429=69.8824352694\ldots$. The new side $S$ exceeds $69.87930796051680$ and improves the unrounded side by more than $0.00312730$. The exact minimum remains open. This result is a preprint. [Union table](https://doi.org/10.5281/zenodo.24519059) · [V5 parameters](https://doi.org/10.5281/zenodo.23664800)

## Construction and verification

A $59\times59$ grid occupies the upper left. Two tilted strips add 616 squares below and 732 on the right. A root of a quartic fixes the tilt so that the longest row of the right strip reaches the container wall. Exact coordinates give containment and separation for every row. [Paper (PDF)](paper/main.pdf) · [Paper source](paper/main.tex) · [Coordinate formulas and proof](SOLUTION.md) · [All centers](results/coordinates.csv)

An independent check of the coordinate table verifies containment of all 4,829 squares. A unit grid separates 11,634,667 of the 11,657,206 pairs. For the remaining 22,539 pairs, the checker proves separation along at least one of four axes. Polynomial remainders certify equality at contact. [Checker](check.py) · [Summary](results/check.txt) · [Block totals](results/blocks.jsonl)

Run the following command in this directory with Python 3. It uses the standard library, regenerates the block totals and prints the pair counts and the enclosure for $S$.

```sh
python3 -B check.py
```
