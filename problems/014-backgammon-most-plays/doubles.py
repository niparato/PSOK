"""Exact maximum number of distinct plays of d-d for d = 1..6 (no bar, no bearing off, no
opponent point in the way), as in pareto.py.

With d-d a move takes a checker from p to p - d, so the points split into the chains
r, r + d, r + 2d, ... (r = 1..d); the lowest point of a chain cannot move. A play is fixed by its
flows, chain by chain, and the number of plays is the z^4 coefficient of the product of the chain
polynomials sum_s (number of flows with s moves) z^s. Every coefficient enters with a nonnegative
weight, so Pareto pruning over (checkers used, coefficients) keeps the maximum.

  python3 doubles.py
"""
from pareto import IDX, KEYS, prune, step


def chain_polys(L):
    """Pareto set of (checkers, (c_0..c_4)) for a chain of L points (L - 1 movable)."""
    start = [0] * len(KEYS)
    start[IDX[(0, 0)]] = 1
    front = [(0, tuple(start))]
    for _ in range(L - 1):
        cands = [(b + d, step(v, d)) for b, v in front for d in range(0, min(4, 15 - b) + 1)]
        front = prune(cands)
    return prune([(b, tuple(sum(v[IDX[(f, s)]] for f in range(s + 1)) for s in range(5))) for b, v in front])


def times(p, q):
    return tuple(sum(p[i] * q[s - i] for i in range(s + 1)) for s in range(5))


def best(d):
    lengths = [len(range(r, 25, d)) for r in range(1, d + 1)]
    front = [(0, (1, 0, 0, 0, 0))]
    for L in lengths:
        polys = chain_polys(L)
        front = prune([(b1 + b2, times(p1, p2)) for b1, p1 in front for b2, p2 in polys if b1 + b2 <= 15])
    return max(p[4] for _, p in front), lengths


def main():
    for d in range(1, 7):
        value, lengths = best(d)
        print(f"{d}-{d}: chains of {lengths} points, maximum {value} plays", flush=True)


if __name__ == "__main__":
    main()
