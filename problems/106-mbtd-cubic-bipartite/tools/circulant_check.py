"""Where the graphs of the proof of Theorem 1.6 (u_i adjacent to v_i, v_(i+1), v_(i+2), indices mod m) fall in the
verified classification: for m = 3..10 find the stored graph isomorphic to it (labelg canonical forms) and print its
class from harness_out/artifacts/claim/result.json, value. Run on Linux with nauty's labelg.
Read the printed v_(i+i) in the source proof as a typo for v_(i+1).
usage: python3 tools/circulant_check.py tools/geng_6_20.json harness_out/artifacts/claim/result.json"""
import json
import shutil
import subprocess
import sys

import networkx as nx

lists = {int(k): v for k, v in json.loads(open(sys.argv[1], 'rb').read()).items()}
claim = json.loads(open(sys.argv[2], encoding='utf-8').read())['value']
order = [(n, g) for n in range(6, 21, 2) for g in lists[n]]
assert len(claim) == 2 * len(order), 'claim length differs'
code = {key: claim[2 * i:2 * i + 2] for i, key in enumerate(order)}
print('Class source: harness_out/artifacts/claim/result.json, value')
print('Digit = min(tdom, 2); 2 means tdom >= 2, not tdom = 2.')
print('Theorem 1.6 proof, Section 2, p.23: read v_(i+i) as v_(i+1).')


def canon(g6s):
    return subprocess.run([shutil.which('labelg') or 'nauty-labelg', '-q'], input='\n'.join(g6s) + '\n', capture_output=True, text=True, check=True).stdout.split()


for m in range(3, 11):
    G = nx.Graph()
    G.add_edges_from((('u', i), ('v', (i + j) % m)) for i in range(m) for j in range(3))
    G = nx.convert_node_labels_to_integers(G)
    g6 = nx.to_graph6_bytes(G, header=False).decode().strip()
    n = 2 * m
    target = canon([g6])[0]
    hits = [g for g, c in zip(lists[n], canon(lists[n])) if c == target]
    assert len(hits) == 1, (m, len(hits))
    print(f'm={m} (n={n}): connected cubic bipartite {nx.is_connected(G)}; class {code[(n, hits[0])]}; graph6 {hits[0]}')
