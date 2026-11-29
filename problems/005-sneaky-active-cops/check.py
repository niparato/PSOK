"""Independent re-check of sneaky-active cop numbers (no shared code): explicit cop-turn and
robber-turn positions with cops as sorted tuples, and a global least fixed point.

  python3 check.py
"""
from itertools import combinations_with_replacement, product


def box_cycles(*ns):
    verts = list(product(*[range(n) for n in ns]))
    idx = {v: i for i, v in enumerate(verts)}
    adj = []
    for v in verts:
        out = []
        for i, n in enumerate(ns):
            for d in (1, -1):
                w = list(v)
                w[i] = (w[i] + d) % n
                out.append(idx[tuple(w)])
        adj.append(sorted(set(out)))
    return adj


def c_sa_at_most(adj, k):
    n = len(adj)
    confs = list(combinations_with_replacement(range(n), k))
    moves = {c: {tuple(sorted(m)) for m in product(*[adj[v] for v in c])} for c in confs}
    cop_win = set()     # (cops, robber), cops to move
    after_win = set()   # (cops, robber), robber to move, every robber move is a cop win
    changed = True
    while changed:
        changed = False
        for c in confs:
            for r in range(n):
                if (c, r) not in after_win and all((c, r2) in cop_win for r2 in adj[r]):
                    after_win.add((c, r))
                    changed = True
        for c in confs:
            for r in range(n):
                if (c, r) in cop_win:
                    continue
                if any(r in c2 or (c2, r) in after_win for c2 in moves[c]):
                    cop_win.add((c, r))
                    changed = True
    return any(all((c, r) in cop_win for r in range(n)) for c in confs)


for ns, ks in [((3, 3), (2, 3)), ((3, 4), (1, 2)), ((3, 5), (1, 2)), ((4, 4), (3, 4))]:
    adj = box_cycles(*ns)
    res = {k: c_sa_at_most(adj, k) for k in ks}
    print(f"C{ns[0]} box C{ns[1]}: cops win with " + ", ".join(f"{k}: {v}" for k, v in res.items()))
