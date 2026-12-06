"""Exact certificates for PROOF.md (Python 3.12, standard library)."""
from collections import Counter
from fractions import Fraction
from itertools import accumulate, combinations_with_replacement, product
from math import comb, factorial, prod


PEAKS = [(32, 1), (37, 3), (47, 4), (56, 5), (63, 6), (70, 7),
         (80, 8), (89, 9), (97, 10), (100, 11)]


def require(test, message):
    if not test:
        raise AssertionError(message)


def roll(x):
    """Sum the five shifts by 2,...,6, treating out-of-range entries as 0."""
    z = list(accumulate(x))
    y = [0, 0] + z[:-2]
    y[7:] = [a-b for a, b in zip(y[7:], z)]
    return y


def laws():
    # Independent score distributions for the direct small-state Bellman check.
    actions = []
    for d in range(1, 11):
        cnt = Counter()
        for faces in combinations_with_replacement(range(1, 7), d):
            k = factorial(d) // prod(factorial(m) for m in Counter(faces).values())
            cnt[0 if 1 in faces else sum(faces)] += k
        require(sum(cnt.values()) == 6**d and cnt[0] == 6**d-5**d, 'throw weights')
        if d <= 4:
            raw = Counter(0 if 1 in t else sum(t) for t in product(range(1, 7), repeat=d))
            require(raw == cnt, 'ordered throws')
        actions.append([(s, v*6**(10-d)) for s, v in cnt.items()])
    return actions


def transition_moments(actions):
    # Bellman expansion: first two moments from the independently counted laws.
    for cap in range(1, 11):
        means = [4*d*Fraction(5, 6)**d for d in range(1, cap+1)]
        mu = max(means)
        opt = [d for d in range(1, cap+1) if means[d-1] == mu]
        require(opt == ([cap] if cap <= 5 else [5, 6]), 'mean maximizers')
        seconds = []
        for d, law in enumerate(actions[:cap], 1):
            require(sum(s*w for s, w in law) == 6**10*means[d-1], 'score mean')
            v = sum(w*(s-mu)**2 for s, w in law)/6**10
            require(v == (16*d*d+2*d)*Fraction(5, 6)**d - 2*mu*means[d-1] + mu**2,
                    'centered second moment')
            seconds.append(v)
        lo, hi = seconds[opt[0]-1], seconds[opt[-1]-1]
        require(0 < lo <= hi <= (6*cap)**2, 'transition variances')
        if cap >= 6:
            require((mu, lo, hi) == (Fraction(15625, 1944), Fraction(378546875, 3779136),
                                     Fraction(500046875, 3779136)), 'two-piece profile')
        for u in range(-20, 21):
            v = hi if u < 0 else lo
            # Divide the centered diffusion term by the positive density.
            require(max((seconds[d-1]-v)*(-u)/v for d in opt) == 0, 'variance switch')


def positive_hits():
    # Counts of r-tuples of positive faces hitting target i for the first time at r.
    f = [[0] * 101, [0] + [max(0, 7-max(2, i)) for i in range(1, 101)]]
    for _ in range(51):
        f.append(roll(f[-1]))
    for r in range(1, len(f)-1):
        require(all(y*y >= x*z for x, y, z in zip(f[r-1], f[r], f[r+1])),
                'positive-throw hitting-time log concavity')
    require(not any(f[-1]), 'finite support')
    return f


