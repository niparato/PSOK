"""Conjecture 1 of Easlick (arXiv 2610.40321v3): n = 6 is the largest n whose graph G_n has longest
non-transitive cycle (uniform minimal advantage) of length exactly n.

G_n: vertices = n-sided dice with faces in [n] (multisets), edge x -> y iff
W(x, y) = #{(i, j): x_i > y_j} = floor(n^2/2) + 1. The script checks the family up to nmax (default 60) and the fixed paper
examples, in each case checking a cycle of length > n:
  - odd n = 2k+1 >= 9 and even n = 2k >= 14: three families A_t, B_t, C_t (t < k) with
    W(A_t, B_s) = W(B_s, C_r) = W(C_r, A_t) = T_n for all t, s, r, so
    A_0 B_0 C_0 A_1 B_1 C_1 ... C_{k-1} is a cycle of length 3k;
  - n = 7, 8, 10, 12 (and 9, 11): the cycles of length n + 1 printed in the paper (Examplemmas 1, 2).

  python3 check_dice.py [nmax]
"""
import sys


def die(counts, n):
    """counts: dict value -> number of faces; returns the sorted tuple of faces (checks it)."""
    assert all(c >= 0 for c in counts.values()) and sum(counts.values()) == n
    assert all(1 <= v <= n for v, c in counts.items() if c)
    return tuple(sorted(v for v, c in counts.items() for _ in range(c)))


def wins(x, y):
    return sum(1 for a in x for b in y if a > b)


def families(n):
    k = n // 2
    if n % 2:
        A = [{2: 1, 3: 2 * k - 1 - t, 4: t, 7: 1} for t in range(k)]
        B = [{2: k + 1, 5: 1, 7: k - 1 - t, 8: t} for t in range(k)]
        C = [{1: 2, 2: k - 3, 3: 1, 5: k + 1 - t, 6: t} for t in range(k)]
    else:
        A = [{2: 1, 3: 2 * k - 3 - t, 4: t, 9: 2} for t in range(k)]
        B = [{1: k - 2, 2: 1, 5: 2, 7: k - 1 - t, 8: t} for t in range(k)]
        C = [{1: 3, 2: k - 7, 3: 3, 5: k + 1 - t, 6: t} for t in range(k)]
    return [[die(c, n) for c in fam] for fam in (A, B, C)]


PAPER = {
    7: [(1,1,1,3,3,4,7), (2,2,2,2,2,2,6), (1,1,1,3,5,5,5), (1,1,2,2,4,4,4), (1,1,3,3,3,3,3),
        (1,2,2,2,2,6,7), (1,1,1,3,5,5,6), (2,2,2,2,3,4,4)],
    8: [(1,1,1,2,4,6,6,6), (1,1,3,3,3,3,3,5), (2,2,2,2,2,4,4,4), (1,1,1,3,3,3,7,8), (2,2,2,2,2,2,6,7),
        (1,1,1,2,5,5,5,6), (1,2,3,3,4,4,4,4), (1,2,3,3,3,3,3,8), (1,1,2,2,2,7,8,8)],
    9: [(1,1,1,1,3,3,3,3,7), (2,2,2,2,2,2,2,2,6), (1,1,1,1,3,5,5,5,5), (1,1,2,2,2,4,4,4,4),
        (1,1,1,2,3,3,3,3,8), (2,2,2,2,2,2,2,2,7), (1,1,1,1,3,3,6,6,6), (2,2,2,2,2,2,2,4,5),
        (1,1,1,1,3,3,4,5,9), (2,2,2,2,2,2,2,2,8)],
    10: [(1,1,1,1,2,4,4,4,4,4), (1,2,2,3,3,3,3,3,3,3), (1,2,2,2,2,2,2,5,6,6), (1,1,1,1,3,4,4,5,5,5),
         (1,2,2,3,3,3,3,3,3,4), (1,2,2,2,2,2,2,6,6,6), (1,1,1,1,2,5,5,5,5,6), (1,2,2,2,4,4,4,4,4,4),
         (1,3,3,3,3,3,3,3,5,5), (2,2,2,2,2,4,4,4,6,6), (1,1,2,2,2,2,3,5,5,5)],
    11: [(1,1,1,1,2,4,4,4,4,4,4), (1,3,3,3,3,3,3,3,3,3,4), (1,1,2,2,2,2,3,5,5,5,5), (1,1,1,1,2,4,4,4,4,4,5),
         (1,3,3,3,3,3,3,3,3,3,5), (1,1,1,2,2,2,4,5,5,5,5), (1,1,1,1,3,4,4,4,4,4,4), (2,3,3,3,3,3,3,3,3,3,5),
         (2,2,2,2,2,2,4,5,5,5,5), (1,1,2,2,3,4,4,4,4,4,4), (2,3,3,3,3,3,3,3,3,3,4), (2,2,2,2,2,2,3,4,4,5,5)],
    12: [(1,1,1,1,1,2,4,4,4,4,4,4), (1,2,2,2,3,3,3,3,3,3,3,3), (1,1,1,2,2,2,2,2,6,6,6,6), (1,1,1,1,1,2,4,4,4,4,4,5),
         (1,2,3,3,3,3,3,3,3,3,3,3), (1,1,1,2,2,2,2,3,6,6,6,6), (1,1,1,1,1,3,4,4,4,5,5,5), (1,1,1,1,3,3,3,3,3,3,3,4),
         (2,2,2,2,2,2,2,2,2,3,6,6), (1,1,1,1,1,2,5,5,5,5,5,6), (1,2,2,2,2,2,2,4,4,4,4,4), (1,1,1,3,3,3,3,3,3,3,3,6),
         (1,1,1,2,2,2,2,2,5,6,6,6)],
}


def check_cycle(cycle, n):
    t = n * n // 2 + 1
    ok = (len(cycle) > n
          and all(len(d) == n and all(type(v) is int and 1 <= v <= n for v in d) for d in cycle)
          and len({tuple(sorted(d)) for d in cycle}) == len(cycle))
    return ok and all(wins(cycle[i], cycle[(i + 1) % len(cycle)]) == t for i in range(len(cycle)))


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    for n in range(7, 13):
        cyc = PAPER[n]
        if len(cyc) != n + 1 or not check_cycle(cyc, n):
            sys.exit(f"invalid paper cycle for n={n}")
        print(f"n={n}: paper cycle of length {len(cyc)}: ok")
    for n in range(7, nmax + 1):
        if (n % 2 and n >= 9) or (n % 2 == 0 and n >= 14):
            A, B, C = families(n)
            t = n * n // 2 + 1
            allpairs = all(wins(x, y) == t for X, Y in ((A, B), (B, C), (C, A)) for x in X for y in Y)
            cycle = [d for i in range(n // 2) for d in (A[i], B[i], C[i])]
            if not allpairs or len(cycle) != 3 * (n // 2) or not check_cycle(cycle, n):
                sys.exit(f"invalid construction for n={n}")
            print(f"n={n}: families k={n // 2}, all 3k^2 cross pairs at T_n: {allpairs}, "
                  f"cycle length {len(cycle)} (> n: {len(cycle) > n}), cycle ok: True")


if __name__ == "__main__":
    main()
