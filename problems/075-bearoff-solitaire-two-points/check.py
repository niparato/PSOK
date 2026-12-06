"""Exact finite checks for the two-point bearoff formula."""

from fractions import Fraction
from functools import cache
from math import comb


def moves(board, roll):
    m, n = board
    if not (m or n):
        yield board  # allow a roll list to continue after completion
    elif roll == 2:
        yield (m, n - 1) if n else (m - 1, 0)
    else:
        if m:
            yield m - 1, n
        if n:
            yield m + 1, n - 1


def check_lists(m, n):
    def visit(t, b, greedy, reachable):
        predicted = t >= m + n and t + b >= m + 2 * n
        if ((greedy == (0, 0)) != predicted or
                ((0, 0) in reachable) != predicted):
            raise AssertionError((m, n, t, b, greedy, reachable))
        if t < m + 2 * n:
            for face in (1, 2):
                visit(t + 1, b + (face == 2), min(moves(greedy, face), key=sum),
                      {v for u in reachable for v in moves(u, face)})

    visit(0, 0, (m, n), {(m, n)})


@cache
def optimal(board):
    if board == (0, 0):
        return Fraction(0)
    # Each successor has smaller distance. Minimize separately on each roll.
    return 1 + sum(min(optimal(v) for v in moves(board, face))
                   for face in (1, 2)) / 2


def formula(m, n):
    c, p = m + n, m + 2 * n
    return c + sum(Fraction(sum(comb(t, j) for j in range(p - t)), 2**t)
                   for t in range(c, p))


def boards(limit):
    for n in range(limit // 2 + 1):
        for m in range(limit - 2 * n + 1):
            yield m, n


def main():
    for m, n in boards(8):
        check_lists(m, n)
    for m, n in boards(32):
        actual = optimal((m, n))
        if actual != formula(m, n) or (n == 0 and actual != m):
            raise AssertionError((m, n, actual, formula(m, n)))
    for board, expected in [((0, 1), Fraction(3, 2)), ((1, 1), Fraction(9, 4))]:
        if optimal(board) != expected:
            raise AssertionError((board, optimal(board), expected))
    print('All roll-list checks passed for distance <= 8; formula and optimal'
          ' recurrence agree for distance <= 32. Boundary and examples passed.')


if __name__ == '__main__':
    main()
