"""Exact first-move enumeration for the boards in PROOF.md."""
from fractions import Fraction as Q
from functools import cache
from math import factorial, prod
from itertools import combinations, permutations


@cache
def win(board):
    # Top-to-bottom row lengths. P(empty)=1 encodes losing on poison.
    if not board:
        return Q(1)
    total = Q(0)
    for i, width in enumerate(board):
        for j in range(width):
            # Zero-based (i,j): delete precisely rows >=i AND columns >=j.
            tail = tuple(min(j, w) for w in board[i:] if j > 0)
            total += 1 - win(board[:i] + tail)
    return total / sum(board)


def moment(i, j):
    return Q(factorial(i) * factorial(j), factorial(i + j + 1))


def check(a, b, e):
    board = (1 + a, 1 + e) + (1,) * (b - 1)
    n = sum(board)
    s = a + b
    assert n == s + 1 + e
    ru = (a - 1) * (b - 1)
    k, tk = (moment(i, s) - (s - 2) * moment(i + 1, s - 1)
             + ru * moment(i + 2, s - 2) for i in (0, 1))
    den = (s - 1) * s * (s + 1)
    assert k == Q(2 * a * b, den)
    assert tk == Q(6 * a * b - (s - 1) * (s + 2), den * (s + 2))
    if e:
        num = 2 * a * b * (s - 4) + 2 * (s - 1) * (s + 2)
        den *= s + 2
        if s == 2:
            assert a * b == 1 and num == 4
        if s == 3:
            assert a * b == 2 and num == 16
    else:
        num = 2 * a * b
    d = 1 - 2 * win(board)
    assert d == Q(num, den) == k - 2 * e * tk, (board, d)
    assert Q(1, n**4) <= d <= Q(1, n)
    assert 0 < Q(1, 4 * n**4) < d / 2 < Q(1, n)


def partitions(n, cap):
    if n == 0:
        yield ()
    for j in range(1, min(n, cap) + 1):
        for rest in partitions(n - j, j):
            yield (j,) + rest


def check_gap(b, d):
    n = sum(b)
    gap = d / 2
    assert Q(1, n*(n-1)) <= gap <= Q(1, 2*n), (b, gap)
    assert 0 < Q(1, 2*n**2) < gap < Q(1, n)
    if b[1:] == (1,) or (b[0] == 2 and b[1] == 1):
        assert gap == Q(1, n*(n-1)), b


def search():
    count = 0
    for n in range(3, 29):
        for b in partitions(n, n):
            if len(b) > 1 and b[0] > 1:
                d = 1 - 2 * win(b)
                assert 0 < n * d <= 1, (b, d)
                check_gap(b, d)
                count += 1
                width = max(b[0], len(b))
                j = 0
                while 4**(j + 1) <= width:
                    j += 1
                assert abs(d) <= Q(191, 192)**j
    assert count == 18404
    print(f'No counterexample among all {count} nonlinear boards through size 28.')


def new_search():
    count = 0
    for n in range(29, 37):
        for b in partitions(n, n):
            if min(len(b), b[0]) < 3 or n - max(len(b), b[0]) <= 22:
                continue
            if n - len(b) - b[0] + 1 <= 1:
                continue
            d = 1 - 2 * win(b)
            assert 0 < n * d <= 1, (b, d)
            check_gap(b, d)
            count += 1
    assert count == 24638
    print(f'No counterexample among {count} previously uncovered shapes of sizes 29..36.')


def falling(z, j):
    return prod(range(z - j + 1, z + 1))


def check_ranks(k, lower):
    core = (k,) + lower
    cells = [(i, j) for i, w in enumerate(core) for j in range(w)]
    v = len(cells)
    m = sum(lower)
    signed = [0] * (m + 2)
    for order in permutations(cells):
        alive = set(cells)
        turns = 0
        rank = next(r for r, (i, _) in enumerate(order, 1) if i == 0)
        for i, j in order:
            if (i, j) in alive:
                turns += 1
                alive = {(a, b) for a, b in alive if a < i or b < j}
        signed[rank] += (-1)**(turns - 1)
    for x in range(9):
        n = v + x
        d = sum(Q(signed[i] * falling(v, i) * (v - i - (i-1)*x),
                  factorial(v) * falling(n, i+1)) for i in range(1, m+2))
        assert d == 1 - 2 * win((k+x,) + lower)


def long_rows(limit):
    count = 0
    for m in range(1, limit + 1):
        for lower in partitions(m, m):
            k = max(2, lower[0])
            if k + m <= 7:
                check_ranks(k, lower)
            vals = []
            for x in range(m + 2):
                n = k + x + m
                d = 1 - 2 * win((k + x,) + lower)
                check_gap((k + x,) + lower, d)
                assert Q(1, factorial(n)) <= d <= Q(1, n)
                assert abs(d) * n**2 <= 4*(k+m)**2
                h = falling(n, m + 2) * d
                vals.append(h)
            for j in range(m + 1):
                assert vals[0] >= 0 and (j > 0 or vals[0] > 0), (lower, j, vals[0])
                vals = [b - a for a, b in zip(vals, vals[1:])]
            assert vals == [0], lower
            count += 1
    assert limit == 22 and count == 4507
    print(f'Positive Newton certificates for all {count} lower shapes of size 1..{limit}.')


def check_pairs():
    # Independent of win(): delete two coordinate up-sets at once.
    bias = {(1,): Q(1)}
    for n in range(2, 19):
        for b in partitions(n, n):
            cells = [(i, j) for i, w in enumerate(b) for j in range(w)]
            total = Q(0)
            for (i, j), (k, l) in combinations(cells, 2):
                if i == k or j <= l:  # row-major order gives i <= k
                    continue
                row_counts = [0] * len(b)
                for r, c in cells:
                    if (r < i or c < j) and (r < k or c < l):
                        row_counts[r] += 1
                after = tuple(w for w in row_counts if w)
                total += bias[after]
            d = bias[b] = 2 * total / (n*(n-1))
            assert d == 1 - 2*win(b), b
            if len(b) >= 2 and b[0] >= 2:
                check_gap(b, d)
            else:
                assert d == 0
    print('Incomparable-pair recursion agrees with first moves on all boards through size 18.')


def block_check():
    # First stage w=1: rank arrays for row one and (padded) row two.
    good = 0
    for ranks in permutations(range(8)):
        if ranks[5] != 0 or set(ranks[2:4]) != {1, 2}:
            continue
        good += 1
        flipped = ranks[:2] + ranks[2:4][::-1] + ranks[4:]
        for second in range(5):
            def turns(p):
                return (sum(p[j] == min(p[:j+1]) for j in range(4))
                        + sum(p[4+j] == min(p[:j+1] + p[4:5+j]) for j in range(second)))
            assert abs(turns(ranks) - turns(flipped)) == 1
    p = Q(1, 8) * Q(2, 7) * Q(1, 6)
    assert Q(good, factorial(8)) == p >= Q(1, 192)
    print('Block swap reverses parity for every successful first-stage order, including padding.')


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    new_search()
    search()
    check_pairs()
    block_check()
    long_rows(22)
    count = 0
    for m in range(1, 14):
        assert win((m,)) == win((1,) * m) == (Q(0) if m == 1 else Q(1, 2))
    for a in range(1, 13):
        for b in range(1, 13):
            for e in (0, 1):
                check(a, b, e)
                count += 1
    print(f'OK: {count} boards, both arm lengths 1..12, with and without (2,2).')
    print('Exact first-move probabilities, integrals, signs, line cases and gap bounds agree.')


if __name__ == '__main__':
    main()
