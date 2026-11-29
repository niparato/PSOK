"""DRAT certification of the UNSAT results behind R(T6) >= 14: the t6_reduce2.py sub-instances
and the t6_hard.py instances are rebuilt here with Tseitin XOR chains (no native XORs), solved by
CaDiCaL 1.9.5 with a DRAT proof, and each proof is checked by drat-trim.

The instances are rebuilt from the same definitions (tn_split.entries, t6_reduce2.extra_forms /
transform, t6_hard's constraint rule), but the clauses are written by this file alone.

  python3 certify.py <processes> <new log> <reduce2 search logs separated by ;>

Search logs only nominate parents for the first phase; no prior proof is reused.
"""
import itertools
import multiprocessing as mp
import os
import subprocess
import sys
import tempfile
import time

here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
from tn_split import entries, mulmod, units  # noqa: E402
from t6_reduce2 import extra_forms, transform  # noqa: E402
import t6_hard  # noqa: E402


class CNF:
    def __init__(self):
        self.n = 0
        self.cl = []

    def var(self):
        self.n += 1
        return self.n

    def and2(self, x, y):
        z = self.var()
        self.cl += [[-z, x], [-z, y], [z, -x, -y]]
        return z

    def xor_eq(self, xs, rhs):
        acc = xs[0]
        for x in xs[1:]:
            z = self.var()
            self.cl += [[-z, acc, x], [-z, -acc, -x], [z, -acc, x], [z, acc, -x]]
            acc = z
        self.cl.append([acc] if rhs else [-acc])

    def lex_sorted(self, terms, first):
        for t in range(first, len(terms) - 1):
            x, y = terms[t + 1], terms[t]
            eq = self.var()
            self.cl.append([eq])
            for xk, yk in zip(x, y):
                self.cl.append([-eq, -xk, yk])
                nxt = self.var()
                self.cl += [[-eq, -xk, -yk, nxt], [-eq, xk, yk, nxt]]
                eq = nxt


def decomposition(c, dims, ent, r):
    A = [[c.var() for _ in range(dims[0])] for _ in range(r)]
    B = [[c.var() for _ in range(dims[1])] for _ in range(r)]
    C = [[c.var() for _ in range(dims[2])] for _ in range(r)]
    P = {(t, i, j): c.and2(A[t][i], B[t][j]) for t in range(r) for i in range(dims[0]) for j in range(dims[1])}
    for i, j, k in itertools.product(range(dims[0]), range(dims[1]), range(dims[2])):
        c.xor_eq([c.and2(P[t, i, j], C[t][k]) for t in range(r)], (i, j, k) in ent)
    return A, B, C


def fix_top(c, vs):
    """The form vs is e_{len-1}^* (only the last coefficient is 1)."""
    c.cl += [[x] if i == len(vs) - 1 else [-x] for i, x in enumerate(vs)]


def reduce2_cnf(pair, sub):
    a, b = pair
    us5, us4 = units(5), units(4)
    E = transform(extra_forms(us5[a], us5[b]), us4[sub[0]], us4[sub[1]])
    M = 4
    ent = {(i, j, i + j) for i in range(M) for j in range(M) if i + j < M}
    for k, F in zip((4, 5), E):
        ent |= {(i, j, k) for i in range(M) for j in range(M) if F[i][j]}
    c = CNF()
    A, B, C = decomposition(c, (M, M, 6), ent, 9)
    fix_top(c, A[0])
    fix_top(c, B[1])
    c.lex_sorted([A[t] + B[t] + C[t] for t in range(9)], 2)
    return c


