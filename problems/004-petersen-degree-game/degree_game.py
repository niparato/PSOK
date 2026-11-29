"""1-degree Maker-Breaker game on a graph (Győrffy, arXiv 2608.11007, Definition 2, t = 1).

Maker and Breaker alternately claim unclaimed edges, Maker first. Maker wins by claiming all
edges at some vertex; Breaker wins by claiming at least one edge at every vertex.
Observation 10 conjectures that Maker wins on the Petersen graph. Exhaustive search.

  python3 degree_game.py
"""
import sys
from functools import lru_cache
from itertools import combinations

sys.setrecursionlimit(10000)


def solve(n, edges):
    m = len(edges)
    at = [[i for i, e in enumerate(edges) if v in e] for v in range(n)]
    vmask = [sum(1 << i for i in at[v]) for v in range(n)]
    full = (1 << m) - 1

    def maker_won(mk):
        return any(vm & mk == vm for vm in vmask)

    def breaker_won(bk):
        return all(vm & bk for vm in vmask)

    @lru_cache(maxsize=None)
    def maker(mk, bk):  # Maker to move; True if Maker wins
        free = full & ~mk & ~bk
        if breaker_won(bk) or not free:
            return False
        return any(maker_won(mk | 1 << i) or breaker(mk | 1 << i, bk)
                   for i in range(m) if free >> i & 1)

    @lru_cache(maxsize=None)
    def breaker(mk, bk):  # Breaker to move; True if Maker wins
        free = full & ~mk & ~bk
        if not free:
            return False
        return all(maker(mk, bk | 1 << i) for i in range(m) if free >> i & 1)

    win = maker(0, 0)
    return win, maker.cache_info().currsize + breaker.cache_info().currsize


def cycle_edges(vs):
    return [(vs[i], vs[(i + 1) % len(vs)]) for i in range(len(vs))]


def mobius(k):  # Möbius ladder M_k: cycle on 2k vertices plus the k long diagonals
    return 2 * k, cycle_edges(list(range(2 * k))) + [(i, i + k) for i in range(k)]


GRAPHS = {
    "K4 (Breaker, Obs. 9)": (4, list(combinations(range(4), 2))),
    "K3,3 (Breaker, Obs. 9)": (6, [(a, b) for a in range(3) for b in range(3, 6)]),
    "Wagner M4 (Breaker, Obs. 9)": mobius(4),
    "Q3 (Breaker, Lemma 6)": (8, [(a, a ^ (1 << j)) for a in range(8) for j in range(3) if a < a ^ (1 << j)]),
    "Moebius M5 (Maker, Obs. 10)": mobius(5),
    "Petersen (conjectured Maker)": (10, cycle_edges([0, 1, 2, 3, 4]) + [(i, i + 5) for i in range(5)]
                                     + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]),
}

for name, (n, edges) in GRAPHS.items():
    assert all(sum(v in e for e in edges) == 3 for v in range(n)), name  # 3-regular
    win, states = solve(n, edges)
    print(f"{name}: {'MAKER wins' if win else 'BREAKER wins'} | {len(edges)} edges, {states} states")
