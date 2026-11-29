"""Decide R(T_n') <= r over GF(2) by normalised instances (generalises t6_split.py to any n).

T_n' = f*g mod x^n with deg f, deg g <= n-2. Its projection onto h_0..h_{n-2} is T_{n-1}; the last
output needs Σ_t c_t[n-1] a_t ⊗ b_t = H, H(f, g) = Σ_{p+q=n-1, 1<=p,q<=n-2} f_p g_q. Units u, v of
F2[x]/(x^{n-1}) normalise the T_{n-1} part (case B: a_0 = f_{n-2}, b_1 = g_{n-2}, terms 2.. sorted)
and send H to H∘(M_u, M_v); f <-> g pairs (u, v) with (v, u), so u <= v.

With `strict`, also the constraints that hold when r = R(T_{n-1}) (the T_{n-1} part is then
optimal): no factor of any term is zero, no term has c̄_t = 0 on h_0..h_{n-2}, and terms 2.. are
strictly decreasing (two equal terms would cancel).

  python3 tn_split.py <n> <r> <processes> <log> [strict]
"""
import itertools
import multiprocessing as mp
import sys
import time


def units(m):
    return [(1,) + bits for bits in itertools.product((0, 1), repeat=m - 1)]


def mulmod(p, q, m):
    out = [0] * m
    for i, a in enumerate(p):
        if a:
            for j, b in enumerate(q):
                if b and i + j < m:
                    out[i + j] ^= 1
    return out


def entries(n, u, v):
    m = n - 1  # inputs have m coefficients; the T_{n-1} part has outputs 0..m-1, H is output m
    ent = {(i, j, i + j) for i in range(m) for j in range(m) if i + j < m}
    e = lambda i: [1 if k == i else 0 for k in range(m)]
    H = lambda f, g: sum(f[p] & g[m - p] for p in range(1, m)) % 2
    for i in range(m):
        for j in range(m):
            if H(mulmod(u, e(i), m), mulmod(v, e(j), m)):
                ent.add((i, j, m))
    return ent


def check(n, ent, terms):
    m = n - 1
    got = set()
    for i, j, k in itertools.product(range(m), range(m), range(n)):
        if sum(a[i] & b[j] & c[k] for a, b, c in terms) % 2:
            got.add((i, j, k))
    return got == ent


def solve(job):
    import pycryptosat
    n, iu, iv, r, strict = job
    m = n - 1
    us = units(m)
    ent = entries(n, us[iu], us[iv])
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

    A = [[var() for _ in range(m)] for _ in range(r)]
    B = [[var() for _ in range(m)] for _ in range(r)]
    C = [[var() for _ in range(n)] for _ in range(r)]
    P = {(t, i, j): and2(A[t][i], B[t][j]) for t in range(r) for i in range(m) for j in range(m)}
    for i, j, k in itertools.product(range(m), range(m), range(n)):
        s.add_xor_clause([and2(P[t, i, j], C[t][k]) for t in range(r)], (i, j, k) in ent)
    for vs in (A[0], B[1]):
        for idx, x in enumerate(vs):
            s.add_clause([x] if idx == m - 1 else [-x])
    if strict:
        for t in range(r):
            s.add_clause(A[t])
            s.add_clause(B[t])
            s.add_clause(C[t][:m])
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
        if strict:
            s.add_clause([-eq])  # not equal on every position: strictly smaller
    t0 = time.time()
    sat, sol = s.solve()
    out = f"u {iu} v {iv} {'SAT' if sat else 'UNSAT'} {time.time() - t0:.1f}s"
    if sat:
        bit = lambda vs: [1 if sol[x] else 0 for x in vs]
        terms = [(bit(A[t]), bit(B[t]), bit(C[t])) for t in range(r)]
        terms = [x for x in terms if any(x[0]) and any(x[1]) and any(x[2])]
        out += f" check {check(n, ent, terms)} terms {len(terms)}\n" + "\n".join(
            "   " + " ".join("".join(map(str, w)) for w in t) for t in terms)
    return out


def main():
    n, r, procs, log = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    strict = len(sys.argv) > 5 and sys.argv[5] == "strict"
    k = len(units(n - 1))
    jobs = [(n, a, b, r, strict) for a in range(k) for b in range(a, k)]
    t0 = time.time()
    sat = unsat = 0
    with mp.Pool(procs) as pool, open(log, "a", encoding="utf-8") as f:
        f.write(f"# T{n}' r={r} strict={strict}: {len(jobs)} instances (u <= v)\n")
        f.flush()
        for res in pool.imap_unordered(solve, jobs, chunksize=1):
            f.write(res + "\n")
            f.flush()
            if " SAT " in res.split("\n")[0]:
                sat += 1
            else:
                unsat += 1
    times = [float(l.split()[-1][:-1]) for l in open(log, encoding="utf-8") if l.startswith("u ") and "check" not in l]
    print(f"T{n}' r={r} strict={strict}: {len(jobs)} instances, SAT {sat}, UNSAT {unsat}, "
          f"wall {time.time() - t0:.0f}s, max instance {max(times) if times else 0:.1f}s")


if __name__ == "__main__":
    main()
