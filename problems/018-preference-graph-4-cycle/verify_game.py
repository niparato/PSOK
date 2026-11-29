"""Independent check of counterexamples to Biggar & Shames, Conjecture 4.11 (arXiv 2502.03546v1):
"Every strongly connected two-player preference graph contains a 4-cycle."

Written separately from the SAT scripts. It starts from payoff matrices and follows Definition 3.1
and the remark after Definition 3.2: an arc joins two profiles that differ only in player i's
strategy, toward the higher payoff for i, and a tie gives arcs both ways. Strong connectivity is
tested by a Warshall transitive closure, and directed 4-cycles are counted by brute force over all
4-tuples of distinct profiles, so no structural lemma about 4-cycles is assumed.

It also tests the cloning lemma on examples: copying a column c into a new column c' that every
row ranks just above c (player 1's payoffs in c' equal those in c) keeps the graph strongly
connected and free of 4-cycles; the same for rows.
"""
import itertools
import json
from pathlib import Path
import re
import sys

# The 4 x 5 counterexample (payoff = rank, 0 = worst). u1: row player, u2: column player.
U1 = [[0, 1, 3, 3, 2],
      [1, 2, 1, 0, 3],
      [2, 3, 2, 1, 0],
      [3, 0, 0, 2, 1]]
U2 = [[2, 0, 1, 3, 4],
      [1, 4, 0, 2, 3],
      [4, 2, 3, 0, 1],
      [3, 2, 1, 4, 0]]


def analyse(u1, u2):
    m, n = len(u1), len(u1[0])
    verts = [(r, c) for r in range(m) for c in range(n)]
    N = len(verts)
    idx = {v: i for i, v in enumerate(verts)}
    arc = [[False] * N for _ in range(N)]
    for (r, c) in verts:
        for r2 in range(m):
            if r2 != r and u1[r2][c] >= u1[r][c]:
                arc[idx[r, c]][idx[r2, c]] = True
        for c2 in range(n):
            if c2 != c and u2[r][c2] >= u2[r][c]:
                arc[idx[r, c]][idx[r, c2]] = True
    reach = [row[:] for row in arc]
    for k in range(N):
        for i in range(N):
            if reach[i][k]:
                ri, rk = reach[i], reach[k]
                for j in range(N):
                    if rk[j]:
                        ri[j] = True
    strong = all(reach[i][j] for i in range(N) for j in range(N) if i != j)
    out = [[j for j in range(N) if arc[i][j]] for i in range(N)]
    cyc = 0  # directed 4-cycles v0 -> v1 -> v2 -> v3 -> v0 with distinct vertices, each counted 4 times
    for v0 in range(N):
        for v1 in out[v0]:
            for v2 in out[v1]:
                if v2 == v0:
                    continue
                for v3 in out[v2]:
                    if v3 != v0 and v3 != v1 and arc[v3][v0]:
                        cyc += 1
    strict = all(len({u1[r][c] for r in range(m)}) == m for c in range(n)) and \
        all(len(set(u2[r])) == n for r in range(m))
    sinks = sum(1 for i in range(N) if not out[i])
    return {"size": f"{m}x{n}", "strict": strict, "strongly_connected": strong,
            "directed_4_cycles": cyc // 4, "sinks": sinks}


def clone_column(u1, u2, c):
    """Append a copy c' of column c that every row ranks just above c (insert using within-row ranks)."""
    v1 = [row[:] + [row[c]] for row in u1]
    v2 = []
    for row in u2:
        rank = {x: i for i, x in enumerate(sorted(set(row)))}
        v2.append([2 * rank[x] for x in row] + [2 * rank[row[c]] + 1])
    return v1, v2


def transpose_game(u1, u2):
    """Swap the players: rows become columns."""
    t = lambda a: [list(col) for col in zip(*a)]
    return t(u2), t(u1)


def clone_row(u1, u2, r):
    w1, w2 = transpose_game(u1, u2)
    w1, w2 = clone_column(w1, w2, r)
    return transpose_game(w1, w2)


def report(name, u1, u2, shape, expected=(True, True, 0, 0)):
    m, n = shape
    for label, matrix in (("u1", u1), ("u2", u2)):
        if len(matrix) != m or any(len(row) != n for row in matrix):
            sys.exit(f"{name}: expected {label} to have shape {m}x{n}")
    res = analyse(u1, u2)
    ok = res["strongly_connected"] and res["directed_4_cycles"] == 0
    print(f"{name}: {res} -> {'COUNTEREXAMPLE' if ok else 'not a counterexample'}", flush=True)
    actual = res["strict"], res["strongly_connected"], res["directed_4_cycles"], res["sinks"]
    if actual != expected:
        sys.exit(f"{name}: expected (strict, strong, cycles, sinks) = {expected}, got {actual}")


if __name__ == "__main__":
    report("4x5 (page)", U1, U2, (4, 5))
    for path in sys.argv[1:]:
        with open(path) as f:
            g = json.load(f)
        match = re.fullmatch(r"ex_(\d+)x(\d+)_strong\.json", Path(path).name)
        if not match:
            sys.exit("expected an ex_<rows>x<cols>_strong.json witness")
        report(path, g["u1"], g["u2"], tuple(map(int, match.groups())))
    # Cloning lemma on examples built from the 4 x 5 game.
    a1, a2 = clone_row(U1, U2, 0)
    report("4x5 + copy of row 0 = 5x5", a1, a2, (5, 5))
    b1, b2 = clone_column(U1, [[x / 10 for x in row] for row in U2], 2)
    report("4x5 + copy of column 2 = 4x6", b1, b2, (4, 6))
    c1, c2 = U1, U2
    for step in range(3):
        c1, c2 = clone_row(c1, c2, step)
        c1, c2 = clone_column(c1, c2, step + 1)
    report("4x5 + 3 row copies + 3 column copies = 7x8", c1, c2, (7, 8))
    t1, t2 = transpose_game(U1, U2)
    report("transpose = 5x4", t1, t2, (5, 4))
    # Sanity checks of the checker: matching pennies is a 4-cycle; Shapley's graph (the 3 x 3 sink-free
    # model of run_all.txt, unique by Lemma 5.23) has no 4-cycle and is not strongly connected.
    report("matching pennies", [[1, 0], [0, 1]], [[0, 1], [1, 0]], (2, 2), (True, True, 1, 0))
    report("Shapley 3x3", [[0, 2, 1], [1, 0, 2], [2, 1, 0]], [[0, 1, 2], [2, 0, 1], [1, 2, 0]], (3, 3), (True, False, 0, 0))
