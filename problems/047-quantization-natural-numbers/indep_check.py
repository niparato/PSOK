"""Independent exact audit of paper.txt, Definition 1.2 / Conjecture 1.5.

No solver modules or data are loaded. Integer masses use a common denominator.
Finite intervals are summed atom by atom. Infinite moments are obtained from
shift recurrences for a geometric series, not by truncating the distribution.

Independent finite-search bound: any finite run [s,b] with
b >= max(s,k)+4 can lose b to its successor with a strict cost decrease.
Its mean is <= max(s,k)+1; the successor's mean is in [b+1,b+2].
The shortened run still has >= 4 atoms. A bad partition stays bad (that
run is still bad if it met the prefix); a good partition stays good.
Thus each class has a minimizer with b <= max(s,k)+3. This uses k, not
the solver's n-dependent bound. The forward search also counts minimizers.
Small cases are cross-checked by exhaustive combinations of all boundaries
up to a uniform bound, WITHOUT imposing the local endpoint restriction.
"""

from fractions import Fraction
from itertools import combinations, permutations
from math import comb, factorial


def demand(condition, detail):
    if not condition:
        raise AssertionError(detail)


def geometric_constants():
    # A_d = sum_{r>=0} r**d / 2**r. Shift r -> r+1:
    # A_0=2, A_d=sum_{j<d} binom(d,j) A_j for d>0.
    values = [2]
    for degree in (1, 2):
        values.append(sum(comb(degree, j) * values[j]
                          for j in range(degree)))
    demand(values == [2, 2, 6], ('geometric recurrence', values))
    demand(values[2] - values[1] == 4, 'factorial second moment')
    return values


GEOM = geometric_constants()


def unscaled_tail(start):
    return tuple(Fraction(sum(comb(d, j) * start**(d-j) * GEOM[j]
                              for j in range(d+1)), 2**start)
                 for d in range(3))


def variance(moments):
    mass, first, second = moments
    demand(mass > 0, ('positive mass', moments))
    return Fraction(second * mass - first * first, mass)


class Table:
    def __init__(self, k, order, limit):
        self.k, self.order, self.limit = k, order, limit
        self.scale = 2**limit
        self.mass = [0] + [2**(limit - (order[i-1] if i < k else i))
                           for i in range(1, limit+1)]
        self.suffix = [None] * (limit+1)
        # At limit the geometric moments, in scale units, are integers.
        self.suffix[limit] = tuple(int(x * self.scale)
                                  for x in unscaled_tail(limit))
        demand(all(Fraction(x, self.scale) == y
                   for x, y in zip(self.suffix[limit], unscaled_tail(limit))),
               'tail conversion exact')
        for s in range(limit-1, 0, -1):
            self.suffix[s] = tuple(self.suffix[s+1][d] + self.mass[s]*s**d
                                   for d in range(3))
        demand(self.suffix[1][0] == self.scale, ('probability', k, order))
        self.cost = {}
        self.mean = {}
        self.moments = {}
        for s in range(1, limit+1):
            moments = [0, 0, 0]
            for b in range(s, limit+1):
                for d in range(3):
                    moments[d] += self.mass[b] * b**d
                key = (s, b)
                self.moments[key] = tuple(moments)
                self.cost[key] = variance(moments)
                self.mean[key] = Fraction(moments[1], moments[0])
                a = self.mean[key]
                demand(s <= a <= b and a <= max(s, k)+1,
                       ('finite centroid bounds', k, order, key, a))
                demand((self.cost[key] == 0) == (s == b),
                       ('strict finite variance', key))
                # Square identity at an off-centroid point, not just at s.
                t = Fraction(2*s+1, 2)
                left = moments[2] - 2*t*moments[1] + t*t*moments[0]
                demand(left == self.cost[key] + moments[0]*(t-a)**2,
                       ('square decomposition', key))
                if b >= max(s, k)+4:
                    demand(b-a >= 3 and (b+2)-b == 2,
                           ('strict shortening distances', key))
            tail = self.suffix[s]
            self.cost[s, None] = variance(tail)
            self.mean[s, None] = Fraction(tail[1], tail[0])
            demand(self.cost[s, None] > 0, ('infinite variance', s))
            demand(s <= self.mean[s, None] <= max(s, k)+1,
                   ('infinite centroid bound', s))
            if s >= k:
                w, u, t = (Fraction(x, self.scale) for x in tail)
                demand((w, u, t) == (Fraction(1, 2**(s-1)),
                                      Fraction(s+1, 2**(s-1)),
                                      Fraction(s*s+2*s+3, 2**(s-1))),
                       ('paper tail moments', s))
                demand(self.mean[s, None] == s+1 and
                       self.cost[s, None]/self.scale == Fraction(1, 2**(s-2)),
                       ('tail cost', s))


def is_bad(s, b, q):
    return s < q and (b is None or b > s)


def insert(table, key, value, multiplicity):
    old = table.get(key)
    if old is None or value < old[0]:
        table[key] = (value, multiplicity)
    elif value == old[0]:
        table[key] = (value, old[1] + multiplicity)


def forward_search(data, n):
    # State: (last covered integer, any broken prefix run).
    # Values: minimum scaled error and number of boundary sequences attaining it.
    frontier = {(0, False): (Fraction(0), 1)}
    q = n-2
    for used in range(n-1):
        following = {}
        for (end, broken), (cost, count) in frontier.items():
            s = end+1
            for b in range(s, max(s, data.k)+4):
                demand(b < data.limit, ('search storage bound', n, used, b))
                insert(following, (b, broken or is_bad(s, b, q)),
                       cost + data.cost[s, b], count)
        frontier = following
    result = {}
    for (end, broken), (cost, count) in frontier.items():
        s = end+1
        insert(result, broken or is_bad(s, None, q),
               cost + data.cost[s, None], count)
    return result


