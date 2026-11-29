"""Number of distinct plays of 1-1 for own checkers D on points 1..24 (no bar, no bearing off,
no opponent point in the way).

A play of 1-1 is fixed by the flow f_p = number of unit moves from point p to p-1: the final
counts are D_p - f_p + f_{p+1}, so different flows give different positions, and the blots hit are
the points q with f_{q+1} >= 1, also fixed by the flow. Moving from the top down, a flow is
playable iff f_p <= D_p + f_{p+1} for every p, sum f = 4, f_1 = 0.

  python3 flows.py [seeds]    counts for the two posted positions (RGB archive #867: 2226 and
                               2220) and a random local search
"""
import random
import sys
from functools import lru_cache


def count(D):
    """D[p] for p = 1..24 (D[0] unused). DP from point 24 down over (incoming flow, moves used)."""
    states = {(0, 0): 1}
    for p in range(24, 1, -1):
        nxt = {}
        for (fin, used), c in states.items():
            for f in range(0, min(4 - used, D[p] + fin) + 1):
                key = (f, used + f)
                nxt[key] = nxt.get(key, 0) + c
        states = nxt
    return sum(c for (_, used), c in states.items() if used == 4)


def board(points):
    D = [0] * 25
    for p in points:
        D[p] += 1
    return D


def local_search(seed, steps):
    rng = random.Random(seed)
    D = board(rng.sample(range(2, 25), 15))
    best = count(D)
    for _ in range(steps):
        E = D[:]
        src = rng.choice([p for p in range(2, 25) if E[p]])
        E[src] -= 1
        E[rng.randrange(2, 25)] += 1
        v = count(E)
        if v >= best:
            D, best = E, v
    return best, D


def main():
    zare = board([24, 23, 21, 20, 18, 17, 15, 14, 12, 11, 9, 8, 6, 5, 3])
    print("Zare's position:", count(zare))
    kees = board([3, 5, 7, 9, 11, 13, 15, 17, 18, 19, 20, 21, 22, 23, 24])
    print("van den Doel's position (posted: 2220):", count(kees))
    seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    top = max(local_search(s, 4000) for s in range(seeds))
    print("best local search:", top[0], [p for p in range(24, 0, -1) for _ in range(top[1][p])])


if __name__ == "__main__":
    main()
