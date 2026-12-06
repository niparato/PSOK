"""Exact local bounds and a replay of the contest score. No external packages."""
from functools import cache


def potential(p):
    return min(3, (p + 5) // 6)  # off=0, bar=25


# All distances including oversize bearoffs (ignoring other men only adds cases).
for p in range(1, 26):
    for die in range(1, 7):
        q = max(0, p - die)
        assert potential(p) - potential(q) <= int(q < 13)
    assert potential(25) >= potential(p)  # White hits Black


@cache
def max_hits_here(n):
    """First departures of original unhit men from one starting point.

    Waits do not affect n. Departures can always be by moving away in
    this relaxation, but by a first hit here only with one man remaining.
    """
    if n == 0:
        return 0
    options = [max_hits_here(n - 1)]
    if n == 1:
        options.append(1 + max_hits_here(0))
    return max(options)


# In each player's own numbering: 0 is off and 25 is the bar.
start = [0] * 26
for p, n in [(24, 2), (13, 5), (8, 3), (6, 5)]:
    start[p] = n
assert sum(start) == 15
assert all(max_hits_here(n) == 1 for n in range(1, 16))
white_start = {25 - p: start[p] for p in range(1, 25) if start[p]}
assert white_start == {1: 2, 12: 5, 17: 3, 19: 5}
high = (sum(n for p, n in white_start.items() if p >= 13)
        + white_start[12] - max_hits_here(white_start[12]))
low = sum(n * potential(p) for p, n in enumerate(start))
assert (high, low, high + low) == (12, 32, 44)
for first in ['W', 'B']:
    for turns in range(1, 22):
        black_turns = (turns + (first == 'B')) // 2
        capacity = 4 * black_turns - 2 * (first == 'B')
        assert capacity < high + low

# (roll, consecutive sources, in die order as printed); the destination
# is computed, NOT supplied. A repeated source need not mean the same man.
score = [
    ('61', [24, 6]), ('33', [13]*4),
    ('22', [13, 13, 6, 6]), ('55', [13, 8, 10, 10]),
    ('11', [13, 11, 8, 4]), ('33', [24, 8, 8, 8]),
    ('44', [25, 13, 8, 6]), ('22', [25, 23, 21, 19]),
    ('65', []), ('22', [24, 22, 20, 18]),
    ('65', []), ('22', [17, 15, 16, 14]),
    ('65', []), ('66', [13, 12, 10, 10]),
    ('54', []), ('66', [7, 6, 6, 6]),
    ('54', []), ('66', [6, 6, 6, 5]),
    ('54', []), ('55', [5]*4),
    ('44', []), ('44', [4, 4, 3, 1]),
]


def sources(me, other, die):
    for p in ([25] if me[25] else range(1, 25)):
        if not me[p]:
            continue
        q = p - die
        if q > 0:
            if other[25 - q] < 2:
                yield p
        elif not any(me[7:]) and (q == 0 or not any(me[p+1:])):
            yield p


boards = [start.copy(), start.copy()]  # White, Black
histeps = losteps = doubles = 0
for t, (roll, moves) in enumerate(score):
    me, other = boards[t % 2], boards[1 - t % 2]
    assert all(b[0] < 15 for b in boards)  # game not yet over
    dice = list(map(int, roll))
    if dice[0] == dice[1]:
        assert t != 0
        doubles += 1
        dice *= 2
    if not moves:
        assert me[25] and all(not list(sources(me, other, d)) for d in dice)
        continue
    # Every non-pass in this certificate uses ALL dice: no need for
    # length or higher-die comparisons with alternative sequences.
    assert len(moves) == len(dice)
    for p, d in zip(moves, dice):
        assert p in sources(me, other, d), (t + 1, p, d)
        q = max(0, p - d)
        if q and other[25 - q]:
            assert other[25 - q] == 1
            other[25 - q] = 0
            other[25] += 1
        me[p] -= 1
        me[q] += 1
        if t % 2:
            histeps += q >= 13
            losteps += q < 13
        assert all(sum(b) == 15 and min(b) >= 0 for b in boards)
assert len(score) == 22 and doubles == 15
assert (histeps, losteps) == (high, low)
assert boards[0][25] == boards[1][0] == 15
print(f'All local bounds checked: Black needs {high} high and {low} other steps.')
print(f'Packard replay legal: {len(score)} turns, {doubles} doubles; Black all off, White all on bar.')
print('Minimum = 22 turns.')
