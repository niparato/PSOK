# The length of an opaque set for an equilateral triangle

## Question

How much length does it take to meet every line that intersects a closed equilateral triangle of side one? Such a set is called an opaque set, or barrier. Its pieces may be disconnected and may extend outside the triangle. The classical lower bound is half the perimeter, $3/2$.

## Answer

| Barrier model | Lower bound on length |
|---|---:|
| Izumi, countable families of rectifiable curves | $3/2+5\times 10^{-13}$ |
| This paper, sets measurable for one-dimensional Hausdorff measure | $3/2+1/5060=7591/5060=1.500197628458498\ldots$ |

For a barrier of finite length, its countably rectifiable part alone satisfies the new bound. The exact infimum is open. This result is a preprint. [Izumi, Theorem 1](https://arxiv.org/pdf/1509.03846#page=9) · [English paper (PDF)](paper/main.pdf) · [Paper sources](paper/)

## Proof

In every direction the barrier's projection covers the triangle's projection. If the barrier length is close to $3/2$, little projected length can be counted twice. Parts of the barrier near opposite ends of a side must reverse their projected order as the direction turns. Their shadows necessarily overlap. Adding the forced overlap for the three sides yields the bound. [Full proof in Japanese](SOLUTION.md)

## Verification and reproduction

The checker reconstructs six vertices from the half-planes defining the two regions near the endpoints of a side. It checks the order of the shadows, containment in a disk, and all seven final inequalities using exact fractions. From this directory run the following command with Python 3. No additional packages are required. [Checker](check.py) · [Recorded output](results/check.txt)

```sh
python3 check.py
```
