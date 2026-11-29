"""Exact maximum over D (at most 15 checkers on points 2..24, opponent nowhere in the way) of the
number of distinct 1-1 plays, by a Pareto DP from point 24 down.

State after deciding the flows of points 24..p: the vector N over keys (f_p, used) with
0 <= f_p <= used <= 4 (number of partial flows). The final count is a nonnegative linear function
of N for any choice of the lower points, so a vector that is componentwise <= another one that
used no more checkers can be dropped.

  python3 pareto.py
"""
import time

KEYS = [(f, u) for u in range(5) for f in range(u + 1)]
IDX = {k: i for i, k in enumerate(KEYS)}


def step(vec, d):
    out = [0] * len(KEYS)
    for i, c in enumerate(vec):
        if c:
            fin, used = KEYS[i]
            for f in range(0, min(4 - used, d + fin) + 1):
                out[IDX[(f, used + f)]] += c
    return tuple(out)


def prune(cands):
    """cands: list of (budget, vec). Keep the ones not dominated (budget <= and vec >=)."""
    cands = sorted(set(cands), key=lambda bv: (bv[0], [-x for x in bv[1]]))
    kept = []
    for b, v in cands:
        if any(kb <= b and all(x >= y for x, y in zip(kv, v)) for kb, kv in kept):
            continue
        kept.append((b, v))
    return kept


def main():
    start = [0] * len(KEYS)
    start[IDX[(0, 0)]] = 1
    front = [(0, tuple(start))]
    t0 = time.time()
    for p in range(24, 1, -1):
        cands = [(b + d, step(v, d)) for b, v in front for d in range(0, min(4, 15 - b) + 1)]
        front = prune(cands)
        print(f"point {p}: {len(cands)} candidates, {len(front)} kept, {time.time() - t0:.1f} s", flush=True)
    best = max(sum(v[IDX[(f, 4)]] for f in range(5)) for _, v in front)
    print("maximum number of distinct 1-1 plays:", best)


if __name__ == "__main__":
    main()