def exhaustive_boundaries(data, n):
    # Iterating all combinations is independent of the forward state recurrence.
    bound = data.k + 4*n - 5
    result = {}
    examined = 0
    for boundaries in combinations(range(1, bound+1), n-1):
        s, total, broken = 1, Fraction(0), False
        for b in boundaries:
            total += data.cost[s, b]
            broken = broken or is_bad(s, b, n-2)
            s = b+1
        total += data.cost[s, None]
        broken = broken or is_bad(s, None, n-2)
        insert(result, broken, total, 1)
        examined += 1
    return result, examined


def check_candidates(data, n, budget):
    q = n-2
    for ending, expected in (((q, q+2), (Fraction(q), q+Fraction(4, 3), q+4)),
                             ((q+1, q+3), (q+Fraction(1, 3),
                                           q+Fraction(7, 3), q+5))):
        ends = tuple(range(1, q)) + ending + (None,)
        starts = (1,) + tuple(b+1 for b in ends[:-1])
        centers = tuple(data.mean[s, b] for s, b in zip(starts, ends))
        demand(len(centers) == n and centers[-3:] == expected,
               ('candidate centroids', n, ending))
        demand(sum(data.cost[s, b] for s, b in zip(starts, ends)) == budget,
               ('candidate assigned cost', n, ending))
        mids = tuple((a+b)/2 for a, b in zip(centers, centers[1:]))
        demand(all(b < mid < b+1 for b, mid in zip(ends, mids)),
               ('strict Voronoi gaps', n, ending))
        expected_mids = ((q-Fraction(1, 2), q+Fraction(2, 3), q+Fraction(8, 3))
                         if ending[0] == q else
                         (q-Fraction(1, 3), q+Fraction(4, 3), q+Fraction(11, 3)))
        demand(mids[-3:] == expected_mids, ('displayed midpoints', n, ending))
        # Recompute distortion using nearest points, not assigned run costs.
        error = sum(data.mass[i] * min((i-a)**2 for a in centers)
                    for i in range(1, data.limit))
        demand(centers[-1] < data.limit, 'whole remaining tail nearest last')
        w, u, t = data.suffix[data.limit]
        a = centers[-1]
        error += t - 2*a*u + a*a*w
        demand(error == budget, ('direct nearest-point distortion', n, ending))


def check_pairs(data, n, budget):
    q = n-2
    masses = [Fraction(data.mass[i], data.scale) for i in range(1, q+1)]
    demand(sorted(masses) == sorted(Fraction(1, 2**i) for i in range(1, q+1)),
           ('distinct prefix masses', data.k, data.order, n))
    # Every unordered pair of prefix masses, not only adjacent ones.
    for u, v in combinations(masses, 2):
        u, v = sorted((u, v))
        demand(u >= Fraction(1, 2**q) and v >= Fraction(1, 2**(q-1)),
               ('weight ranks', u, v, q))
        demand(u*v/(u+v) == 1/(1/u+1/v) >= budget/data.scale,
               ('two-mass lower bound', u, v, q))
    for s in range(1, q):
        u, v = data.mass[s:s+2]
        demand(data.cost[s, s+1] == Fraction(u*v, u+v) and
               data.mean[s, s+1] == s+Fraction(v, u+v),
               ('adjacent pair formula', s))
    demand(budget/data.scale == Fraction(2, 3*2**q), 'budget identity')


def main():
    # Independently check the infinite-series evaluation by finite expansions
    # plus their exact (not discarded) residuals.
    for s in range(1, 81):
        for degree in range(3):
            partial = sum(Fraction(i**degree, 2**i) for i in range(s, s+17))
            demand(partial + unscaled_tail(s+17)[degree] == unscaled_tail(s)[degree],
                   ('geometric finite expansion', s, degree))
    distributions = cases = brute_partitions = hint_cases = 0
    for k in range(2, 8):
        max_n = k+6
        for order in permutations(range(1, k)):
            data = Table(k, order, k+4*max_n)
            distributions += 1
            for n in range(k+2, max_n+1):
                budget = Fraction(data.scale, 3*2**(n-3))
                check_candidates(data, n, budget)
                check_pairs(data, n, budget)
                minima = forward_search(data, n)
                demand(minima[False] == (budget, 2),
                       ('optimum and exactly two endings', k, order, n, minima))
                demand(minima[True][0] > budget,
                       ('broken prefix exclusion', k, order, n, minima))
                if k <= 5 and n <= k+4:
                    demand(minima[True][0] >= Fraction(3, 2)*budget,
                           ('hint margin', k, order, n))
                    if order == tuple(range(1, k)):
                        demand(minima[True][0] == Fraction(3, 2)*budget,
                               ('identity hint equality', k, n))
                    hint_cases += 1
                if k <= 4 and n == k+2:
                    brute, count = exhaustive_boundaries(data, n)
                    demand(brute == minima, ('exhaustive cross-check', k, order, n))
                    brute_partitions += count
                cases += 1
        print(f'k={k}: all {factorial(k-1)} permutations passed.',
              flush=True)
    print(f'PASS: {distributions} distributions; {cases} exact infinite-support cases.')
    print(f'PASS: unrestricted-boundary brute force checked {brute_partitions} partitions.')
    print('PASS: every optimum is 2^(3-n)/3, exactly two minimizing run splits,')
    print('      every broken-prefix minimum strictly larger; both Voronoi codebooks checked.')
    print(f'PASS: {hint_cases} hint-margin cases; all moment, square, pair, and shortening checks.')
    print('Finite checks passed; the universal conclusion still requires the reviewed proof.')


if __name__ == '__main__':
    main()
