"""Independent check (no shared code) of classical vs stotting Maker-Breaker results on small
natural games. A turn has two moves; classical: Breaker moves first in every turn; stotting:
Breaker chooses before every turn who moves first. Plain memoised minimax, no move ordering.

  python3 check.py
"""
from functools import lru_cache
from itertools import combinations


def complete_edges(n):
    return list(combinations(range(n), 2))


def connected(n, es):
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a, b in es:
        parent[find(a)] = find(b)
    return len({find(v) for v in range(n)}) == 1


def spanning_trees(n, edges):
    return [frozenset(i for i, e in enumerate(edges) if e in t)
            for t in combinations(edges, n - 1) if connected(n, t)]


def triangles(n, edges):
    idx = {e: i for i, e in enumerate(edges)}
    return [frozenset({idx[(a, b)], idx[(b, c)], idx[(a, c)]}) for a, b, c in combinations(range(n), 3)]


def solve(board, sets, stotting):
    sets = [frozenset(s) for s in sets]

    @lru_cache(maxsize=None)
    def value(maker, breaker, phase):
        # phase 0: start of a turn, 1: Maker moves second, 2: Breaker moves second
        if any(s <= maker for s in sets):
            return True
        if all(s & breaker for s in sets):
            return False
        free = [e for e in range(board) if e not in maker and e not in breaker]
        if not free:
            return False
        maker_move = lambda nxt: any(value(maker | {e}, breaker, nxt) for e in free)
        breaker_move = lambda nxt: all(value(maker, breaker | {e}, nxt) for e in free)
        if phase == 1:
            return maker_move(0)
        if phase == 2:
            return breaker_move(0)
        if stotting:
            return breaker_move(1) and maker_move(2)
        return breaker_move(1)
    return value(frozenset(), frozenset(), 0)


games = {}
for n in (4, 5):
    es = complete_edges(n)
    games[f"connectivity K{n}"] = (len(es), spanning_trees(n, es))
for n in (5, 6):
    es = complete_edges(n)
    games[f"triangle K{n}"] = (len(es), triangles(n, es))
for name, (board, sets) in games.items():
    print(f"{name}: classical {'Maker' if solve(board, sets, False) else 'Breaker'} wins, "
          f"stotting {'Maker' if solve(board, sets, True) else 'Breaker'} wins")
