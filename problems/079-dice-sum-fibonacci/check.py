"""Finite exact certificates and small exhaustive tests for PROOF.md."""
from fractions import Fraction as Q


def hits(s, end):
    h = [Q(1)]
    for d in range(1, end + 1):
        h.append(sum(h[max(0, d - s):d]) / s)
    return h


def crossing_hits(s, d):
    # Enumerate every possible prefix until its sum reaches or exceeds d.
    # A successful prefix of length t accounts for s**(d-t) full d-roll words.
    def count(x, t):
        if x >= d:
            return s ** (d - t) if x == d else 0
        return sum(count(x + i, t + 1) for i in range(1, s + 1))

    return Q(count(0, 0), s ** d)


def survival_dp(s, cutoff, targets):
    p = [Q(1)] * (cutoff + s + 1)
    for x in range(cutoff, -1, -1):
        p[x] = Q(0) if x in targets else sum(p[x + 1:x + s + 1]) / s
    return p[0]


def survival_tree(s, cutoff, targets):
    # Return probability mass of all branches that cross without a hit.
    def visit(x, mass):
        if x > cutoff:
            return mass
        if x in targets:
            return Q(0)
        return sum(visit(x + i, mass / s) for i in range(1, s + 1))

    return visit(0, Q(1))


def main():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')

    for s, first, numerators in (
        (4, 7, [6665, 26925, 102625, 418661]),
        (6, 1, [1, 7, 49, 343, 2401, 16807]),
    ):
        end = first + s - 1
        h = hits(s, end)
        for d in range(end + 1):
            assert crossing_hits(s, d) == h[d]
        for d, num in enumerate(numerators, first):
            assert h[d] * s ** d == num
            assert (h[d] >= Q(25, 64) if s == 4 else h[d] <= Q(4, 11))
    q, b = 1 - Q(25, 64), 1 - Q(4, 11)
    assert q == Q(39, 64) and b == Q(7, 11)

    f = [0, 1]
    while len(f) <= 10:
        f.append(f[-1] + f[-2])
    targets = set(f[1:9])
    assert sorted(targets) == [1, 2, 3, 5, 8, 13, 21]
    assert f[7:10] == [13, 21, 34]
    g, next_g = f[9] - f[8], f[10] - f[9]
    assert (g, next_g) == (13, 21) and g - (6 - 1) == 8 >= 7
    for s in (4, 6):
        for cutoff in sorted(targets):
            assert survival_tree(s, cutoff, targets) == survival_dp(s, cutoff, targets)
        if s == 6:
            sub = (4, 6, 6, 6)
            sums = [sum(sub[:t]) for t in range(1, len(sub) + 1)]
            assert all(1 <= i <= s for i in sub)
            assert sums == [4, 10, 16, 22] and targets.isdisjoint(sums)
            assert sums[-1] > f[8] and survival_dp(s, f[8], targets) >= Q(1, s**len(sub))
        p8 = survival_dp(s, f[8], targets)
        p9 = survival_dp(s, f[9], targets | {f[9]})
        assert (p9 <= q * p8 if s == 4 else p9 >= b * p8)

    r, a = Q(13, 8), Q(8, 5)
    assert next_g <= g * r and r**2 >= r + 1
    assert r * q == Q(507, 512) < 1
    assert f[8] + g / (1 - r*q) == 21 + 13 * Q(512, 5)
    assert f[9] >= f[8] * a and 1 + a >= a**2
    assert a * b == Q(56, 55) > 1
    assert Q(f[8], 6) * Q(1, 6**4) == Q(21, 6**5)

    # 3*phi/5 = 3*(1+sqrt(5))/10: nearest four decimal places.
    lo, hi = Q(97075, 100000), Q(97085, 100000)
    assert (lo + hi) / 2 == Q(9708, 10000) and hi < 1
    assert 0 < 10*lo/3 - 1 and (10*lo/3 - 1)**2 < 5 < (10*hi/3 - 1)**2
    print('Exact hit windows, exhaustive small crossings, survival checks and constants passed.')
    print('Four-sided upper ratio: 507/512. Six-sided lower ratio: 56/55.')


if __name__ == '__main__':
    main()
