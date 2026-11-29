"""Second, independently written encoding for the same question as prefgraph.py (cross-check).

Differences from prefgraph.py: strong connectivity is encoded with spanning arborescences (every
vertex except the root picks a parent arc into it and a child arc out of it, and order-encoded
levels strictly decrease toward the root along both), not with step-indexed reach variables; the
4-cycle ban is written per pair of columns where player 1 disagrees; the solver is Glucose 4
instead of CaDiCaL. Same symmetry breaking (column 0 increasing for player 1, columns 1..n-1
increasing in row 0 for player 2), which is valid because rows can be relabelled first and then
columns 1..n-1 without moving column 0.

  python3 prefgraph2.py <m> <n>
"""
import itertools
import sys
import time

from pysat.solvers import Glucose4


def solve(m, n):
    nv = [0]

    def new():
        nv[0] += 1
        return nv[0]

    # a[c][(r, s)] for r < s: in column c player 1 prefers row s to row r.
    a = [{(r, s): new() for r, s in itertools.combinations(range(m), 2)} for _ in range(n)]
    # b[r][(c, d)] for c < d: in row r player 2 prefers column d to column c.
    b = [{(c, d): new() for c, d in itertools.combinations(range(n), 2)} for _ in range(m)]

    def p1(c, r, s):  # literal "player 1 prefers s to r in column c"
        return a[c][(r, s)] if r < s else -a[c][(s, r)]

    def p2(r, c, d):  # literal "player 2 prefers d to c in row r"
        return b[r][(c, d)] if c < d else -b[r][(d, c)]

    cls = []
    for c in range(n):  # no 3-cycle in any column (tournament + no 3-cycle = transitive)
        for x, y, z in itertools.permutations(range(m), 3):
            cls.append([-p1(c, x, y), -p1(c, y, z), -p1(c, z, x)])
    for r in range(m):
        for x, y, z in itertools.permutations(range(n), 3):
            cls.append([-p2(r, x, y), -p2(r, y, z), -p2(r, z, x)])
    for (r, s), (c, d) in itertools.product(itertools.combinations(range(m), 2), itertools.combinations(range(n), 2)):
        # player 1: s over r in column c, r over s in column d -> forbid the matching cycle
        # (r,c)->(s,c)->(s,d)->(r,d)->(r,c), and the mirror image.
        cls.append([-p1(c, r, s), -p1(d, s, r), -p2(s, c, d), -p2(r, d, c)])
        cls.append([-p1(c, s, r), -p1(d, r, s), -p2(r, c, d), -p2(s, d, c)])
    cls += [[a[0][(r, s)]] for r, s in itertools.combinations(range(m), 2)]
    cls += [[b[0][(c, d)]] for c, d in itertools.combinations(range(1, n), 2)]

    verts = [(r, c) for r in range(m) for c in range(n)]
    N = len(verts)

    def arc(u, w):  # literal "arc u -> w"
        if u[1] == w[1]:
            return p1(u[1], u[0], w[0])
        return p2(u[0], u[1], w[1])

    def nbrs(u):
        return [(r, u[1]) for r in range(m) if r != u[0]] + [(u[0], c) for c in range(n) if c != u[1]]

    root = (0, 0)
    for direction in ("in", "out"):
        # lev[u][t] (t = 1..N-1): level of u is at least t; the root has level 0.
        lev = {u: [None] + [new() for _ in range(N - 1)] for u in verts}
        for u in verts:
            for t in range(1, N - 1):
                cls.append([-lev[u][t + 1], lev[u][t]])
        cls += [[-lev[root][t]] for t in range(1, N)]
        for u in verts:
            if u == root:
                continue
            cls.append([lev[u][1]])
            picks = []
            for w in nbrs(u):
                pv = new()
                picks.append(pv)
                # "in": w is u's parent on a path root -> ... -> w -> u; "out": u -> w -> ... -> root
                cls.append([-pv, arc(w, u) if direction == "in" else arc(u, w)])
                cls.append([-pv, -lev[w][N - 1]])
                for t in range(1, N - 1):
                    cls.append([-pv, -lev[w][t], lev[u][t + 1]])
            cls.append(picks)
    t0 = time.time()
    with Glucose4(bootstrap_with=cls) as s:
        sat = s.solve()
    return sat, time.time() - t0, nv[0], len(cls)


if __name__ == "__main__":
    m, n = int(sys.argv[1]), int(sys.argv[2])
    sat, dt, nvars, ncls = solve(m, n)
    print(f"{m}x{n}: {'SAT' if sat else 'UNSAT'} in {dt:.1f}s ({nvars} vars, {ncls} clauses)", flush=True)
