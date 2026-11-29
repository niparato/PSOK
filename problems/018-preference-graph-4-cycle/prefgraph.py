"""Biggar & Shames (arXiv 2502.03546v1, Conjecture 4.21): every strongly connected two-player
preference graph contains a 4-cycle.

An m x n preference graph orients the rook's graph K_m x K_n: in every column player 1's
preferences give a transitive tournament on the rows, in every row player 2's give one on the
columns (Lemma 3.8); edges point to the preferred profile. A directed 4-cycle must alternate row
and column edges, so it is a 2 x 2 subgame oriented as a cycle (matching pennies). SAT encoding:
  P1[j][i][i'] (i < i'): in column j player 1 prefers row i' (edge (i,j) -> (i',j));
  P2[i][j][j'] (j < j'): in row i player 2 prefers column j';
  transitivity in every row and column, no cyclic 2 x 2 subgame, and either strong connectivity
  (everything reachable from (0,0) and reaching (0,0), with step-indexed reach variables) or only
  "no sink" (the calibration: Shapley's 3 x 3 game, Lemma 5.23). Symmetry: the rows are relabelled
  so that column 0 is increasing, then columns 1..n-1 so that row 0 is increasing on them.
  Mode strongany drops the 4-cycle ban (calibration of the connectivity part: matching pennies).

  python3 prefgraph.py <m> <n> strong|strongany|nosink [proof]
"""
import itertools
import json
import os
import subprocess
import sys
import time

from pysat.solvers import Solver


def build(m, n, mode):
    var = {}

    def v(key):
        return var.setdefault(key, len(var) + 1)

    def edge(u, w):
        """Literal: directed edge u -> w (u, w adjacent)."""
        (i, j), (k, l) = u, w
        if j == l:  # same column, player 1
            return v(("P1", j, i, k)) if i < k else -v(("P1", j, k, i))
        return v(("P2", i, j, l)) if j < l else -v(("P2", i, l, j))

    cl = []
    for j in range(n):  # transitive columns
        for a, b, c in itertools.combinations(range(m), 3):
            x, y, z = v(("P1", j, a, b)), v(("P1", j, b, c)), v(("P1", j, a, c))
            cl += [[-x, -y, z], [x, y, -z]]
    for i in range(m):
        for a, b, c in itertools.combinations(range(n), 3):
            x, y, z = v(("P2", i, a, b)), v(("P2", i, b, c)), v(("P2", i, a, c))
            cl += [[-x, -y, z], [x, y, -z]]
    for i, k in itertools.combinations(range(m), 2):  # no cyclic 2 x 2 subgame
        for j, l in itertools.combinations(range(n), 2):
            if mode == "strongany":  # calibration of the connectivity part: 4-cycles allowed
                continue
            a, b, c, d = (i, j), (k, j), (k, l), (i, l)
            cl.append([-edge(a, b), -edge(b, c), -edge(c, d), -edge(d, a)])
            cl.append([-edge(a, d), -edge(d, c), -edge(c, b), -edge(b, a)])
    # Symmetry: relabel the rows so that column 0 is increasing for player 1, then relabel only
    # columns 1..n-1 (column 0 stays put) so that row 0 is increasing on them for player 2.
    cl += [[v(("P1", 0, a, b))] for a, b in itertools.combinations(range(m), 2)]
    cl += [[v(("P2", 0, a, b))] for a, b in itertools.combinations(range(1, n), 2)]
    verts = [(i, j) for i in range(m) for j in range(n)]
    nbr = {u: [(k, u[1]) for k in range(m) if k != u[0]] + [(u[0], l) for l in range(n) if l != u[1]] for u in verts}
    if mode == "nosink":
        for u in verts:
            cl.append([edge(u, w) for w in nbr[u]])
        return var, cl
    T = len(verts) - 1
    root = (0, 0)
    for name, fwd in (("R", True), ("S", False)):
        for u in verts:
            cl.append([v((name, 0, u))] if u == root else [-v((name, 0, u))])
        for t in range(T):
            for u in verts:
                ors = [v((name, t, u))]
                for w in nbr[u]:
                    a = v((name + "a", t, w, u))
                    cl += [[-a, v((name, t, w))], [-a, edge(w, u) if fwd else edge(u, w)]]
                    ors.append(a)
                cl.append([-v((name, t + 1, u))] + ors)
        cl += [[v((name, T, u))] for u in verts]
    return var, cl


