"""Second-level normalisation for the T''(u, v) of t6_reduce.py.

T''(u, v) (4 x 4 x 6) is [T4 ; E4 ; E5] with T4 = f*g mod x^4 on outputs h_0..h_3 and two more
bilinear forms on deg <= 3 inputs: E4 = f1g3 + f2g2 + f3g1 and E5 = H∘(M_u, M_v) restricted. A
9-term decomposition of T''(u, v) projects onto a T4 decomposition, which the case-B argument
normalises with units u', v' of F2[x]/(x^4) (a_0 = f_3, b_1 = g_3, terms 2.. sorted) while E4, E5
become E∘(M_u', M_v'). So T''(u, v) has rank <= 9 iff one of the 64 normalised sub-instances
(u', v') is SAT (u' <= v' when u = v, by the f <-> g swap).

  python3 t6_reduce2.py <processes> <log> [skip=a,b;a,b | pairs a,b ...] [part=k/m] [resume=log1;log2]

part=k/m keeps every m-th pair from the k-th (to share the pairs between machines); resume= skips
the sub-instances already logged in the given logs and counts their results.
"""
import itertools
import multiprocessing as mp
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tn_split import entries, mulmod, units  # noqa: E402

M = 4


def subkeys(pair):
    a, b = pair
    return {(c, d) for c in range(8) for d in range(8) if a < b or c <= d}


def read_subresults(logs):
    import re
    subs = {}
    for path in logs:
        for line in open(path, encoding="utf-8"):
            if not line.startswith("("):
                continue
            m = re.fullmatch(r"\((\d+), (\d+)\) \((\d+), (\d+)\) (UNSAT|SAT) [\d.]+s", line.strip())
            if not m:
                raise ValueError(f"invalid sub-result: {line!r}")
            a, b, c, d = map(int, m.groups()[:4])
            if not (0 <= a <= b < 16 and (c, d) in subkeys((a, b))):
                raise ValueError(f"invalid sub-key: {line!r}")
            parent = subs.setdefault((a, b), {})
            sat = m[5] == "SAT"
            if parent.setdefault((c, d), sat) != sat:
                raise ValueError(f"inconsistent sub-result: {line!r}")
    return subs


def extra_forms(u, v):
    """E4, E5 of T''(u, v) as 4x4 0/1 matrices."""
    ent = entries(6, u, v)
    return [[[1 if (i, j, k) in ent else 0 for j in range(M)] for i in range(M)] for k in (4, 5)]


def transform(E, u2, v2):
    e = lambda i: [1 if k == i else 0 for k in range(M)]
    out = []
    for F in E:
        G = [[0] * M for _ in range(M)]
        for i in range(M):
            fi = mulmod(u2, e(i), M)
            for j in range(M):
                gj = mulmod(v2, e(j), M)
                G[i][j] = sum(fi[p] & gj[q] & F[p][q] for p in range(M) for q in range(M)) % 2
        out.append(G)
    return out


def solve(arg):
    import pycryptosat
    pair, sub, E, r = arg
    ent = {(i, j, i + j) for i in range(M) for j in range(M) if i + j < M}
    for k, F in zip((4, 5), E):
        ent |= {(i, j, k) for i in range(M) for j in range(M) if F[i][j]}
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

    A = [[var() for _ in range(M)] for _ in range(r)]
    B = [[var() for _ in range(M)] for _ in range(r)]
    C = [[var() for _ in range(6)] for _ in range(r)]
    P = {(t, i, j): and2(A[t][i], B[t][j]) for t in range(r) for i in range(M) for j in range(M)}
    for i, j, k in itertools.product(range(M), range(M), range(6)):
        s.add_xor_clause([and2(P[t, i, j], C[t][k]) for t in range(r)], (i, j, k) in ent)
    for vs in (A[0], B[1]):
        for idx, x in enumerate(vs):
            s.add_clause([x] if idx == M - 1 else [-x])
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
    sat, _ = s.solve()
    if sat is None:
        raise RuntimeError("solver did not decide this sub-instance")
    return pair, sub, sat, time.time() - t0


def main():
    procs, log = int(sys.argv[1]), sys.argv[2]
    us5, us4 = units(5), units(4)
    opts = {a.split("=")[0]: a.split("=", 1)[1] for a in sys.argv[3:] if "=" in a}
    plain = [a for a in sys.argv[3:] if "=" not in a]
    if "skip" in opts:  # all pairs except these
        skip = {tuple(map(int, p.split(","))) for p in opts["skip"].split(";")}
        pairs = [(a, b) for a in range(16) for b in range(a, 16) if (a, b) not in skip]
    else:
        pairs = [tuple(map(int, p.split(","))) for p in plain] or [(a, b) for a in range(16) for b in range(a, 16)]
    if "part" in opts:
        k, m = map(int, opts["part"].split("/"))
        pairs = pairs[k::m]
    prior = read_subresults(opts["resume"].split(";")) if "resume" in opts else {}
    jobs = []
    status = {p: [] for p in pairs}
    for a, b in pairs:
        E = extra_forms(us5[a], us5[b])
        subs = [(c, d) for c in range(8) for d in range(8) if a < b or c <= d]
        for c, d in subs:
            if (c, d) in prior.get((a, b), {}):
                status[(a, b)].append(prior[(a, b)][(c, d)])
            else:
                jobs.append(((a, b), (c, d), transform(E, us4[c], us4[d]), 9))
    t0 = time.time()
    with mp.Pool(procs) as pool, open(log, "a", encoding="utf-8") as f:
        f.write(f"# T'' rank <= 9 by {len(jobs)} normalised sub-instances of {len(pairs)} pairs\n")
        for pair, sub, sat, dt in pool.imap_unordered(solve, jobs, chunksize=4):
            status[pair].append(sat)
            f.write(f"{pair} {sub} {'SAT' if sat else 'UNSAT'} {dt:.1f}s\n")
            f.flush()
    refuted = [p for p in pairs if not any(status[p])]
    print(f"{len(pairs)} pairs, {len(jobs)} sub-instances: refuted {len(refuted)}, "
          f"not refuted {sorted(p for p in pairs if any(status[p]))} ({time.time() - t0:.0f}s)")


if __name__ == "__main__":
    main()
