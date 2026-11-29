"""Hill climbing on MDPs for a long policy-improvement path.

For an MDP (T, R, gamma) the PI-DAG has an edge pi -> pi' whenever pi' switches a non-empty set of
states, each to an action with positive gain under pi (Definition 6 of arXiv 2211.15602v2). Its
longest path (policies ordered by the sum of their values, a linear extension) is the most policies
some PI variant can visit. We perturb (T, R) and keep changes that do not shorten the longest path,
looking for a path through all k^n policies; a hit is re-checked with exact fractions.

  python3 pi_dag.py <n> <k> <steps> <restarts> [seed]
"""
import itertools
import random
import sys
from fractions import Fraction as Fr

import numpy as np


def longest(T, R, gamma, n, k, pols):
    """Length (number of policies) of the longest PI path, the path, and the smallest used gain."""
    V = []
    for pi in pols:
        Tp = np.array([T[s, pi[s]] for s in range(n)])
        Rp = np.array([R[s, pi[s]] for s in range(n)])
        V.append(np.linalg.solve(np.eye(n) - gamma * Tp, Rp))
    V = np.array(V)
    gain = R[None, :, :] + gamma * np.einsum("sat,pt->psa", T, V) - V[:, :, None]  # gain[p, s, a]
    idx = {p: i for i, p in enumerate(pols)}
    order = np.argsort(V.sum(axis=1))
    best = {i: (1, None) for i in range(len(pols))}
    for i in order:  # increasing value: every predecessor of i comes earlier
        pi = pols[i]
        L, _ = best[i]
        opts = [[pi[s]] + [a for a in range(k) if a != pi[s] and gain[i, s, a] > 1e-9] for s in range(n)]
        for choice in itertools.product(*opts):
            if choice == pi:
                continue
            j = idx[choice]
            if best[j][0] < L + 1:
                best[j] = (L + 1, i)
    end = max(best, key=lambda j: best[j][0])
    path, j = [], end
    while j is not None:
        path.append(pols[j])
        j = best[j][1]
    return best[end][0], path[::-1]


def exact_ok(path, T, R, gamma, n, k):
    """Every step switches only states whose new action has positive exact gain."""
    for pi, nxt in zip(path, path[1:]):
        A = [[(1 if i == j else 0) - gamma * T[i][pi[i]][j] for j in range(n)] + [R[i][pi[i]]] for i in range(n)]
        for c in range(n):
            p = next(r for r in range(c, n) if A[r][c] != 0)
            A[c], A[p] = A[p], A[c]
            A[c] = [x / A[c][c] for x in A[c]]
            for r in range(n):
                if r != c and A[r][c] != 0:
                    A[r] = [x - A[r][c] * y for x, y in zip(A[r], A[c])]
        V = [A[i][n] for i in range(n)]
        for s in range(n):
            if nxt[s] != pi[s]:
                a = nxt[s]
                if R[s][a] + gamma * sum(T[s][a][j] * V[j] for j in range(n)) - V[s] <= 0:
                    return False
    return True


def main():
    n, k, steps, restarts = (int(x) for x in sys.argv[1:5])
    seed = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    rng = np.random.default_rng(seed)
    pols = list(itertools.product(range(k), repeat=n))
    gamma = 0.95
    overall = 0
    for r in range(restarts):
        T = rng.dirichlet([1.0] * n, size=(n, k))
        R = rng.normal(0, 1, (n, k))
        L, path = longest(T, R, gamma, n, k, pols)
        for step in range(steps):
            T2, R2 = T.copy(), R.copy()
            s, a = rng.integers(n), rng.integers(k)
            if rng.random() < 0.5:
                T2[s, a] = rng.dirichlet(np.maximum(T2[s, a] * rng.choice([5, 20, 100]), 0.05))
            else:
                R2[s, a] += rng.normal(0, rng.choice([0.01, 0.1, 1.0]))
            L2, path2 = longest(T2, R2, gamma, n, k, pols)
            if L2 >= L:
                T, R, L, path = T2, R2, L2, path2
            if L == len(pols):
                break
        overall = max(overall, L)
        print(f"restart {r}: longest PI path {L} of {len(pols)}", flush=True)
        if L == len(pols):
            Tq = [[[Fr(x).limit_denominator(10**7) for x in row] for row in Ts] for Ts in T]
            for Ts in Tq:
                for row in Ts:
                    row[-1] = 1 - sum(row[:-1])
            Rq = [[Fr(x).limit_denominator(10**7) for x in row] for row in R]
            ok = exact_ok(path, Tq, Rq, Fr(gamma).limit_denominator(100), n, k)
            print("PATH", path)
            print("exact check:", ok)
            print("T", [[[str(x) for x in row] for row in Ts] for Ts in Tq])
            print("R", [[str(x) for x in row] for row in Rq])
            if ok:
                return
    print(f"n={n} k={k}: best longest path {overall} of {len(pols)}")


if __name__ == "__main__":
    main()
