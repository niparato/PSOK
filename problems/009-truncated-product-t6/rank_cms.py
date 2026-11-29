"""rank <= r over GF(2) with CryptoMiniSat, giving the Brent equations as native XOR constraints
(Gauss-Jordan elimination inside the solver) instead of Tseitin chains. Same unknowns, same
lexicographic order and the same unit symmetry breaking as rank_sat.py.

  python3 rank_cms.py <kind> <N> <r> [seconds|0] [B] [threads]
"""
import itertools
import os
import sys
import time

import pycryptosat

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rank_sat import check, tensor, unit_fix  # noqa: E402


def main():
    kind, n, r = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    limit = float(sys.argv[4]) if len(sys.argv) > 4 and float(sys.argv[4]) > 0 else None
    sym = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != "-" else None
    threads = int(sys.argv[6]) if len(sys.argv) > 6 else 1
    dims, ent = tensor(kind, n)
    s = pycryptosat.Solver(threads=threads, time_limit=limit) if limit else pycryptosat.Solver(threads=threads)
    nv = [0]

    def var():
        nv[0] += 1
        return nv[0]

    def and2(x, y):
        z = var()
        s.add_clause([-z, x])
        s.add_clause([-z, y])
        s.add_clause([z, -x, -y])
        return z

    A = [[var() for _ in range(dims[0])] for _ in range(r)]
    B = [[var() for _ in range(dims[1])] for _ in range(r)]
    C = [[var() for _ in range(dims[2])] for _ in range(r)]
    P = {(t, i, j): and2(A[t][i], B[t][j]) for t in range(r) for i in range(dims[0]) for j in range(dims[1])}
    nx = 0
    for i, j, k in itertools.product(range(dims[0]), range(dims[1]), range(dims[2])):
        terms = [and2(P[t, i, j], C[t][k]) for t in range(r)]
        s.add_xor_clause(terms, (i, j, k) in ent)
        nx += 1
    first = 0
    if sym:
        fixed, first = unit_fix(sym, dims[0])
        for side, t in fixed:
            vs = (A, B)[side][t]
            for idx, v in enumerate(vs):
                s.add_clause([v] if idx == len(vs) - 1 else [-v])
    def lex_leq(x, y):
        # x <= y lexicographically (x, y: lists of variables, most significant first)
        eq = var()
        s.add_clause([eq])
        for xk, yk in zip(x, y):
            s.add_clause([-eq, -xk, yk])
            nxt = var()
            s.add_clause([-eq, -xk, -yk, nxt])
            s.add_clause([-eq, xk, yk, nxt])
            eq = nxt

    for t in range(first, r - 1):
        lex_leq(A[t + 1] + B[t + 1] + C[t + 1], A[t] + B[t] + C[t])
    if sym == "B" and "swap" in sys.argv[7:]:
        # f <-> g, then exchanging terms 0 and 1, keeps case B and swaps (b_0, a_1)
        lex_leq(B[0], A[1])
    t0 = time.time()
    sat, sol = s.solve()
    dt = time.time() - t0
    status = "SAT" if sat else "UNSAT" if sat is False else "UNKNOWN (limit)"
    print(f"{kind} N={n} r={r} sym={sym}: vars {nv[0]} xors {nx} -> {status} in {dt:.1f}s (cryptominisat, {threads} threads)")
    if sat:
        bit = lambda vs: [1 if sol[v] else 0 for v in vs]
        terms = [(bit(A[t]), bit(B[t]), bit(C[t])) for t in range(r)]
        terms = [x for x in terms if any(x[0]) and any(x[1]) and any(x[2])]
        print(f"  check by expansion: {check(dims, ent, terms)}; nonzero terms {len(terms)}")
        for a, b, c in terms:
            print("  ", "".join(map(str, a)), "".join(map(str, b)), "".join(map(str, c)))


main()
