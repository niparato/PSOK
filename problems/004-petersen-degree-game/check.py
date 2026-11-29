"""Independent re-check of degree_game.py (no shared code): the board is a tuple of owners
per edge, and a negamax returns how many Maker moves a win takes under best play (None if
Breaker wins). Petersen graph only, plus Q3 and M5 as controls.

  python3 check.py
"""
from functools import lru_cache

FREE, MAKER, BREAKER = 0, 1, 2


def build(edges, n):
    inc = [tuple(i for i, (a, b) in enumerate(edges) if v in (a, b)) for v in range(n)]

    @lru_cache(maxsize=None)
    def value(board, maker_to_move):
        """Fewest further Maker moves to force a win, or None if Breaker wins."""
        free = [i for i, o in enumerate(board) if o == FREE]
        if all(any(board[i] == BREAKER for i in es) for es in inc) or not free:
            return None
        results = []
        for i in free:
            nb = board[:i] + ((MAKER if maker_to_move else BREAKER),) + board[i + 1:]
            if maker_to_move and any(all(nb[j] == MAKER for j in es) for es in inc):
                return 1  # immediate win
            r = value(nb, not maker_to_move)
            results.append(None if r is None else r + (1 if maker_to_move else 0))
        if maker_to_move:
            wins = [r for r in results if r is not None]
            return min(wins) if wins else None
        return None if any(r is None for r in results) else max(results)

    return value((FREE,) * len(edges), True)


def ring(k):
    return [(i, (i + 1) % k) for i in range(k)]


petersen = ring(5) + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
q3 = [(a, a ^ b) for a in range(8) for b in (1, 2, 4) if a < a ^ b]
m5 = ring(10) + [(i, i + 5) for i in range(5)]
for name, edges, n in [("Q3", q3, 8), ("Moebius M5", m5, 10), ("Petersen", petersen, 10)]:
    v = build(edges, n)
    print(f"{name}: " + ("Breaker wins" if v is None else f"Maker wins, in {v} Maker moves under best play"))
