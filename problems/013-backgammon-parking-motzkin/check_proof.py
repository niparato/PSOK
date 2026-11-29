"""Numerical check of every step of the proof of Q(k, m) = sum_j c(k-1, j) T(n-j, k-j).

f(t; w): number of lists yielding one fixed state with prefix w (the cars before the first hole).
Lemma 1 says this number is common to the individual states with that prefix, not their sum.
  (1) Lemma 1: f(t; w) from recurrences (A)/(B) equals N(sigma) of backward.py for random sigma
  (2) Lemma 2: f(t; 1..q) = c(t, q)
  (3) (P1), (P2) with G(k, d, l) = f(k+d+l+1; 1..k, k+d+1, k+d+l+1 .. k+d+2)
  (4) (M1), (M2) for the path counts, and Q = Q~, G = G~
  (5) the coefficients b_k with Q(k, m) = sum_{i=1}^{2k} b_k(i) M_{m+i}
  (6) the formula against the counts saved by the forward enumeration and by backward.py

  python3 check_proof.py [forward-count-file backward-count-file]
"""
import os
import random
import re
import sys
from functools import lru_cache
from math import comb

from backward import N


def c(r, j):
    """Catalan triangle: U/D paths with r U and j D never below 0."""
    if j < 0 or j > r:
        return 0
    return (r - j + 1) * comb(r + j, j) // (r + 1)


@lru_cache(maxsize=None)
def T(L, h):
    """Motzkin paths of length L from height h to 0."""
    if h < 0:
        return 0
    if L == 0:
        return 1 if h == 0 else 0
    return T(L - 1, h - 1) + T(L - 1, h) + T(L - 1, h + 1)


@lru_cache(maxsize=None)
def f(t, w):
    if t == 0:
        return 1
    if t not in w:  # (A)
        return sum(f(t - 1, w[:q]) for q in range(len(w) + 1))
    s = w.index(t)  # 0-based position of car t in the prefix; (B)
    total = sum(f(t - 1, w[:q]) for q in range(s + 1))
    for q in range(s + 1, len(w)):
        total += f(t - 1, w[:s] + (w[q],) + w[s + 1:q])
    return total


def Q(k, m):
    return f(k + m, tuple(range(1, k + 1)) + tuple(range(k + m, k, -1)))


def G(k, d, l):
    return f(k + d + l + 1, tuple(range(1, k + 1)) + (k + d + 1,) + tuple(range(k + d + l + 1, k + d + 1, -1)))


def Qt(k, m):
    if k == 0:
        return T(m, 0)
    return sum(c(k - 1, j) * T(k + m - j, k - j) for j in range(k))


def Gt(k, d, l):
    return sum(c(k + d, j) * T(k + 1 + l - j, k + 1 - j) for j in range(k + 1))


def prefix(sig):
    e = sig.index(0) if 0 in sig else len(sig)
    return tuple(sig[:e])


def motzkin_coeffs(k):
    """b[i - 1] = b_k(i). T(L, h) = P_h(E) M_L with P_0 = 1, P_1 = E - 1,
    P_{h+1} = (E - 1) P_h - P_{h-1} (E shifts L), from T(L+1, h) = T(L, h+1) + T(L, h) + T(L, h-1)."""
    P = [[1], [-1, 1]]
    while len(P) <= k:
        nxt = [0] * (len(P[-1]) + 1)
        for i, x in enumerate(P[-1]):
            nxt[i + 1] += x
            nxt[i] -= x
        for i, x in enumerate(P[-2]):
            nxt[i] -= x
        P.append(nxt)
    b = [0] * (2 * k + 1)
    for j in range(k):  # c(k-1, j) T(k+m-j, k-j) adds P_{k-j}[i] to M_{m + k-j+i}
        for i, x in enumerate(P[k - j]):
            b[k - j + i] += c(k - 1, j) * x
    assert b[0] == 0
    return b[1:]


def file_values(path):
    """(n, k, count) from bgpark output ('  k=K: |O^-1(..)| = V') or backward.py ('n=N: k=K:V ..')."""
    out, n = [], None
    for line in open(path):
        mn = re.match(r"n=(\d+):", line)
        if mn:
            n = int(mn.group(1))
            out += [(n, int(k), int(v)) for k, v in re.findall(r"k=(\d+):(\d+)", line)]
        mk = re.match(r"\s+k=(\d+): \|O\^-1\(.*\)\| = (\d+)", line)
        if mk:
            out.append((n, int(mk.group(1)), int(mk.group(2))))
    return out