def check_graph(m, n, var, model, mode):
    """Rebuild the directed graph from the model and test it directly (BFS, all 2 x 2 subgames)."""
    def better1(j, i, k):  # player 1 prefers row k to row i in column j
        return (var[("P1", j, i, k)] in model) if i < k else (var[("P1", j, k, i)] not in model)

    def better2(i, j, l):
        return (var[("P2", i, j, l)] in model) if j < l else (var[("P2", i, l, j)] not in model)

    out = {(i, j): [] for i in range(m) for j in range(n)}
    for i in range(m):
        for j in range(n):
            out[(i, j)] += [(k, j) for k in range(m) if k != i and better1(j, i, k)]
            out[(i, j)] += [(i, l) for l in range(n) if l != j and better2(i, j, l)]
    trans = all(not (better1(j, a, b) and better1(j, b, c) and better1(j, c, a))
                for j in range(n) for a, b, c in itertools.permutations(range(m), 3)) and \
        all(not (better2(i, a, b) and better2(i, b, c) and better2(i, c, a))
            for i in range(m) for a, b, c in itertools.permutations(range(n), 3))

    def reach(src, adj):
        seen, todo = {src}, [src]
        while todo:
            u = todo.pop()
            for w in adj[u]:
                if w not in seen:
                    seen.add(w)
                    todo.append(w)
        return seen

    inv = {u: [] for u in out}
    for u, ws in out.items():
        for w in ws:
            inv[w].append(u)
    strong = len(reach((0, 0), out)) == m * n and len(reach((0, 0), inv)) == m * n
    cyc4 = any(all(w in out[u] for u, w in zip(c, c[1:] + c[:1]))
               for i, k in itertools.combinations(range(m), 2) for j, l in itertools.combinations(range(n), 2)
               for c in ([(i, j), (k, j), (k, l), (i, l)], [(i, j), (i, l), (k, l), (k, j)]))
    nosink = all(out[u] for u in out)
    return f"transitive {trans}, strongly connected {strong}, has 4-cycle {cyc4}, no sink {nosink}"


def main():
    m, n, mode = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    proof = len(sys.argv) > 4 and sys.argv[4] == "proof"
    var, cl = build(m, n, mode)
    t0 = time.time()
    with Solver(name="cadical195", bootstrap_with=cl, with_proof=proof) as s:
        sat = s.solve()
        dt = time.time() - t0
        print(f"{m}x{n} {mode}: {'SAT' if sat else 'UNSAT'} in {dt:.1f}s ({len(var)} vars, {len(cl)} clauses)", flush=True)
        if sat:
            model = set(x for x in s.get_model() if x > 0)
            print("  independent check:", check_graph(m, n, var, model, mode))
            # Payoffs = ranks (0 = worst), for verify_game.py.
            u1 = [[sum(1 for k in range(m) if k != i and ((i < k and var[("P1", j, i, k)] not in model) or
                                                          (k < i and var[("P1", j, k, i)] in model)))
                   for j in range(n)] for i in range(m)]
            u2 = [[sum(1 for l in range(n) if l != j and ((j < l and var[("P2", i, j, l)] not in model) or
                                                          (l < j and var[("P2", i, l, j)] in model)))
                   for j in range(n)] for i in range(m)]
            with open(f"ex_{m}x{n}_{mode}.json", "w") as f:
                json.dump({"u1": u1, "u2": u2}, f)
            for j in range(n):
                order = sorted(range(m), key=lambda i: sum(1 for k in range(m) if k != i and
                               ((i < k and var[("P1", j, i, k)] not in model) or (k < i and var[("P1", j, k, i)] in model))))
                print(f"  column {j}: player 1 rows worst->best {order}")
            for i in range(m):
                order = sorted(range(n), key=lambda j: sum(1 for l in range(n) if l != j and
                               ((j < l and var[("P2", i, j, l)] not in model) or (l < j and var[("P2", i, l, j)] in model))))
                print(f"  row {i}: player 2 columns worst->best {order}")
        elif proof:
            base = f"pg_{m}x{n}_{mode}"
            with open(base + ".cnf", "w") as f:
                f.write(f"p cnf {len(var)} {len(cl)}\n")
                f.writelines(" ".join(map(str, c)) + " 0\n" for c in cl)
            with open(base + ".drat", "w") as f:
                f.writelines(line + "\n" for line in s.get_proof())
            exe = os.path.join(os.path.dirname(os.path.abspath(__file__)), "drat-trim.exe" if os.name == "nt" else "drat-trim")
            out = subprocess.run([exe, base + ".cnf", base + ".drat", "-t", "200000"], capture_output=True, text=True)
            if out.returncode or "s VERIFIED" not in out.stdout.splitlines():
                sys.exit("drat-trim: NOT VERIFIED")
            print("  drat-trim: VERIFIED")


if __name__ == "__main__":
    main()
