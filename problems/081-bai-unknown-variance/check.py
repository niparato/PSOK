"""Exact finite checks for PROOF.md. No log is evaluated numerically."""
from fractions import Fraction as F
from itertools import product
from math import prod


def allocations(total, k):
    if k == 1:
        yield (total,)
    else:
        for h in range(total + 1):
            for tail in allocations(total - h, k - 1):
                yield (h, *tail)


def costs(mu, v, lam):
    """Twice the known KLs and exp(twice the minimized unknown KLs)."""
    saved, factors = [], []
    for x, var, y in zip(mu, v, lam, strict=True):
        assert var > 0
        second_moment = var + (x - y)**2
        saved.append(F(second_moment, var) - 1)
        s = second_moment  # variance minimizing the Gaussian KL
        assert F(second_moment, s) - 1 == 0
        factors.append(F(s, var))
    return saved, factors


def grid_cases():
    count = 0
    L = 6  # allocation denominator; includes uniform weights
    for k in (2, 3):
        ws = list(allocations(L, k))
        alts = [a for a in product(range(-2, 2), repeat=k) if max(a[1:]) > a[0]]
        for gaps in product((1, 2), repeat=k-1):
            mu = (0, *(-d for d in gaps))
            for v in product((1, 4), repeat=k):
                qs = [costs(mu, v, a) for a in alts]
                # Optimizations use identical strict alternatives in the two models.
                known2 = max(min(sum(w*q for w, q in zip(h, t))/L
                                 for t, f in qs) for h in ws)
                exp_unknown2L = max(min(prod(x**w for w, x in zip(h, f))
                                        for t, f in qs) for h in ws)
                assert known2 >= F(min(gaps)**2, 4*k*max(v)) > 0
                for t, f in qs:
                    assert prod(f) >= 1 + sum(t) >= 1 + known2
                # exp(2L J) >= (1+2I)^(L/K), on these finite domains.
                assert exp_unknown2L >= (1 + known2)**(L//k) > 1
                count += 1
    return count


def growing_arms():
    for n in range(1, 7):
        m = n**3
        k = m + 1
        mu = [0] + [-n]*m
        variances = [1]*k
        assert mu.count(max(mu)) == 1 and mu[0] == max(mu)
        for j in range(1, k):
            alt = mu.copy()
            alt[j] = n
            assert max(alt[1:]) > alt[0]
            q, factors = costs(mu, variances, alt)
            assert sum(q) == q[j] == 4*n*n
            assert prod(factors) == factors[j] == 1 + 4*n*n
            assert factors[j] <= (1 + 2*n)**2
        if n <= 2:
            for h in allocations(k, k):
                assert sum(h) == k and m*min(h[1:]) <= k
        for z, rival in product(range(-2*n, 2*n + 1), repeat=2):
            if rival > z:
                u = rival + n
                assert u-z > n
                assert 2*(u*u + z*z) == (u-z)**2 + (u+z)**2 >= n*n
        low_i = F(n*n, 4*k)
        high_i = F(4*n*n, 2*m)
        high_j = F(2*2*n, 2*m)  # log(1+2n) <= 2n, by integration
        assert 0 < low_i <= high_i
        assert 1/high_i == F(n, 2) and 1/high_j == F(n*n, 2)
        assert low_i/high_j == F(n*m, 8*k) >= F(n, 16)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('checks require assertions enabled')
    count = grid_cases()
    growing_arms()
    print(f'Passed: {count} exact grid max-inf comparisons; growing-arm certificates for n=1 through 6.')
