"""Exact small-instance checks for PROOF.md; no floating point or random draws."""
from fractions import Fraction as F
from functools import cache
from itertools import product
from math import comb, isqrt


def budget(K, T):
    return (2*K*T*T - 1).bit_length()  # ceil(log2(2KT^2))


@cache
def log_interval(y):
    """log y = 2 sum_{j>=0} z^(2j+1)/(2j+1), by integrating 2/(1-z^2)."""
    assert y > 0
    z = (y - 1) / (y + 1)  # y is a Fraction
    mid = 2*sum(z**j / j for j in range(1, 12, 2))
    err = 2*abs(z)**13 / (13*(1-z*z))
    return mid - err, mid + err


def small_instance(T, ref, means, base, noise):
    # With eta = 12 log(base), every exp(eta*u) in these tests is rational.
    K = len(ref)
    assert sum(ref) == 1 and all(p >= 0 for p in ref)
    L = budget(K, T)
    elo, ehi = (12*v for v in log_interval(base))
    assert 0 < elo <= ehi

    def weight(x):
        exponent = 12*x
        assert exponent.denominator == 1
        return base**int(exponent)

    Zr = sum(q*weight(r) for q, r in zip(ref, means))
    if noise == 'wide':
        # Sum of 16 independent signs divided by 4: cosh(z) <= exp(z^2/2)
        # by (2j)! >= 2^j j!, so this too is conditionally 1-sub-Gaussian.
        laws = [[(r+F(2*i-16, 4), F(comb(16, i), 2**16)) for i in range(17)]
                for r in means]
    else:
        laws = [((r-1, F(1, 2)), (r+1, F(1, 2))) if noise == 'sign' else
                ((F(0), 1-r), (F(1), r)) for r in means]
    traces = [[] for _ in ref]
    moments = [[F(0)]*T for _ in ref]
    counts = [0, 0, 0]
    mass = bad = total_loss_hi = F(0)
    leaves = 0
    predictable = realized = F(0)

    def visit(t, prob, loss_hi, good):
        nonlocal mass, bad, total_loss_hi, leaves, predictable, realized
        if t == T:
            mass += prob
            bad += prob * (not good)
            leaves += 1
            total_loss_hi += prob*loss_hi
            for a, obs in enumerate(traces):
                S = F(0)
                for i in range(T):
                    if i < len(obs):
                        S += obs[i]-means[a]
                    moments[a][i] += prob*S*S
            return

        indices, charges = [], []
        for a, obs in enumerate(traces):
            n, r = len(obs), means[a]
            if n:
                m = sum(obs)/n
                good = good and n*(m-r)**2 <= 2*L
            if not n:
                u = F(1)
                # Verify against a LOWER enclosure of the claimed charge.
                h = elo/2
                counts[0] += 1
            elif n < 2*L*elo**2:
                # In these small trees clipping saturates the optimistic index.
                assert m >= 1 or n*(1-m)**2 <= 2*L
                u = F(1)
                h = u-r  # tighter charge on these optimistic clipped nodes
                assert h >= 0 and n*h*h <= 8*L
                counts[1] += 1
            else:
                assert n >= 2*L*ehi**2  # certify branch despite interval eta
                u = max(F(0), min(F(1), m))
                h = 2*elo*(m-r)**2
                counts[2] += 1
            indices.append(u)
            charges.append(h)

        w = [q*weight(u) for q, u in zip(ref, indices)]
        Zu = sum(w)
        p = [v/Zu for v in w]
        assert sum(p) == 1 and all(v >= 0 for v in p)
        d = [u-r for u, r in zip(indices, means)]
        powers = [weight(-v) for v in d]
        ratio = sum(pa*y for pa, y in zip(p, powers))
        assert ratio == Zr/Zu

        def div_eta_hi(v):
            return v / (elo if v >= 0 else ehi)

        # Direct partition-function loss and its log-tangent upper certificate.
        gap_hi = sum(pa*v for pa, v in zip(p, d)) + div_eta_hi(log_interval(ratio)[1])
        assert gap_hi <= elo/2
        g_hi = [v + div_eta_hi(y-1) for v, y in zip(d, powers)]
        if good:
            assert all(g <= h for g, h in zip(g_hi, charges))
        tangent = sum(pa*g for pa, g in zip(p, g_hi))
        predictable += prob*sum(pa*h for pa, h in zip(p, charges))
        for a, pa in enumerate(p):
            for y, py in laws[a]:
                if pa*py:
                    realized += prob*pa*py*charges[a]
                    traces[a].append(y)
                    n = len(traces[a])
                    ok = n*(sum(traces[a])/n-means[a])**2 <= 2*L
                    visit(t+1, prob*pa*py, loss_hi + min(gap_hi, tangent), good and ok)
                    traces[a].pop()

    visit(0, F(1), F(0), True)
    assert mass == 1 and T*bad <= 1
    if noise == 'wide':
        assert bad > 0
    assert predictable == realized
    assert total_loss_hi <= realized + T*bad*ehi/2
    assert all(v <= n for row in moments for n, v in enumerate(row, 1))
    H = sum(F(1, n) for n in range(1, T+1))
    assert total_loss_hi <= elo*K*(1+8*L+2*H)
    assert total_loss_hi <= elo*K*(19+26*(T.bit_length()-1))
    return leaves, counts


def check_sums():
    rows = 0
    for K, T in product(range(1, 17), range(1, 65)):
        L = budget(K, T)
        assert 2**(L-1) < 2*K*T*T <= 2**L
        H = sum(F(1, n) for n in range(1, T+1))
        assert H <= 1 + (T.bit_length()-1)
        if K <= T:
            assert 2**L <= 4*T**3
            assert 1 + 8*2 + 2 == 19 and 8*3 + 2 == 26
        else:
            assert F(T, 2) <= F(K, 2)
        for eta in (F(1, 16), F(1, 4), F(1, 2), F(1), F(5)):
            # An upward rational enclosure of each early 2*b_n.
            scale = 1 << 20
            total = 0
            for n in range(1, T+1):
                if n >= 2*L*eta**2:
                    break
                hi = isqrt((2*L*scale**2)//n) + 1
                assert n*hi**2 >= 2*L*scale**2
                total += 2*hi
            assert F(total, scale) <= 8*L*eta
            rows += 1
    return rows


def main():
    if not __debug__:
        raise RuntimeError('assertions must be enabled')
    rows = check_sums()
    trees = leaves = 0
    used = [0, 0, 0]
    for T in (1, 4):
        for q in (F(0), F(1, 3), F(1, 2)):
            for r in ((F(0), F(1)), (F(1, 4), F(3, 4))):
                for b in (12, 32, 64):
                    for noise in ('bernoulli', 'sign'):
                        cnt, branches = small_instance(T, (q, 1-q), r, F(b+1, b), noise)
                        used = [x+y for x, y in zip(used, branches)]
                        leaves += cnt
                        trees += 1
    cnt, branches = small_instance(2, (F(1, 3), F(2, 3)), (F(1, 4), F(3, 4)),
                                   F(65, 64), 'wide')
    leaves += cnt
    trees += 1
    used = [x+y for x, y in zip(used, branches)]
    assert all(used)
    print(f'PASS: {trees} exact bandit trees, {leaves} positive-probability histories; '
          f'zero/early/late index checks {used}.')
    print(f'PASS: stopped moments, Gibbs loss and expected bound; {rows} budget/sum grid cases.')


if __name__ == '__main__':
    main()
