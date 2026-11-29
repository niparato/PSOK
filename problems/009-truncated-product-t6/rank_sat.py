"""Decide whether a small tensor has rank <= r over GF(2), by SAT (CaDiCaL through python-sat).

  python3 rank_sat.py <kind> <N> <r> [seconds|0] [A|B]
      kind: trunc (f*g mod x^N), full (f*g, N-term inputs), cyclic (mod x^N - 1), mm (<N,N,N>)
      A/B: the two cases of the unit symmetry breaking for trunc (both UNSAT <=> rank > r)

Unknowns a_r, b_r, c_r in GF(2)^dims; for every (i, j, k): XOR_r a_ri b_rj c_rk = T_ijk (Brent
equations), with a Tseitin XOR chain per equation. Terms may be zero, so SAT <=> rank <= r. The
only symmetry breaking is the lexicographic order of the terms (any decomposition can be sorted).
On SAT the decomposition is checked against the tensor by direct expansion and printed.
"""
import itertools
import sys
import threading
import time

from pysat.solvers import Solver


def tensor(kind, n):
    if kind == "trunc":
        dims = (n, n, n)
        ent = {(i, j, i + j) for i in range(n) for j in range(n) if i + j < n}
    elif kind == "trunccut":
        # f*g mod x^n with deg f, deg g <= n-2: the truncated product restricted to f_{n-1} = g_{n-1} = 0
        dims = (n - 1, n - 1, n)
        ent = {(i, j, i + j) for i in range(n - 1) for j in range(n - 1) if i + j < n}
    elif kind == "full":
        dims = (n, n, 2 * n - 1)
        ent = {(i, j, i + j) for i in range(n) for j in range(n)}
    elif kind == "cyclic":
        dims = (n, n, n)
        ent = {(i, j, (i + j) % n) for i in range(n) for j in range(n)}
    elif kind == "mm":
        dims = (n * n,) * 3
        ent = {(i * n + j, j * n + k, k * n + i) for i in range(n) for j in range(n) for k in range(n)}
    elif kind.startswith("mm:"):
        # mm:p:q:s = <p, q, s>: A is p x q, B is q x s, C^T is s x p (transposed encoding)
        p, q, s = map(int, kind.split(":")[1:])
        dims = (p * q, q * s, s * p)
        ent = {(i * q + j, j * s + k, k * p + i) for i in range(p) for j in range(q) for k in range(s)}
    else:
        raise SystemExit(f"unknown kind {kind}")
    return dims, ent


class Enc:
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

    def xor2(self, x, y):
        z = self.var()
        self.cl += [[-z, x, y], [-z, -x, -y], [z, -x, y], [z, x, -y]]
        return z


def unit_fix(case, n):
    """Symmetry breaking for the truncated product mod x^n (`sym A` / `sym B`).

    (f, g, h) -> (u f, v g, u v h) for units u, v preserves the tensor, and the linear forms on f
    whose highest coefficient index is n-1 are exactly e_{n-1}^* ∘ (mult. by a unit). Some a_t has
    that top index (f_{n-1} reaches h_{n-1}), so after a unit we may take a_0 = e_{n-1}^*; likewise
    some b_t can be made e_{n-1}^* with v, without moving the a's. Case A: it is term 0; case B:
    term 1. Returns (fixed (side, term) pairs, first term of the sorted block).

    Case A is only needed when one single term t has a_t[n-1] = b_t[n-1] = 1 and no other term has
    either; then the f_{n-1}-slice of the decomposition is b_t ⊗ c_t with b_t[n-1] = 1, while the
    slice of the tensor is g_0 ⊗ h_{n-1}: impossible for n >= 2. So case B alone decides rank <= r."""
    if case == "A":
        return [(0, 0), (1, 0)], 1
    return [(0, 0), (1, 1)], 2


def build(dims, ent, r, sym=None):
    e = Enc()
    A = [[e.var() for _ in range(dims[0])] for _ in range(r)]
    B = [[e.var() for _ in range(dims[1])] for _ in range(r)]
    C = [[e.var() for _ in range(dims[2])] for _ in range(r)]
    P = {}
    for t in range(r):
        for i in range(dims[0]):
            for j in range(dims[1]):
                P[t, i, j] = e.and2(A[t][i], B[t][j])
    for i, j, k in itertools.product(range(dims[0]), range(dims[1]), range(dims[2])):
        terms = [e.and2(P[t, i, j], C[t][k]) for t in range(r)]
        acc = terms[0]
        for x in terms[1:]:
            acc = e.xor2(acc, x)
        e.cl.append([acc] if (i, j, k) in ent else [-acc])
    first = 0
    if sym:
        fixed, first = unit_fix(sym, dims[0])
        for side, t in fixed:
            vs = (A, B)[side][t]
            e.cl += [[v] if i == len(vs) - 1 else [-v] for i, v in enumerate(vs)]
    # lexicographic order: term t+1 <= term t (within the block that is not fixed)
    for t in range(first, r - 1):
        x = A[t + 1] + B[t + 1] + C[t + 1]
        y = A[t] + B[t] + C[t]
        eq = e.var()
        e.cl.append([eq])
        for xk, yk in zip(x, y):
            e.cl.append([-eq, -xk, yk])
            nxt = e.var()
            e.cl += [[-eq, -xk, -yk, nxt], [-eq, xk, yk, nxt]]
            eq = nxt
    return e, A, B, C


def check(dims, ent, terms):
    got = set()
    for i, j, k in itertools.product(range(dims[0]), range(dims[1]), range(dims[2])):
        if sum(a[i] & b[j] & c[k] for a, b, c in terms) % 2:
            got.add((i, j, k))
    return got == ent


def main():
    kind, n, r = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    limit = float(sys.argv[4]) if len(sys.argv) > 4 and float(sys.argv[4]) > 0 else None
    sym = sys.argv[5] if len(sys.argv) > 5 else None
    assert sym is None or (kind == "trunc" and sym in ("A", "B")), "sym A/B is for trunc only"
    dims, ent = tensor(kind, n)
    e, A, B, C = build(dims, ent, r, sym)
    if sym:
        print(f"symmetry case {sym}: a_0 = b_{0 if sym == 'A' else 1} = e_{n - 1}")
    t0 = time.time()
    with Solver(name="cadical195", bootstrap_with=e.cl) as s:
        timer = None
        if limit:
            timer = threading.Timer(limit, s.interrupt)
            timer.start()
        res = s.solve_limited(expect_interrupt=True) if limit else s.solve()
        if timer:
            timer.cancel()
        dt = time.time() - t0
        print(f"{kind} N={n} dims={dims} r={r}: vars {e.n} clauses {len(e.cl)} -> "
              f"{'SAT' if res else 'UNSAT' if res is False else 'UNKNOWN (time limit)'} in {dt:.1f}s")
        if res:
            m = set(v for v in s.get_model() if v > 0)
            bit = lambda vs: [1 if v in m else 0 for v in vs]
            terms = [(bit(A[t]), bit(B[t]), bit(C[t])) for t in range(r)]
            terms = [x for x in terms if any(x[0]) and any(x[1]) and any(x[2])]
            print(f"  check by expansion: {check(dims, ent, terms)}; nonzero terms {len(terms)}")
            for a, b, c in terms:
                print("  ", "".join(map(str, a)), "".join(map(str, b)), "".join(map(str, c)))


if __name__ == "__main__":
    main()
