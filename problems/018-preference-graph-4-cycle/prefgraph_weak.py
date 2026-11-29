"""Third encoding: preference graphs of games with ties (Definition 3.1 of arXiv 2502.03546v1 and
the remark after Definition 3.2: a tie gives arcs both ways).

W[(x, y)] means "payoff of y >= payoff of x" for the player who moves between the profiles x and y,
which is exactly the arc x -> y. Each line is a total preorder (total + transitive), which is
exactly what payoffs can produce. Every directed 4-cycle of the rook's graph is banned by brute
force over 4-tuples of profiles (no lemma about the shape of 4-cycles is used). Strong connectivity
uses spanning arborescences with order-encoded levels, as in prefgraph2.py. With "strict" the
lines are total orders, which re-checks prefgraph.py and prefgraph2.py a third time.

  python3 prefgraph_weak.py <m> <n> weak|strict
"""
import itertools
import json
import sys
import time

from pysat.solvers import Solver


def solve(m, n, strict):
    verts = [(r, c) for r in range(m) for c in range(n)]
    adj = {u: [w for w in verts if w != u and (w[0] == u[0] or w[1] == u[1])] for u in verts}
    W = {}
    for u in verts:
        for w in adj[u]:
            W[(u, w)] = len(W) + 1
    nv = [len(W)]

    def new():
        nv[0] += 1
        return nv[0]

    cls = []
    lines = [[(r, c) for r in range(m)] for c in range(n)] + [[(r, c) for c in range(n)] for r in range(m)]
    for line in lines:
        for x, y in itertools.combinations(line, 2):
            cls.append([W[(x, y)], W[(y, x)]])
            if strict:
                cls.append([-W[(x, y)], -W[(y, x)]])
        for x, y, z in itertools.permutations(line, 3):
            cls.append([-W[(x, y)], -W[(y, z)], W[(x, z)]])
    # Ban every directed 4-cycle v0 -> v1 -> v2 -> v3 -> v0 (v0 = the smallest vertex of the cycle).
    order = {v: i for i, v in enumerate(verts)}
    for v0 in verts:
        for v1 in adj[v0]:
            for v2 in adj[v1]:
                for v3 in adj[v2]:
                    if len({v0, v1, v2, v3}) == 4 and v0 in adj[v3] and \
                            order[v0] < min(order[v1], order[v2], order[v3]):
                        cls.append([-W[(v0, v1)], -W[(v1, v2)], -W[(v2, v3)], -W[(v3, v0)]])
    # Symmetry: rows sorted by player 1's payoff in column 0, columns 1..n-1 by player 2's in row 0.
    cls += [[W[((r, 0), (s, 0))]] for r, s in itertools.combinations(range(m), 2)]
    cls += [[W[((0, c), (0, d))]] for c, d in itertools.combinations(range(1, n), 2)]
    N, root = len(verts), (0, 0)
    for direction in ("in", "out"):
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
            for w in adj[u]:
                pv = new()
                picks.append(pv)
                cls.append([-pv, W[(w, u)] if direction == "in" else W[(u, w)]])
                cls.append([-pv, -lev[w][N - 1]])
                for t in range(1, N - 1):
                    cls.append([-pv, -lev[w][t], lev[u][t + 1]])
            cls.append(picks)
    t0 = time.time()
    with Solver(name="cadical195", bootstrap_with=cls) as s:
        sat = s.solve()
        model = set(x for x in s.get_model() if x > 0) if sat else None
    dt = time.time() - t0
    games = None
    if sat:
        # payoff = number of profiles in the line that are strictly worse
        def pay(u, line):
            return sum(1 for w in line if w != u and W[(w, u)] in model and W[(u, w)] not in model)
        u1 = [[pay((r, c), [(k, c) for k in range(m)]) for c in range(n)] for r in range(m)]
        u2 = [[pay((r, c), [(r, l) for l in range(n)]) for c in range(n)] for r in range(m)]
        games = {"u1": u1, "u2": u2}
    return sat, dt, nv[0], len(cls), games


if __name__ == "__main__":
    m, n, mode = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    sat, dt, nvars, ncls, games = solve(m, n, mode == "strict")
    print(f"{m}x{n} {mode}: {'SAT' if sat else 'UNSAT'} in {dt:.1f}s ({nvars} vars, {ncls} clauses)", flush=True)
    if sat:
        path = f"ex_{m}x{n}_{mode}3.json"
        with open(path, "w") as f:
            json.dump(games, f)
        from verify_game import analyse
        print("  verify_game:", analyse(games["u1"], games["u2"]))
        print("  u1 =", games["u1"])
        print("  u2 =", games["u2"])
