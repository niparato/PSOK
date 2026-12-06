"""Second, independent classification for the calibration values (n <= 16): split a bipartite graph G = (A, B) into
the two Maker-Breaker games on A (hyperedges N(b), b in B) and on B (hyperedges N(a), a in A), solve each side with
Maker (Staller) first and second, and combine: both sides Breaker wins -> D; one side first-player win and the other
Breaker win -> N; both first-player wins, or one side Maker wins even second -> S.
Compared with mbtd_classify.py's whole-graph search. usage: python3 mbtd_split_check.py < classify_output
"""
import json
import subprocess
import sys
from functools import lru_cache

import networkx as nx


def side_outcome(edges, verts):
    """Outcome of Maker-Breaker on hypergraph (verts, edges): 'B' (Breaker wins both), 'N' (first player wins), 'M' (Maker both)."""
    full = 0
    for v in verts:
        full |= 1 << v
    edges = tuple(sorted(set(edges)))

    @lru_cache(maxsize=None)
    def maker_wins(b, m, maker_to_move):
        live = [e for e in edges if not e & b]
        if not live:
            return False
        if any(not e & ~m for e in live):
            return True
        free = full & ~(b | m)
        if not free:
            return False
        bits = [1 << v for v in verts if free >> v & 1]
        if maker_to_move:
            return any(maker_wins(b, m | x, False) for x in bits)
        return all(maker_wins(b | x, m, True) for x in bits)

    first, second = maker_wins(0, 0, True), maker_wins(0, 0, False)
    return 'M' if second else ('N' if first else 'B')


def classify(g6):
    G = nx.from_graph6_bytes(g6.encode())
    A, B = nx.bipartite.sets(G)
    nb = {v: sum(1 << u for u in G[v]) for v in G}
    oa = side_outcome([nb[b] for b in B], sorted(A))
    ob = side_outcome([nb[a] for a in A], sorted(B))
    pair = sorted([oa, ob])
    if 'M' in pair or pair == ['N', 'N']:
        return 'S'
    return 'N' if 'N' in pair else 'D'


whole = json.loads(sys.stdin.read().strip().splitlines()[-1])
bad = 0
for n, info in whole.items():
    notd = {g: c for g, c, _ in info['not_D']}
    g6s = subprocess.run(['geng', '-c', '-b', '-d3', '-D3', '-q', n], capture_output=True, text=True, check=True).stdout.split()
    for g in g6s:
        a, b = notd.get(g, 'D'), classify(g)
        if a != b:
            bad += 1
            print('MISMATCH', n, g, 'whole', a, 'split', b)
    print(n, len(g6s), 'graphs compared')
print('mismatches', bad)
