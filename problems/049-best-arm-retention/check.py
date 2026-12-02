"""Exact checks for the two-gap BAR lower bound. No sampling or floating point."""
from fractions import Fraction as F


def parameters(s, b):
    n = s * s
    return n, b * b, F(1, 128 * n * b), F(1, 16 * b), F(s, 32 * b)


def check_arithmetic(s, b):
    n, L, r, e, d = parameters(s, b)
    assert n >= 4 and 0 < e <= F(1, 4) and 0 < d <= F(1, 4)
    assert b * b == L and F(b, s)**2 == F(L, n)
    early_penalty = 2*e*b + 4*e**2*L
    pull_penalty = 2*d*F(b, s) + 4*d**2*L/n
    assert early_penalty == F(9, 64) and pull_penalty == F(17, 256)
    # The lower bound from (3)+(4) is affine in p; check both endpoints.
    for p in (0, 1):
        assert p - early_penalty + (1-F(1, n))*(1-p) - pull_penalty >= F(139, 256)
    assert n*r/e == F(1, 8) and F(139, 256)-n*r/e == F(107, 256) > F(1, 4)
    assert d*L/4 == F(s*b, 128) and 1/(n*r) == 128*b
    assert (d*L/4)/(128*b) == F(s, 16384)


def check_ratios():
    # Every path ratio for a particular arm depends only on these two counts.
    for h in (F(1, 4), F(1, 32), F(1, 80), F(3, 160)):
        for pulls in range(17):
            for heads in range(pulls+1):
                tails = pulls-heads
                ratio = (1+2*h)**heads * (1-2*h)**tails
                assert ratio >= 1 + 2*h*(heads-tails) - 4*h*h*pulls


def finite_experiment():
    n, L, r, e, d = parameters(2, 2)
    # At a node, small[i] and large[i] are its reach probabilities under
    # the respective instances with special arm i, for the actions so far.
    def minimum(t, small, large):
        if t == L:
            return F(0)  # no more capped regret, and stopping now is not early
        # If we stop, enumerate each retained (n-1)-set by its missing arm.
        best = min(small)
        for arm in range(n):
            cost = sum(large[i] for i in range(n) if i != arm) / (n*L)
            for bit in (0, 1):
                sign = 2*bit-1
                def branch(weights, gap):
                    return [w*(F(1, 2) + (sign*gap if i == arm else 0))
                            for i, w in enumerate(weights)]
                cost += minimum(t+1, branch(small, e), branch(large, d))
            best = min(best, cost)
        return best

    # Each conditional randomized decision is a mixture of pure decisions,
    # so optimizing separately at every history includes randomized policies.
    optimum = minimum(0, [F(1)]*n, [F(1)]*n)
    assert optimum >= F(139, 256)
    assert (optimum-n*r/e)*d*L >= d*L/4
    return optimum


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('run without -O to enable the checks')
    for s in (*range(2, 33), 16385, 32768):
        for b in (s, s+1, s*s):
            check_arithmetic(s, b)
    check_ratios()
    optimum = finite_experiment()
    print(f'Exact minimum U+V for n=4, m=3, L=4: {optimum} >= 139/256.')
    print('Parameter arithmetic, path likelihood bounds, and finite policy-tree check passed.')
