"""Calibration data for the F1 spec: classify every connected cubic bipartite graph on n vertices (geng -c -b -d3 -D3)
by the outcome of the Maker-Breaker total domination game (D: Dominator wins both games, S: Staller wins both,
N: the first player wins) and by tdom (1, or >= 2 when V splits into two total dominating sets).
Plain search on the whole graph (no bipartite decomposition), with two sound shortcuts: a player who can finish
(Staller: complete a neighbourhood) does so, and Dominator must block a neighbourhood that has one free vertex left.
usage: python3 mbtd_classify.py 6 8 10 12 14 16
"""
import json
import multiprocessing as mp
import subprocess
import sys
from functools import lru_cache

import networkx as nx


def classify(g6):
    G = nx.from_graph6_bytes(g6.encode())
    n = G.number_of_nodes()
    nb = [sum(1 << u for u in G[v]) for v in range(n)]
    hyper = tuple(sorted(set(nb)))
    full = (1 << n) - 1

    @lru_cache(maxsize=None)
    def staller_wins(d, s, staller_to_move):
        live = [h for h in hyper if not h & d]
        if not live:
            return False                      # every neighbourhood has a Dominator vertex: his set is total dominating
        if any(not h & ~s for h in live):
            return True                       # Staller owns a whole neighbourhood
        free = full & ~(d | s)
        last = {h & ~s for h in live if (h & ~s) & ((h & ~s) - 1) == 0}  # live neighbourhoods with one free vertex
        if staller_to_move:
            if last:
                return True
            return any(staller_wins(d, s | 1 << v, False) for v in range(n) if free >> v & 1)
        if len(last) >= 2:
            return True                       # two different vertices to block, only one move
        if last:
            return staller_wins(d | last.pop(), s, True)
        return all(staller_wins(d | 1 << v, s, True) for v in range(n) if free >> v & 1)

    s_game = staller_wins(0, 0, True)         # Staller first
    d_game = staller_wins(0, 0, False)        # Dominator first
    cls = 'S' if d_game else ('N' if s_game else 'D')   # d_game won by Staller implies s_game too (extra move never hurts)
    assert not (d_game and not s_game)
    tds = lambda a: all(m & a for m in nb)
    tdom2 = any(tds(a) and tds(full & ~a) for a in range(1, 1 << n) if a & 1)
    return g6, n, cls, tdom2


def main():
    out = {}
    with mp.get_context('fork').Pool(16) as pool:
        for n in map(int, sys.argv[1:]):
            g6s = subprocess.run(['geng', '-c', '-b', '-d3', '-D3', '-q', str(n)], capture_output=True, text=True, check=True).stdout.split()
            rows = pool.map(classify, g6s)
            table = {f'{c}_tdom{"2" if t else "1"}': 0 for c in 'DNS' for t in (False, True)}
            for _, _, c, t in rows:
                table[f'{c}_tdom{"2" if t else "1"}'] += 1
            out[n] = {'graphs': len(rows), 'counts': table, 'not_D': [[g, c, 2 if t else 1] for g, _, c, t in rows if c != 'D']}
            print(n, len(rows), json.dumps(table), flush=True)
    print(json.dumps(out))


if __name__ == '__main__':
    main()