def search(D, I, actions=None, hits=None):
    M, A = 6**D, 6*D
    scale = [6**(D-d) for d in range(D+1)]
    bust = [M-5**d*scale[d] for d in range(D+1)]
    mean = max(4*d*(M-bust[d]) for d in range(1, D+1))  # M times max mean
    a = b = [0] + [1]*I
    den = 1
    negative = [False]*(I+1)
    transition_rows = []
    for n in range(I+1):
        # b = B_n, c = B_{n+1}. All conditional action values on the same scale.
        t = b
        for d in range(1, D+1):
            t = roll(t)
            values = [bust[d]*y + scale[d]*s for y, s in zip(b, t)]
            if d == 1:
                c = values
            else:
                c = list(map(min, c, values))
        if actions and n < 38:
            for i in range(1, 101):
                direct = [sum(v*b[i-s] for s, v in w if s < i) for w in actions]
                require(min(direct) == c[i], 'direct Bellman check')
                require(c[i]**n <= b[i]**(n+1), 'ratio path bound')
                if 36*c[i] < 11*M*b[i]:
                    require(c[i] == direct[0] < min(direct[1:]), 'one-die optimizer')
        if hits and n < 20:
            for i in range(1, 101):
                require(M*b[i]-c[i] == sum(comb(n, r)*hits[r+1][i] for r in range(n+1)),
                        'thinning formula')
        for i in range(1, I+1):
            gain = M*b[i]-c[i]
            require(gain >= 0 and c[i] > 0, 'monotonicity or positivity')
            if i > A*n:
                require(b[i] == den, 'reachability bound')
            elif i*M > (n+1)*mean:  # token inequality is stronger than monotonicity
                require((A*(n+1)-i)*gain >= (i*M-(n+1)*mean)*(den-b[i]),
                        'token lower bound')
            if n:
                if 15*n >= 13*(i-1):
                    require(11*b[i] < 6*M*a[i], 'linear concavity bound')
                curvature = gain - M*(M*a[i]-b[i])
                if curvature > 0 and negative[i]:
                    raise AssertionError(f'curvature reversal: D={D}, i={i}, n={n}')
                negative[i] |= curvature < 0
                if actions and n < 38 and i <= 100:
                    peak = next(b0 for hi, b0 in PEAKS if i <= hi)
                    require((curvature if n < peak else -curvature) > 0, 'peak table')
        if actions and n < 3:
            expected = (Fraction(25, 36), Fraction(275, 1296), Fraction(533, 7776))
            require(Fraction(M*b[4]-c[4], den*M) == expected[n], 'target-four gains')
            require(expected[1]**2 < expected[0]*expected[2], 'log-concavity obstruction')
        if actions and n in (248, 256, 264):
            targets = [256*mean//M + offset for offset in (160, -160)]
            transition_rows.append([Fraction(b[i], den) for i in targets])
            if n == 264:
                for sign, (left, mid, right) in zip((1, -1), zip(*transition_rows)):
                    require(sign*(2*mid-left-right) > 0, 'coarse horizon curvature')
        if actions and n in (1551, 1552):
            require(all(2*c[i] <= M*b[i] for i in range(1, 4097)) == (n == 1552),
                    'first 4096-target simultaneous drop')
        if actions and n == 37:
            require(all(2*c[i] <= M*b[i] for i in range(1, 101)), '100-point tail')
        if all(2*x <= M*y for x, y in zip(c, b)):
            return n
        a, b, den = b, c, den*M
    raise AssertionError(f'missing tail certificate: {D=}, {I=}')


def main():
    z = Fraction(6, 11)
    require(((1+sum(z**s for s in range(2, 7)))/6)**13 < z**28, 'tilt constant')
    actions = laws()
    transition_moments(actions)
    h = search(10, 5120, actions=actions)
    require(h == 1939, 'ten-button tail index')
    print(f'D=10: targets 1..5120, no reversal through center {h}; tail certified.', flush=True)
    require(search(2, 512) == 176, 'two-button extension')
    print('D=2: targets 1..512, all horizons. Transition moments and coarse signs checked.')
    # Exact numerator (denominator 6**70) of Pr(Y_70 >= 256).
    v = [1] + [0]*420
    for _ in range(70):
        v = roll(v)
    require(sum(v) == 5**70 and 6*sum(v[256:]) >= 5**71, 'cap dominance certificate')
    hits = positive_hits()
    hs = [search(d, 256, hits=hits if d == 1 else None) for d in range(1, 71)]
    require(max(hs) == 107, 'largest cap-sweep tail index')
    print(f'Caps 1..70: targets 1..256, no reversals; largest tail index {max(hs)}.')
    print('Larger caps dominated on this interval. Direct throw laws, old peak table,')
    print('token inequalities and one-die hitting-time checks passed.')


if __name__ == '__main__':
    main()
