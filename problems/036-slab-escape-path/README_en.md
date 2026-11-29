# The length of a space curve that escapes every unit slab

A slab is the region between two parallel planes one unit apart. If the starting position and the orientation of the planes are unknown, how long must a path be to guarantee that it reaches a boundary plane?

The width of a curve in a given direction is the difference between its greatest and least projected coordinates. A curve of width less than one in some direction fits inside an open unit slab. A curve of width at least one in every direction reaches a boundary for every placement. Let $m_3$ be the infimum of lengths of such continuous rectifiable curves, with both endpoints free.

## Result

**$m_3\ge D_*>3.8031044$.** The exact optimum remains open. This result has not been peer reviewed. [English paper](paper/main.pdf) · [Source](paper/main.tex)

| Result | Lower bound |
|---|---|
| Ghomi (2018), with the exact planar constant | $\sqrt{9+c^2}=3.7670429787\ldots$ |
| This work | $D_*=3.803105202497708\ldots$ |

Here $c=2.2782916414404\ldots$ is the shortest length of a planar curve with width at least one in every direction. Ghomi states the bound $3.7669$ in Theorem 1.1. The table uses the exact planar constant in the proof on pp. 7–8. [Ghomi's proof](https://arxiv.org/pdf/1605.01144#page=7) · [Adhikari and Pitman on the planar constant](https://doi.org/10.1080/00029890.1989.11972188)

## Proof

Two parallel supporting planes touch the path at four alternating times, giving total variation at least three in their normal direction. In every direction perpendicular to the endpoint displacement, the two endpoints have the same coordinate. The total variation in each of those directions is therefore at least twice the width, hence at least two. Integrating this inequality over suitable planar convex boundaries and using two planar projections of length at least $c$ gives the same 64-term lower bound $D_*$ for every admissible curve. [Proof, Section 2 and Appendix B](SOLUTION.md)

## Verification and reproduction

The independent checker encloses the planar constant, proves that all 64 secant slopes are between zero and $5/8$, and evaluates $D_*$. It also checks a polynomial identity symbolically. Run from this directory. [Independent checker](check.py) · [Output](results/check.txt)

```bash
python3 -m venv .venv
.venv/bin/python -m pip install python-flint==0.9.0 sympy==1.14.0
.venv/bin/python check.py
```

The first command below certifies the strict numerical bound using rational arithmetic. The second checks the projection length of the polygonal path in Appendix A in every direction. Both use only the Python 3.8+ standard library. [Rational checker](slab_lower_bound_certificate.py) · [Output](results/rational.txt) · [Polygonal checker](projection_measure_certificate.py) · [Output](results/projections.txt)

```bash
python3 slab_lower_bound_certificate.py
python3 projection_measure_certificate.py
```