def main():
    rng = random.Random(7)
    # (1) Lemma 1 on random partial outcomes reachable or not
    bad = 0
    for _ in range(3000):
        n = rng.randint(1, 8)
        t = rng.randint(0, n)
        spots = rng.sample(range(n), t)
        sig = [0] * n
        for car, sp in enumerate(spots, start=1):
            sig[sp] = car
        sig = tuple(sig)
        bad += N(sig) != f(t, prefix(sig))
    print("Lemma 1 (f(t; prefix) = N(sigma)), 3000 random states: mismatches", bad)
    # (2) Lemma 2
    ok2 = all(f(t, tuple(range(1, q + 1))) == c(t, q) for t in range(0, 12) for q in range(0, t + 1))
    print("Lemma 2 (f(t; 1..q) = c(t, q)), t <= 11:", ok2)
    # (3) (P1), (P2) and G(k, 0, l) = Q(k+1, l), G(0, d, l) = Q(1, l)
    ok_p1 = all(Q(k, m + 1) == c(k + m + 1, k) + sum(G(k, m - 1 - l, l) for l in range(m))
                for k in range(0, 6) for m in range(0, 7))
    ok_p2 = all(G(k, d, l) - G(k, d - 1, l) == G(k - 1, d + 1, l)
                for k in range(1, 5) for d in range(1, 5) for l in range(0, 5))
    ok_g = all(G(k, 0, l) == Q(k + 1, l) for k in range(0, 5) for l in range(0, 6)) and \
        all(G(0, d, l) == Q(1, l) for d in range(0, 5) for l in range(0, 6))
    print("(P1):", ok_p1, " (P2):", ok_p2, " G(k,0,l)=Q(k+1,l), G(0,d,l)=Q(1,l):", ok_g)
    # (4) (M1), (M2) and the final identities
    ok_m1 = all(Qt(k, m + 1) == c(k + m + 1, k) + sum(Gt(k, m - 1 - l, l) for l in range(m))
                for k in range(0, 8) for m in range(0, 10))
    ok_m2 = all(Gt(k, d, l) - Gt(k, d - 1, l) == Gt(k - 1, d + 1, l)
                for k in range(1, 7) for d in range(1, 7) for l in range(0, 7))
    ok_q = all(Q(k, m) == Qt(k, m) for k in range(0, 7) for m in range(0, 8))
    ok_gg = all(G(k, d, l) == Gt(k, d, l) for k in range(0, 4) for d in range(0, 4) for l in range(0, 5))
    print("(M1):", ok_m1, " (M2):", ok_m2, " Q = Q~:", ok_q, " G = G~:", ok_gg)
    # (5) Motzkin-number form, n = k + m
    ok_b = True
    for k in range(1, 10):
        b = motzkin_coeffs(k)
        ok_b &= all(Qt(k, m) == sum(b[i - 1] * T(m + i, 0) for i in range(1, 2 * k + 1)) for m in range(0, 15))
        if k <= 6:
            print(f"k={k}: count = " + " ".join(f"{x:+d}*M(n{i - k:+d})" for i, x in enumerate(b, start=1) if x))
    print("Motzkin form = path formula for k <= 9, m <= 14:", ok_b)
    # (6) saved counts
    ok = all((bad == 0, ok2, ok_p1, ok_p2, ok_g, ok_m1, ok_m2, ok_q, ok_gg, ok_b))
    paths = sys.argv[1:] or ["results/run_n1_11.txt", "results/run_backward_19.txt"]
    if len(paths) != 2:
        sys.exit("expected the forward and backward count files, in that order")
    for path, limit in zip(paths, (11, 19)):
        vals = file_values(path)
        keys = [(n, k) for n, k, _ in vals]
        expected = {(n, k) for n in range(1, limit + 1) for k in range(n)}
        if set(keys) != expected or len(keys) != len(expected):
            sys.exit(f"{os.path.basename(path)}: missing, unexpected, or duplicate (n,k)")
        bad = [(n, k, v) for n, k, v in vals if Qt(k, n - k) != v]
        print(f"{os.path.basename(path)}: {len(vals)} counts (n <= {max(n for n, _, _ in vals)}), mismatches {len(bad)}")
        ok &= not bad
    if not ok:
        sys.exit("verification failed")


if __name__ == "__main__":
    main()
