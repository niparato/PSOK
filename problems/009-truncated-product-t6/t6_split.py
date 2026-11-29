"""Decide R(T6') <= 11 over GF(2) by 136 normalised SAT instances (T6' = f*g mod x^6 with
deg f, deg g <= 4; R(T6) >= R(T6') + 2 by the lemma in verdict.md).

Projecting a decomposition of T6' of length 11 onto the outputs h_0..h_4 gives a decomposition of
T5 (= f*g mod x^5) of length 11 = R(T5), and the extra output needs
    Σ_t c_t[5] a_t ⊗ b_t = H,   H(f, g) = f1 g4 + f2 g3 + f3 g2 + f4 g1.
For units u, v of F2[x]/(x^5), (a_t∘M_u, b_t∘M_v, M_uv^-1 c̄_t) is again a T5 decomposition and the
same bits c_t[5] give H∘(M_u, M_v). Choosing u, v as in the case-B normalisation of T5
(rank_sat.unit_fix) gives: R(T6') <= 11 iff for some (u, v) the tensor [T5 ; H∘(M_u, M_v)] has a
length-11 decomposition with a_0 = f_4, b_1 = g_4 and terms 2.. sorted. Swapping f and g maps
instance (u, v) to (v, u), so u <= v suffices.

  python3 t6_split.py <processes> <log> [r] [pairs: a,b a,b ...]   (default: all 136 pairs)
"""
import itertools
import multiprocessing as mp
import sys
import time

N = 5  # T5 part; inputs of degree <= 4


def units():
    return [(1,) + bits for bits in itertools.product((0, 1), repeat=N - 1)]


def mulmod(p, q):
    out = [0] * N
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                if b and i + j < N:
                    out[i + j] ^= 1
    return out


def H(f, g):
    return sum(f[p] & g[5 - p] for p in range(1, 5)) % 2


def Huv(u, v):
    """H∘(M_u, M_v) as a 5×5 matrix: entry (i, j) = H(u x^i, v x^j)."""
    e = lambda i: [1 if k == i else 0 for k in range(N)]
    return [[H(mulmod(u, e(i)), mulmod(v, e(j))) for j in range(N)] for i in range(N)]


def entries(u, v):
    ent = {(i, j, i + j) for i in range(N) for j in range(N) if i + j < N}
    h = Huv(u, v)
    ent |= {(i, j, N) for i in range(N) for j in range(N) if h[i][j]}
    return ent


def check(ent, terms):
    got = set()
    for i, j, k in itertools.product(range(N), range(N), range(N + 1)):
        if sum(a[i] & b[j] & c[k] for a, b, c in terms) % 2:
            got.add((i, j, k))
    return got == ent


def solve(job):
    import pycryptosat
    (iu, iv, r) = job
    us = units()
    u, v = us[iu], us[iv]
    ent = entries(u, v)
    dims = (N, N, N + 1)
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

    A = [[var() for _ in range(dims[0])] for _ in range(r)]
    B = [[var() for _ in range(dims[1])] for _ in range(r)]
    C = [[var() for _ in range(dims[2])] for _ in range(r)]
    P = {(t, i, j): and2(A[t][i], B[t][j]) for t in range(r) for i in range(N) for j in range(N)}
    for i, j, k in itertools.product(range(N), range(N), range(N + 1)):
        s.add_xor_clause([and2(P[t, i, j], C[t][k]) for t in range(r)], (i, j, k) in ent)
    for vs in (A[0], B[1]):  # case B: a_0 = f_4, b_1 = g_4
        for idx, x in enumerate(vs):
            s.add_clause([x] if idx == N - 1 else [-x])
    for t in range(2, r - 1):
        x, y = A[t + 1] + B[t + 1] + C[t + 1], A[t] + B[t] + C[t]
        eq = var()
        s.add_clause([eq])
        for xk, yk in zip(x, y):
            s.add_clause([-eq, -xk, yk])
            nxt = var()
            s.add_clause([-eq, -xk, -yk, nxt])
            s.add_clause([-eq, xk, yk, nxt])
            eq = nxt
    t0 = time.time()
    sat, sol = s.solve()
    out = f"u {iu} v {iv} {'SAT' if sat else 'UNSAT'} {time.time() - t0:.1f}s"
    if sat:
        bit = lambda vs: [1 if sol[x] else 0 for x in vs]
        terms = [(bit(A[t]), bit(B[t]), bit(C[t])) for t in range(r)]
        terms = [x for x in terms if any(x[0]) and any(x[1]) and any(x[2])]
        out += f" check {check(ent, terms)} terms {len(terms)}\n" + "\n".join(
            "   " + " ".join("".join(map(str, w)) for w in t) for t in terms)
    return out


def main():
    procs, log = int(sys.argv[1]), sys.argv[2]
    r = int(sys.argv[3]) if len(sys.argv) > 3 else 11
    pairs = [tuple(map(int, p.split(","))) for p in sys.argv[4:]] or [(a, b) for a in range(16) for b in range(a, 16)]
    jobs = [(a, b, r) for a, b in pairs]
    t0 = time.time()
    sat = unsat = 0
    with mp.Pool(procs) as pool, open(log, "a", encoding="utf-8") as f:
        f.write(f"# T6' r={r}: {len(jobs)} instances (u <= v)\n")
        f.flush()
        for res in pool.imap_unordered(solve, jobs, chunksize=1):
            f.write(res + "\n")
            f.flush()
            if " SAT " in res.split("\n")[0]:
                sat += 1
                print(res, flush=True)
            else:
                unsat += 1
            if (sat + unsat) % 10 == 0:
                print(f"{sat + unsat}/{len(jobs)} instances, SAT {sat} ({time.time() - t0:.0f}s)", flush=True)
    print(f"T6' r={r}: {len(jobs)} instances, SAT {sat}, UNSAT {unsat} ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
