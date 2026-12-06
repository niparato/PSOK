"""Completeness and duplicate check of tools/geng_6_20.json (run on Linux with nauty: geng, genbg, labelg on PATH).
1) re-run geng -c -b -d3 -D3 and compare with the stored lists (same order);
2) generate the same graphs a second way with genbg -c -d3:3 -D3:3 m m (bipartite generator, a different algorithm),
   put both lists in canonical form with labelg and compare the sets;
3) no two stored graphs of the same order are isomorphic (distinct canonical forms), and each is connected, cubic and
   bipartite (networkx);
4) print the nauty version and the SHA-256 of the stored file.
usage: python3 list_check.py geng_6_20.json"""
import hashlib
import json
import subprocess
import sys

import networkx as nx


def run(args, data=None):
    return subprocess.run(args, input=data, capture_output=True, text=True, check=True).stdout.split()


path = sys.argv[1]
raw = open(path, 'rb').read()
lists = {int(k): v for k, v in json.loads(raw).items()}
ok = True
for n in sorted(lists):
    m = n // 2
    stored = lists[n]
    again = run(['geng', '-c', '-b', '-d3', '-D3', '-q', str(n)])
    canon_geng = run(['labelg', '-q'], '\n'.join(stored) + '\n')
    canon_genbg = set(run(['labelg', '-q'], '\n'.join(run(['genbg', '-c', '-q', '-d3:3', '-D3:3', str(m), str(m)])) + '\n'))
    graphs = [nx.from_graph6_bytes(g.encode()) for g in stored]
    valid = all(nx.is_connected(G) and nx.is_bipartite(G) and all(d == 3 for _, d in G.degree()) and len(G) == n for G in graphs)
    same_order = again == stored
    distinct = len(set(canon_geng)) == len(stored)
    same_set = set(canon_geng) == canon_genbg
    ok &= same_order and distinct and same_set and valid
    print(f'n={n}: stored {len(stored)}, geng again identical {same_order}, pairwise non-isomorphic {distinct}, '
          f'genbg classes {len(canon_genbg)} same set {same_set}, all connected cubic bipartite {valid}')
version = subprocess.run(['geng', '--version'], capture_output=True, text=True)
print('nauty:', (version.stdout + version.stderr).strip().splitlines()[0] if (version.stdout + version.stderr).strip() else 'unknown')
# Hash of the content in a fixed form (keys sorted, no spaces), so that a CRLF checkout of the file gives the same value.
canonical = json.dumps({str(k): v for k, v in sorted(lists.items())}, separators=(',', ':')).encode()
print('sha256 of the lists (json, keys sorted, no spaces):', hashlib.sha256(canonical).hexdigest())
print('ALL OK' if ok else 'PROBLEM')
