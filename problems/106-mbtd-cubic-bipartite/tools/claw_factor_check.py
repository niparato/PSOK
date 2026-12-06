"""Theorem 1.7 of the same paper: a connected cubic graph on n >= 6 vertices containing a claw-factor with k >= 3
vertex-disjoint claws is S. In a cubic graph a claw-factor is a set C of k = n/4 centres whose closed neighbourhoods
partition V (a perfect code). A bipartite graph needs k even (equal sides), so among 6..20 vertices only n = 16 (k = 4)
can have one with k >= 3. Print, for the graphs on 16 vertices, which have a claw-factor and their verified class.
usage: py -3.12 tools/claw_factor_check.py   (from the problem folder; needs networkx)"""
import json
from itertools import combinations
from pathlib import Path

import networkx as nx

root = Path(__file__).resolve().parents[1]
lists = {int(k): v for k, v in json.loads((root / 'tools' / 'geng_6_20.json').read_text(encoding='utf-8')).items()}
claim = json.loads((root / 'harness_out' / 'artifacts' / 'claim' / 'result.json').read_text(encoding='utf-8'))['value']
order = [(n, g) for n in range(6, 21, 2) for g in lists[n]]
assert len(claim) == 2 * len(order), 'claim length differs'
code = {key: claim[2 * i:2 * i + 2] for i, key in enumerate(order)}
print('Class source: harness_out/artifacts/claim/result.json, value')
print('Digit = min(tdom, 2); 2 means tdom >= 2, not tdom = 2.')
n = 16
found = 0
for g in lists[n]:
    G = nx.from_graph6_bytes(g.encode())
    closed = {v: frozenset(G[v]) | {v} for v in G}
    factors = [c for c in combinations(G, n // 4) if len(frozenset().union(*(closed[v] for v in c))) == n]
    if factors:
        found += 1
        print(f'{g} claw-factor centres {factors[0]} ({len(factors)} found) class {code[(n, g)]}')
print(f'graphs on {n} vertices with a claw-factor: {found} of {len(lists[n])}')

# Check the explicit prism labelling and the search-free witness in the proof.
g = 'O????B_sDOI_I_DO@W?M?'
G = nx.from_graph6_bytes(g.encode())
u = (0, 9, 3, 13, 7, 14, 4, 10)
v = (8, 1, 11, 5, 15, 6, 12, 2)
edges = [(row[i], row[(i + 1) % 8]) for row in (u, v) for i in range(8)] + list(zip(u, v))
assert {frozenset(e) for e in G.edges} == {frozenset(e) for e in edges}
centres = (0, 7, 11, 12)
closed = [set(G[c]) | {c} for c in centres]
assert closed == [{0, 8, 9, 10}, {7, 13, 14, 15}, {1, 3, 5, 11}, {2, 4, 6, 12}]
assert set().union(*closed) == set(G) and sum(map(len, closed)) == len(G)
cycles = ((0, 8, 1, 9), (2, 10, 4, 12), (3, 11, 5, 13), (6, 14, 7, 15))
assert all(G.has_edge(row[i], row[(i + 1) % 4]) for row in cycles for i in range(4))
pairs = [frozenset((row[i], row[i + 2])) for row in cycles for i in range(2)]
assert set().union(*pairs) == set(G) and sum(map(len, pairs)) == len(G)
assert all(any(pair <= set(G[w]) for pair in pairs) for w in G)
assert code[(16, g)] == 'D2'
print('Octagonal prism: two row cycles and matching are exactly all edges; closed-neighbourhood partition verified.')
print('Four disjoint 4-cycles and opposite-vertex pairs verified; every open neighbourhood contains a whole pair.')
