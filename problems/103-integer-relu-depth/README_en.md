# Uniform refutation for shape-promised integer ReLU networks

## Question

Dimitrios Myrisiotis, A Witnessing Duality for ReLU Network Depth, arXiv:2610.38281v2, Section 1.5, Open Problem 1. See the exact quotation in [SOLUTION.md](SOLUTION.md).

## Answer and method

For the source problem with $n\ge3$ and $k\le\lfloor\log_2(n-1)\rfloor$, a uniform polynomial-time refuter makes at most $2n+2$ evaluations when the zero-bias function is convex or concave separately on every coordinate-maximum cone. The integer-depth obstruction and lattice-polytope parity method are due to Haase, Hertrich and Loho; the source asks for a uniform search algorithm. See the detailed argument in [SOLUTION.md](SOLUTION.md) and the short paper in [paper/](paper/).

## Reproduction and checks

Run `py -3.12 check.py` from this folder. The rerun completed: cone grids, lattice parity samples, 450 exhaustive small candidates, tournaments at depths 1 through 5 with and without biases, and the off-promise probe limitation. See [results/check.txt](results/check.txt). The outside review found no gap and searched earlier work. The separately written checker in [check/](check/) shares no code with check.py. It checks refutation of 675 promised networks, 3,666 layerwise bias bounds, maximum circuits and cone identities at 10,880 rational grid points, lattice-polytope parity rules on 22,791 planar pairs and 35 four-dimensional pairs, and 13 values of the limitation network G, all exactly. Run `py -3.12 check/independent_check.py`; `--mutate` catches three deliberately incorrect refuters and exits nonzero. See [results/independent_check.txt](results/independent_check.txt).

## Limitations

This is a partial result, not a resolution of the full source question. It has not been peer reviewed by a person.
