"""Replay the listed cooperative games from the standard opening, then count final boards.
Coordinates are from the mover's perspective (25 = bar, 0 = off). Each row gives
both dice, then source points in die order (reverse the dice in the row if needed).
"""
from pathlib import Path


def flip(b):
    return tuple(-a for a in reversed(b))


def initial():
    b = [0] * 26
    for p, n in [(24, 2), (13, 5), (8, 3), (6, 5)]:
        b[p], b[25-p] = n, -n
    return tuple(b)


def moves(b, d):
    high = max((p for p in range(1, 26) if b[p] > 0), default=0)
    for p in ([25] if high == 25 else range(1, high + 1)):
        if b[p] <= 0:
            continue
        q = max(0, p-d)
        if (q and b[q] < -1) or (not q and (high > 6 or (p < d and p < high))):
            continue
        c = list(b)
        c[p] -= 1
        if q:
            if c[q] == -1:
                c[0] -= 1
                c[q] = 0
            c[q] += 1
        yield p, tuple(c)


def plays(b, a, d):
    # Enumerate terminal sequences, then enforce the maximum-use and higher-die rules.
    done = {}
    def visit(c, dice, seq):
        extended = False
        if dice:
            for p, child in moves(c, dice[0]):
                extended = True
                visit(child, dice[1:], seq + ((dice[0], p),))
        if not extended:
            done[seq] = c
    visit(b, (a,)*4 if a == d else (a, d), ())
    if a != d:
        visit(b, (d, a), ())
    def rank(seq):
        return len(seq), seq[0][0] if len(seq) == 1 else 0
    best = max(map(rank, done))
    return {s: c for s, c in done.items() if rank(s) == best}


def main():
    values = [2226, 2138, 2052, 1965, 1869, 1761]
    for d, value in enumerate(values, 1):
        b = initial()
        turns = 0
        for row in (Path(__file__).parent / 'results' / f'game{d}.txt').read_text().splitlines():
            a, e, *src = map(int, row.split())
            assert 1 <= a <= 6 and 1 <= e <= 6 and (turns or a != e)
            seq = tuple(zip((a,)*4 if a == e else (a, e), src))
            assert len(seq) == len(src)
            b = flip(plays(b, a, e)[seq])
            assert max(b) > 0 and min(b) < 0
            turns += 1
            if d == 2 and turns == 35:
                from brute import flows, plays as brute_ones
                short = plays(b, 1, 1)
                assert set(short) == {((1, 21),)}
                own, opp = [max(v, 0) for v in b[:25]], [max(-v, 0) for v in b[:25]]
                assert brute_ones(own, opp) == (1, 1) and flows(own, opp, 1) == 1
                print("game 2 after turn 35: only 21/20, one move required")
        count = len(set(plays(b, d, d).values()))
        assert count == value, (d, count)
        print(f'{d}-{d}: {turns} turns, {count} distinct boards')


if __name__ == '__main__':
    main()
