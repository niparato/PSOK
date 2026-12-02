"""Exact checks for Open 5.2.14. Run with Python 3.12."""
from fractions import Fraction as F
from itertools import combinations


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def w(j):
    return F(2) ** (-j)


def partitions(h, point):
    # All block costs on offsets -2,...,h from the weighted moments.
    cost = {}
    for a in range(-2, h + 1):
        s = t = u = 0
        for b in range(a, h + 1):
            x = point(b)
            s += w(b)
            t += w(b) * x
            u += w(b) * x * x
            cost[a, b] = u - t * t / s
    for r in range(3):
        for cuts in combinations(range(-2, h), r):
            yield cuts, sum(cost[a+1, b] for a, b in zip((-3,) + cuts, cuts + (h,)))


def constants():
    # Moments of J = 0 or 1 + J' with equal probabilities.
    mean = F(1, 2) / (1 - F(1, 2))
    second = F(1, 2) * (1 + 2*mean) / (1 - F(1, 2))
    require((mean, second, second - mean**2) == (1, 3, 2), 'tail moments')
    pair = [w(i)*w(i+1)/(w(i)+w(i+1)) for i in range(-3, 1)]
    require(pair == [F(8,3), F(4,3), F(2,3), F(1,3)], 'pair factors')
    tail = 2*w(2)
    split = w(1)*tail/(w(1)+tail)
    require(2*w(1)*(second - mean**2) + pair[2] == F(8,3), 'upper bound')
    require(split == F(1,4) and split*(1+mean)**2 == pair[1]-pair[2]+pair[3] == 1,
            'comparison of exceptional pair patterns')


def certificate():
    minima = [None] * 3
    for cuts, err in partitions(13, lambda j: j):
        if cuts in ((-2, 0), (-1, 1)):
            continue
        r = len(cuts)
        if minima[r] is None or (err, cuts) < minima[r]:
            minima[r] = err, cuts
    require(minima == [(F(4286447617,268431360), ()), (F(356270081,67104768), (-1,)),
                       (F(483656725,176074752), (-1, 2))], 'certificate table')
    ratio = F(2000*2001, 2013*2014)
    require(all(value * ratio**2 > F(8,3) for value, _ in minima), 'uniform strict gap')
    print('Enumerated all partitions of offsets -2,...,13 into at most three intervals; certificate verified.')


def reciprocal_test(n):
    # Independent small residual problems, actual reciprocals, not linearized.
    h = 48
    costs = dict(partitions(h, lambda j: F(1, n+j)))
    trial = costs.pop((-2, 0))
    # Extend the final truncated block using its old center. All data and
    # this center are between 0 and 1/(n-2); tail mass in scaled units is 2^-h.
    require(trial + w(h) * F(1, n-2)**2 < min(costs.values()), f'reciprocal test n={n}')
    print(f'n={n}: on actual reciprocal data every rival residual cut loses, including a tail allowance.')


if __name__ == '__main__':
    constants()
    certificate()
    for n in (2001, 2002):
        reciprocal_test(n)
    print('All exact checks passed.')
