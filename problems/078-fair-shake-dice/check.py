"""Exact finite checks for PROOF.md. Run with py -3.12 tools/check.py."""
from fractions import Fraction as F
from itertools import combinations_with_replacement, product
from math import comb


def convolve(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return tuple(out)


def law(dice):
    c = (1,)
    for die in dice:
        c = convolve(c, die)
    return c


def norm2(c):
    return sum(x * x for x in c)


def deviation(c):
    u = F(1, len(c))
    return sum((x - u) ** 2 for x in c)


def pattern(m, n):
    L = (n - 2) * (2*m - 1) + 2*m
    special = (F(m, L),) + (F(2*m - 1, L),) * (n - 2) + (F(m, L),)
    end = (F(1, 2),) + (0,) * (n - 2) + (F(1, 2),)
    return (special,) + (end,) * (m - 1)


def cube_checks():
    cases = 0
    for N in range(2, 5):
        size = 1 << N
        for b in range(1, N, 2):
            # A family is valid iff removing its least vertex leaves a valid
            # family and every remaining vertex is near the removed one.
            near = [sum(1 << y for y in range(size) if (x ^ y).bit_count() <= b)
                    for x in range(size)]
            valid = bytearray(1 << size)
            valid[0] = 1
            largest = 0
            for f in range(1, 1 << size):
                bit = f & -f
                rest = f ^ bit
                if valid[rest] and not rest & ~near[bit.bit_length() - 1]:
                    valid[f] = 1
                    largest = max(largest, f.bit_count())
            assert largest == 2 * sum(comb(N-1, i) for i in range((b+1)//2))
            cases += len(valid)
    return cases


def pair_checks():
    cases = 0
    for m, n in product(range(3, 8), range(2, 10)):
        d = n - 1
        dice = pattern(m, n)
        assert all(min(p) >= 0 and sum(p) == 1 for p in dice)
        star = law(dice)
        L = (n-2)*(2*m-1) + 2*m
        B = [comb(m-1, j) for j in range(m)]
        T = F(sum(x*x for x in B), 2**(m-1))
        K = F(2*m-1, L * 2**(m-1))
        w = []
        for s in range(m*d+1):
            j, rem = divmod(s, d)
            if rem:
                w.append(B[j])
            else:
                w.append(F(m, 2*m-1)*comb(m, j))
        assert star == tuple(K*x for x in w)
        assert norm2(star) == K*T
        assert deviation(star) == (F((2*m-1)*comb(2*m-2, m-1), L * 4**(m-1))
                                   - F(1, m*d+1))
        if (m, n) == (3, 5):
            assert tuple(21*x for x in dice[0]) == (3, 5, 5, 5, 3)
            assert dice[1] == dice[2] == (F(1, 2), 0, 0, 0, F(1, 2))
        # Integer counts: even a repeated pair contributes two bit choices.
        pairs = [tuple(int(i == t) + int(i == d-t) for i in range(n))
                 for t in range(d//2+1)]
        for indices in combinations_with_replacement(range(len(pairs)), m):
            counts = law(pairs[i] for i in indices)
            assert sum(counts) == 2**m
            dot = sum(a*b for a, b in zip(counts, w, strict=True))
            assert dot >= 2**m * T
            if indices[-2] == 0:
                assert dot == 2**m * T
            if all(counts[s] == 0 for s in range(0, m*d+1, d)):
                for k in range(1, (m-1)//2+1):
                    assert sum(counts[:k*d]) <= 2*sum(B[:k])
            cases += 1
    return cases


def grid_checks():
    cases = 0
    for m, n in [(3, 2), (4, 2), (3, 3), (4, 3), (3, 4)]:
        proposed = pattern(m, n)
        star = law(proposed)
        best = deviation(star)
        grid = {tuple(F(x, 3) for x in weights)
                for weights in product(range(4), repeat=n) if sum(weights) == 3}
        grid.update(proposed)
        for dice in combinations_with_replacement(sorted(grid), m):
            c = law(dice)
            assert sum(c) == 1 and min(c) >= 0
            D = deviation(c)
            assert D == norm2(c) - F(1, m*(n-1)+1)
            assert D >= best
            assert (D == best) == (dice == tuple(sorted(proposed)))
            for i, a in enumerate(dice):
                if i and a == dice[i-1]:
                    continue
                rev = law(dice[:i] + (a[::-1],) + dice[i+1:])
                sym = tuple((x+y)*F(1, 2) for x, y in zip(a, reversed(a)))
                after = law(dice[:i] + (sym,) + dice[i+1:])
                drop = norm2(c) - norm2(after)
                assert norm2(c) == norm2(rev)
                assert 4*drop == sum((x-y)**2 for x, y in zip(c, rev, strict=True))
                assert (drop > 0) == (a != a[::-1])
            cases += 1
    return cases


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Checks require assertions enabled')
    print('Cube bound: checked', cube_checks(), 'family/bound combinations.')
    print('Supporting inequality and pattern formulas: checked', pair_checks(), 'pair tuples.')
    print('Direct D, equality and symmetrization: checked', grid_checks(), 'rational dice tuples.')
    print('All exact checks passed.')
