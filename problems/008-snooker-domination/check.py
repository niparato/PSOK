"""Independent check (no shared code) of the snooker domination game on ladders P2 x Pm and other
small grids: players alternately pick an unpicked vertex, the player whose pick makes the picked
set dominating wins. Plain memoised search over frozensets; prints the first player's winning
first moves.

  python3 check.py
"""
import sys
from functools import lru_cache

sys.setrecursionlimit(10000)


def grid(k, m):
    cells = [(r, c) for r in range(k) for c in range(m)]
    nb = {v: {v} | {(v[0] + dr, v[1] + dc) for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1))
                     if 0 <= v[0] + dr < k and 0 <= v[1] + dc < m} for v in cells}
    return cells, nb


def solve(k, m):
    cells, nb = grid(k, m)
    allv = frozenset(cells)

    def dominating(s):
        covered = set()
        for v in s:
            covered |= nb[v]
        return covered == allv

    @lru_cache(maxsize=None)
    def mover_wins(s):
        for v in cells:
            if v not in s and dominating(s | {v}):
                return True
        return any(not mover_wins(s | {v}) for v in cells if v not in s)

    first = [v for v in cells if dominating({v}) or not mover_wins(frozenset({v}))]
    return first


for k, m in [(2, 5), (2, 6), (2, 7), (2, 8), (3, 4)]:
    wins = solve(k, m)
    verdict = "N (first player wins)" if wins else "P (second player wins)"
    print(f"P{k} x P{m}: {verdict}" + (f", winning first moves {wins}" if wins else ""))