def hard_cnf(pair, refuted):
    iu, iv = pair
    US = t6_hard.US
    u, v = list(US[iu]), list(US[iv])
    N, R = 5, 11
    c = CNF()
    A, B, C = decomposition(c, (N, N, N + 1), entries(6, US[iu], US[iv]), R)
    fix_top(c, A[0])
    fix_top(c, B[1])
    c.lex_sorted([A[t] + B[t] + C[t] for t in range(R)], 2)
    forms = [list(bits) + [1] for bits in itertools.product((0, 1), repeat=N - 1)]

    def indicator(vs, form):
        z = c.var()
        lits = [x if bit else -x for x, bit in zip(vs, form)]
        c.cl += [[-z, l] for l in lits]
        c.cl.append([z] + [-l for l in lits])
        return z

    IA = [[indicator(A[t], f) for f in forms] for t in range(R)]
    IB = [[indicator(B[t], f) for f in forms] for t in range(R)]
    unit_of = lambda f: [1, f[3], f[2], f[1], f[0]]
    for fa, fa_form in enumerate(forms):
        ua = t6_hard.INDEX[tuple(mulmod(u, t6_hard.inverse(unit_of(fa_form)), N))]
        for fb, fb_form in enumerate(forms):
            vb = t6_hard.INDEX[tuple(mulmod(v, t6_hard.inverse(unit_of(fb_form)), N))]
            if (min(ua, vb), max(ua, vb)) in refuted:
                for t1 in range(R):
                    for t2 in range(R):
                        if t1 != t2:
                            c.cl.append([-IA[t1][fa], -IB[t2][fb]])
    return c


def certify(job):
    from pysat.solvers import Solver
    kind, key, refuted = job
    cnf = reduce2_cnf(*key) if kind == "reduce2" else hard_cnf(key, refuted)
    with tempfile.TemporaryDirectory() as d:
        base = os.path.join(d, "x")
        with open(base + ".cnf", "w") as f:
            f.write(f"p cnf {cnf.n} {len(cnf.cl)}\n")
            for cl in cnf.cl:
                f.write(" ".join(map(str, cl)) + " 0\n")
        t0 = time.time()
        with Solver(name="cadical195", bootstrap_with=cnf.cl, with_proof=True) as s:
            res = s.solve()
            dt = time.time() - t0
            if res is not False:
                raise RuntimeError(f"{kind} {key}: expected UNSAT, got {res}")
            proof = s.get_proof()
        with open(base + ".drat", "w") as f:
            for line in proof:
                f.write(line + "\n")
        t1 = time.time()
        out = subprocess.run([os.path.join(here, "drat-trim.exe" if os.name == "nt" else "drat-trim"), base + ".cnf", base + ".drat", "-t", "200000"],
                             capture_output=True, text=True, check=True).stdout
    verdict = " ".join(l for l in out.splitlines() if l.startswith("s "))
    if verdict != "s VERIFIED":
        raise RuntimeError(f"{kind} {key}: proof check failed: {verdict}")
    return key, f"{kind} {key} UNSAT {dt:.1f}s proof {len(proof)} lines drat-trim: {verdict} {time.time() - t1:.1f}s"


def main():
    procs, log, inputs = sys.argv[1:]
    universe = set(itertools.combinations_with_replacement(range(16), 2))
    candidates = t6_hard.refuted_pairs(inputs.split(";"))
    keys = {(p, sub) for p in candidates for sub in t6_hard.subkeys(p)}
    # Exclusive creation: a partial/older log can never certify a new run.
    with open(log, "x", encoding="utf-8") as f, mp.Pool(int(procs)) as pool:
        def verify(kind, expected, bans):
            checked = set()
            jobs = ((kind, k, bans) for k in sorted(expected))
            for key, line in pool.imap_unordered(certify, jobs):
                f.write(line + "\n")
                f.flush()
                checked.add(key)
            if checked != expected:
                raise RuntimeError(f"incomplete {kind} coverage")
            return checked

        children = verify("reduce2", keys, None)
        certified = {p for p in candidates if all((p, s) in children for s in t6_hard.subkeys(p))}
        hard = verify("hard", universe - certified, certified)
        if certified | hard != universe:
            raise RuntimeError("incomplete parent coverage")
        print(f"{len(certified)} reduce2 parents + {len(hard)} hard parents verified")


if __name__ == "__main__":
    main()
