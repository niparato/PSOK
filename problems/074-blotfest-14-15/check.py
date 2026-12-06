"""Exact end-of-turn search for the Blotfest extra credit."""
from itertools import combinations

POINTS = range(24)  # point 1 has index 0
FULL = (1 << 24) - 1


def indices(mask):
    while mask:
        low = mask & -mask
        yield low.bit_length() - 1
        mask -= low


def independent(k, d):
    # Choose indices in increasing order; never take both i and i+d.
    def visit(start, mask, left):
        if not left:
            yield mask
        else:
            for i in range(start, 25-left):
                bit = 1 << i
                if not ((mask << d) & bit):
                    yield from visit(i+1, mask | bit, left-1)
    yield from visit(0, 0, k)


def extra_blocks(available, limit):
    points = list(indices(available))
    for k in range(min(limit, len(points))+1):
        for subset in combinations(points, k):
            yield sum(1 << i for i in subset)


def seeds(n, d):
    for stack in (False, True):
        for s in independent(n-2*stack, d):
            must = (s >> d) if stack else 0
            if must.bit_count() > 7:
                continue
            for x in (range(d, 24) if stack else (None,)):
                avoid = s
                a = [int(bool(s & (1 << i))) for i in POINTS]
                if stack:
                    pair = (1 << x) | (1 << (x-d))
                    if pair & (s | must):
                        continue
                    a[x] = 2
                    avoid |= pair
                for b in extra_blocks(FULL ^ (avoid | must), 7-must.bit_count()):
                    yield tuple(a), b | must


def shift(a, i, j):
    v = list(a)
    v[i] -= 1
    if j >= 0:
        v[j] += 1
    return tuple(v)


def moves(a, b, d):
    high = max((i for i in POINTS if a[i]), default=-1)
    for i, count in enumerate(a):
        if count:
            j = i-d
            if j >= 0:
                if not (b >> j) & 1:
                    yield shift(a, i, j)
            elif high < 6 and (j == -1 or i == high):
                yield shift(a, i, j)


def predecessors(states, d):
    return {(shift(a, i, i+d), b) for a, b in states
            for i in range(24-d) if a[i] and not (b >> (i+d)) & 1}


def outcomes(a, b, dice):
    # All unextendible plays; rank by dice used, then by pip sum.
    extended = False
    for d in set(dice):
        rest = list(dice)
        rest.remove(d)
        for child in moves(a, b, d):
            extended = True
            for length, pips, blots in outcomes(child, b, rest):
                yield length+1, pips+d, blots
    if not extended:
        yield 0, 0, a.count(1)


def forced(a, b, dice, length, n):
    # A good path of the proposed length is not enough: check both orders.
    best = (-1, -1)
    good = False
    for k, p, blots in outcomes(a, b, dice):
        if k > length or (k == len(dice) and blots != n):
            return False
        if (k, p) > best:
            best, good = (k, p), blots == n
        elif (k, p) == best:
            good &= blots == n
    return best[0] == length and good


def bad_path(a, b, d, k, n):
    if not k:
        return a.count(1) != n
    return any(bad_path(child, b, d, k-1, n) for child in moves(a, b, d))


def search(n, d):
    last = {(a,b) for a,b in seeds(n,d) if any(moves(a,b,d))}
    print('n, last die, last-step states:', n, d, len(last), flush=True)
    expected = 3104 if (n, d) == (14, 5) else 0
    if len(last) != expected:
        raise AssertionError('last-step count disagrees with the table')
    for e in range(1, 7):
        dice = (d,)*4 if e == d else (e,d)
        layers = last
        for k in range(1, len(dice)+1):
            if k > 1:
                layers = predecessors(layers, e)
                if e == d:
                    layers = {(a,b) for a,b in layers if not bad_path(a,b,d,k,n)}
            for a,b in layers:
                if forced(a,b,dice,k,n):
                    print('witness', a, list(indices(b)), dice, k, flush=True)
                    return True
    return False


def check_source_example():
    # Richard Munitz's first diagram, numbered as printed (X plays down).
    x = [0]*24
    for point in [1,2,3,4,5,11,12,13,20,20,20,21,22,23,24]:
        x[point-1] += 1
    o = [6,6,7,7,8,8,16,16,17,17,18,18,19,19,19]
    b = sum(1 << i for i in POINTS if o.count(i+1) >= 2)
    if len(o) != 15 or sum(x) != 15 or any(x[p-1] for p in o):
        raise AssertionError('illegal example')
    if not forced(tuple(x), b, (5,)*4, 4, 13):
        raise AssertionError('failed source example')
    print('Munitz first diagram: all legal plays of 5-5 give 13 blots.')


if __name__ == '__main__':
    check_source_example()
    if not 6 + 15//2 < 14 <= 15:
        raise AssertionError('pass bound')
    for n in (15,14):
        for d in range(1,7):
            if search(n,d):
                raise SystemExit('Found a witness')
    print('Neither target can be forced.')
