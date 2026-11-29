"""Exact greedy fictitious play on Rock-Paper-Scissors with "memory" tie-breaking.

Source: Markakis, Santorinaios, "Do Not Discretize, Optimize: Almost Greedy Fictitious Play",
arXiv:2606.12149v1, Section 5: "We conjecture that if the algorithm had memory, then the
tie-breaking where it picks a different best response than the previous iteration converges at
the rate of 1/T with the stepsize sequence eta*_1 = 2/3 and eta*_t = 1/t, t >= 2."

Both players start at Rock. Each round both play a best response (i, j) to the current profile,
and eta_t minimises the duality gap psi((1-eta) z + eta (e_i, e_j)) over [0, 1] (Algorithm 1 with
delta = 0, i.e. Greedy FP). psi(x, y) = max_i (A y)_i - min_j (x^T A)_j is convex and piecewise
linear in eta, so its minimum is found exactly at a breakpoint (Fractions). Ties among best
responses: take one different from the previous round's choice (if the previous choice is not
tied, take the lexicographically first). The run reports eta_t, the gap and t * gap.

  python3 agfp.py <rounds>
"""
import itertools
import sys
from fractions import Fraction as F

A = [[0, -1, 1], [1, 0, -1], [-1, 1, 0]]  # row player's payoff; R, P, S


def Ay(y):
    return [sum(A[i][k] * y[k] for k in range(3)) for i in range(3)]


def xA(x):
    return [sum(x[k] * A[k][j] for k in range(3)) for j in range(3)]


def gap(x, y):
    return max(Ay(y)) - min(xA(x))


def best_eta(x, y, i, j):
    """argmin over [0,1] of the convex PL function psi(z(eta)); returns (eta, value, unique?)."""
    ei = [F(int(k == i)) for k in range(3)]
    ej = [F(int(k == j)) for k in range(3)]
    # psi(eta) = max_k a_k + b_k eta  +  max_l c_l + d_l eta  (both parts linear in eta)
    ay0, ay1 = Ay(y), Ay(ej)
    xa0, xa1 = xA(x), xA(ei)
    lines1 = [(ay0[k], ay1[k] - ay0[k]) for k in range(3)]
    lines2 = [(-xa0[k], -(xa1[k] - xa0[k])) for k in range(3)]
    cand = {F(0), F(1)}
    for (a, b), (c, d) in itertools.combinations(lines1, 2):
        if b != d:
            cand.add((c - a) / (b - d))
    for (a, b), (c, d) in itertools.combinations(lines2, 2):
        if b != d:
            cand.add((c - a) / (b - d))
    cand = sorted(e for e in cand if 0 <= e <= 1)
    f = lambda e: max(a + b * e for a, b in lines1) + max(a + b * e for a, b in lines2)
    vals = [(f(e), e) for e in cand]
    best = min(v for v, _ in vals)
    arg = [e for v, e in vals if v == best]
    return arg[0], best, len(arg) == 1, arg


def choose(scores, prev, maximise):
    target = max(scores) if maximise else min(scores)
    tied = [k for k in range(3) if scores[k] == target]
    count = len(tied)
    if count > 1 and prev in tied:
        tied.remove(prev)
    return tied[0], count


if __name__ == "__main__":
    T = int(sys.argv[1])
    x = [F(1), F(0), F(0)]
    y = [F(1), F(0), F(0)]
    pi = pj = None
    bad = []
    for t in range(1, T + 1):
        i, ni = choose(Ay(y), pi, True)
        j, nj = choose(xA(x), pj, False)
        eta, val, unique, arg = best_eta(x, y, i, j)
        expect = F(2, 3) if t == 1 else F(1, t)
        if eta != expect or not unique:
            bad.append((t, eta, arg))
        x = [(1 - eta) * x[k] + eta * (k == i) for k in range(3)]
        y = [(1 - eta) * y[k] + eta * (k == j) for k in range(3)]
        pi, pj = i, j
        g = gap(x, y)
        if 3 * t * g != 2 or val != g or ni != nj or ni != (1 if t == 1 else 2):
            sys.exit(f"incorrect gap or tie count at round {t}")
        if t <= 12 or t in (100, 1000, 10000, 100000) or t == T:
            print(f"t={t}: BR ({'RPS'[i]},{'RPS'[j]}) ties ({ni},{nj}) eta={eta} unique={unique} "
                  f"gap={g} t*gap={t * g}", flush=True)
    print(f"rounds 1..{T}: eta differs from (2/3, 1/t) or argmin not unique at {len(bad)} rounds"
          + (f", first {bad[:5]}" if bad else ""))
    sys.exit(bool(bad))
