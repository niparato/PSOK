"""Exact checks for PROOF.md. Run with py -3.12 tools/check.py."""

from functools import cache
from itertools import product


def weight(x):
    assert 0 <= x <= 25
    k, r = divmod(x, 3)
    if x == 0:
        return 0
    if r == 1:
        return k + 1
    if r == 2:
        return 9 + k
    return 9 + (k - 1) * (k + 2) // 2


def local_checks():
    w = [weight(x) for x in range(26)]
    assert min(w[1:]) == 1 and w[0] == 0 and w[25] == 9
    assert w[24] == max(w) == 44 and max(w[:7]) == 11
    drops = []
    for x, die in product(range(1, 26), (3, 6)):
        y = max(0, x - die)
        drop = w[x] - w[y]
        drops.append(drop)
        if y:
            # With a hit, include the old minus new weight of the victim.
            z = 25 - y
            drops.append(drop + w[z] - w[25])
            if y % 3 == 0:
                j = y // 3
                assert w[z] == 9 - j and w[y + 3] - w[y] == j + 1
            else:
                assert w[z] >= 9
    assert min(drops) == 1
    print(f'{len(drops)} local step cases: minimum net descent {min(drops)}')
    return w


# One live checker on each side (the other fourteen per side are off).
# There can be no made point; the sole checker is always the farthest.
# A state (x,b) uses the mover's own point and the opponent's own point.
@cache
def small_game(x, b):
    candidates = []
    for order in ((3, 6), (6, 3)):
        a, c = x, b
        used = []
        for d in order:
            if a == 0:
                break
            y = max(0, a - d)
            if y and y + c == 25:
                c = 25
            a = y
            used.append(d)
        candidates.append((a, c, used))
    longest = max(len(used) for _, _, used in candidates)
    high = max(used[0] for _, _, used in candidates if len(used) == longest)
    times = []
    for a, c, used in candidates:
        if not a:
            times.append(1)  # Winning immediately never prolongs play.
        elif len(used) == longest and (longest != 1 or used[0] == high):
            assert weight(a) + weight(c) < weight(x) + weight(b)
            times.append(1 + small_game(c, a))  # Alternate the turn.
    return max(times)


def small_checks():
    times = []
    for x, b in product(range(1, 26), repeat=2):
        if x + b == 25:  # Forbidden shared physical point.
            continue
        turns = small_game(x, b)
        assert 1 <= turns <= 2 * (weight(x) + weight(b)) <= 2640
        times.append(turns)
    print(f'{len(times)} one-live-checker starts up to color swap: '
          f'longest legal continuation {max(times)} rolls')


def word_checks(w):
    cap = 30 * max(w)
    run = 2 * cap
    assert cap == 1320 and run == 2640 < 6000 < 6008
    marked = 2 * 2 * 2  # two colors, two made points, two checkers each
    rest = 30 - marked - 1
    trial_cap = marked * max(w[:7]) + w[25] + rest * max(w)
    tail = 2 * trial_cap
    assert rest == 21 and trial_cap == 1021 and tail == 2042
    max_bar = 15 - 4
    assert max_bar == 11 and 3 * 4 == 12 >= max_bar
    prefix_lengths = []
    for n, align in product(range(1, max_bar + 1), (0, 1)):
        left = n
        doubles = 0
        while left:
            left -= min(left, 4)
            doubles += 1
        assert doubles == (n + 3) // 4
        prefix_lengths.append(align + 2 * doubles - 1)
    assert max(prefix_lengths) == 6 and 6 + tail <= run

    lanes = [i for i in range(1, 7) if i not in (3, 6)]
    assert lanes == [1, 2, 4, 5]
    # Time of each trial in the fixed word, in rolls elapsed before the double.
    t = run
    schedule = []
    for color in (0, 1):
        t += color  # one alignment pass before switching to color 1
        for lane in lanes:
            for _ in range(3):
                assert t % 2 == color
                schedule.append((color, lane))
                t += 1 + (tail + 1)
    assert tail + 1 == 2043
    assert t == 2640 + 2 * 4 * 3 * (1 + 2043) + 1 == 51697 < 54064
    assert 54064 == 9 * 6000 + 8 * 8

    # Prior closed trials freeze the board. In the first open group, only
    # its target's bar count matters until that group has forced a win.
    pairs = list(product((0, 1), lanes))
    for mask, n in product(range(1, 1 << len(pairs)), range(1, max_bar + 1)):
        left = n
        active = None
        for pair in schedule:
            if mask & (1 << pairs.index(pair)):
                assert active is None or active == pair
                active = pair
                left -= min(4, left)
                if left == 0:
                    break
        assert left == 0
    print(f'Bar counts and all nonempty entry masks passed. '
          f'Run / given-position / universal bounds: {run} / {run} / {t}.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    weights = local_checks()
    small_checks()
    word_checks(weights)
