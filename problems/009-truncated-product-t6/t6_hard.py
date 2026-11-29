"""Solve the t6_split.py instances that t6_reduce2.py could not refute, with the extra constraint
that no other normalisation of the same decomposition lands in a refuted pair.

A decomposition of T6' (11 terms) is normalised in instance (u, v) by two different terms t1, t2
with a_{t1}[4] = b_{t2}[4] = 1. In the coordinates of instance (u, v), a form α with α[4] = 1 is
e4* ∘ M_w with w = (1, α3, α2, α1, α0), and normalising with that term instead gives the pair
(u w^-1, v) (likewise on the b side). If any choice of t1 != t2 gives a refuted pair, that refuted
instance would have a solution: impossible. So instance (u, v) may require: for all t1 != t2, all
such α, β with a_{t1} = α, b_{t2} = β, the pair (u w_α^-1, v w_β^-1) (ordered by the f <-> g swap)
is not refuted. With only proven refutations this is valid whatever is still unknown.

  python3 t6_hard.py <processes> <log> <reduce2 logs: a;b;c> [hard=logs a;b] <pairs a,b ... | @file>
"""
import itertools
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tn_split import entries, mulmod, units  # noqa: E402

from t6_reduce2 import read_subresults, subkeys

N, R = 5, 11
US = units(N)
INDEX = {u: i for i, u in enumerate(US)}


def inverse(w):
    for z in US:
        if mulmod(w, list(z), N) == [1, 0, 0, 0, 0]:
            return list(z)
    raise ValueError


def refuted_pairs(logs):
    return {p for p, results in read_subresults(logs).items()
            if results.keys() == subkeys(p) and not any(results.values())}


def hard_unsat(logs):
    """Pairs already shown UNSAT by this script (also proven, so also usable as refuted)."""
    out = set()
    for path in logs:
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                p = line.split()
                if len(p) > 4 and p[0] == "u" and p[4] == "UNSAT":
                    out.add((int(p[1]), int(p[3])))
    return out


def solve(arg):
    import pycryptosat
    iu, iv, refuted = arg
    u, v = list(US[iu]), list(US[iv])
    ent = entries(6, US[iu], US[iv])
    s = pycryptosat.Solver(threads=1)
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

    A = [[var() for _ in range(N)] for _ in range(R)]
    B = [[var() for _ in range(N)] for _ in range(R)]
    C = [[var() for _ in range(N + 1)] for _ in range(R)]
    P = {(t, i, j): and2(A[t][i], B[t][j]) for t in range(R) for i in range(N) for j in range(N)}
    for i, j, k in itertools.product(range(N), range(N), range(N + 1)):
        s.add_xor_clause([and2(P[t, i, j], C[t][k]) for t in range(R)], (i, j, k) in ent)
    for vs in (A[0], B[1]):
        for idx, x in enumerate(vs):
            s.add_clause([x] if idx == N - 1 else [-x])
    for t in range(2, R - 1):
        x, y = A[t + 1] + B[t + 1] + C[t + 1], A[t] + B[t] + C[t]
        eq = var()
        s.add_clause([eq])
        for xk, yk in zip(x, y):
            s.add_clause([-eq, -xk, yk])
            nxt = var()
            s.add_clause([-eq, -xk, -yk, nxt])
            s.add_clause([-eq, xk, yk, nxt])
            eq = nxt
    # indicator [form of term t = α] for the 16 forms with coefficient 1 on index 4
    forms = [list(bits) + [1] for bits in itertools.product((0, 1), repeat=N - 1)]

    def indicator(vs, form):
        z = var()
        lits = [x if b else -x for x, b in zip(vs, form)]
        for l in lits:
            s.add_clause([-z, l])
        s.add_clause([z] + [-l for l in lits])
        return z

    IA = [[indicator(A[t], f) for f in forms] for t in range(R)]
    IB = [[indicator(B[t], f) for f in forms] for t in range(R)]
    unit_of = lambda f: [1, f[3], f[2], f[1], f[0]]  # α = e4* ∘ M_w
    pair_of = {}
    for fa, a in enumerate(forms):
        ua = INDEX[tuple(mulmod(u, inverse(unit_of(a)), N))]
        for fb, b in enumerate(forms):
            vb = INDEX[tuple(mulmod(v, inverse(unit_of(b)), N))]
            pair_of[fa, fb] = (min(ua, vb), max(ua, vb))
    banned = 0
    for t1 in range(R):
        for t2 in range(R):
            if t1 == t2:
                continue
            for (fa, fb), p in pair_of.items():
                if p in refuted:
                    s.add_clause([-IA[t1][fa], -IB[t2][fb]])
                    banned += 1
    t0 = time.time()
    sat, sol = s.solve()
    if sat is None:
        raise RuntimeError("solver did not decide this parent")
    out = f"u {iu} v {iv} {'SAT' if sat else 'UNSAT'} {time.time() - t0:.1f}s (refuted pairs used {len(refuted)}, banned combinations {banned})"
    if sat:
        bit = lambda vs: "".join("1" if sol[x] else "0" for x in vs)
        out += "\n" + "\n".join(f"   {bit(A[t])} {bit(B[t])} {bit(C[t])}" for t in range(R))
    return out


def main():
    procs, log = int(sys.argv[1]), sys.argv[2]
    refuted = refuted_pairs(sys.argv[3].split(";"))
    rest = sys.argv[4:]
    if rest and rest[0].startswith("hard="):
        refuted |= hard_unsat(rest[0][5:].split(";"))
        rest = rest[1:]
    items = []
    for p in rest:  # "a,b", or "@file" with one "a,b" per line
        items += open(p[1:]).read().split() if p.startswith("@") else [p]
    pairs = [tuple(map(int, p.split(","))) for p in items]
    print(f"{len(refuted)} pairs proven refuted; solving {pairs}", flush=True)
    with mp.Pool(procs) as pool, open(log, "a", encoding="utf-8") as f:
        for res in pool.imap_unordered(solve, [(a, b, refuted) for a, b in pairs], chunksize=1):
            f.write(res + "\n")
            f.flush()
            print(res.split("\n")[0], flush=True)


if __name__ == "__main__":
    main()
