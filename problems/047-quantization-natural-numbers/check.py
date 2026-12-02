"""Exact run-split and proof checks for Conjecture 1.5 (no end-of-tail cutoff)."""
from fractions import Fraction as F
from functools import cache
from itertools import permutations


def require(condition, context):
    if not condition:
        raise AssertionError(context)


@cache
def weight(i):
    return F(1, 2**i)


@cache
def geometric(m):
    w = 2 * weight(m)
    return w, (m + 1) * w, (m*m + 2*m + 3) * w


def distribution(k, order):
    # Exact infinite suffix moments. Prepend each exceptional atom in turn.
    prefix = {}
    suffix = geometric(k)
    for i in reversed(range(1, k)):
        p = weight(order[i-1])
        suffix = tuple(x + i**r * p for r, x in enumerate(suffix))
        prefix[i] = suffix
    require(suffix[0] == 1, ('total mass', order))

    def moments(s):
        return prefix[s] if s < k else geometric(s)

    @cache
    def stats(s, b):
        w, u, t = moments(s)
        if b is not None:
            v, x, y = moments(b+1)
            w, u, t = w-v, u-x, t-y
        a = u/w
        c = t-u*a
        # Test the square identity at the left endpoint as well as the bounds
        # on centroids used in shortening a split. None denotes infinity.
        require(t-2*s*u+s*s*w == c+w*(s-a)**2, ('squares', order, s, b))
        require(w > 0 and s <= a <= max(k, s)+1, ('mean', order, s, b))
        if b == s:
            require(c == 0 and a == s, ('singleton', order, s))
        else:
            require(c > 0 and (b is None or a <= b), ('run', order, s, b))
        if s >= k:
            if b is None:
                require(a == s+1 and c == 4*weight(s), ('tail', s))
            if b == s+1:
                require(a == s+F(1, 3) and c == weight(s)/3, ('pair', s))
        return a, c

    def mass(i):
        return weight(order[i-1] if i < k else i)

    return stats, mass


def split_minima(n, stats):
    q = n-2

    @cache
    def dp(s, r):
        # Minimum suffix costs (no bad run, at least one bad run).
        if r == 1:
            c = stats(s, None)[1]
            return (None, c) if s < q else (c, None)
        best = [None, None]
        h = max(s, q)
        first_excluded = h+4
        a = stats(s, first_excluded)[0]
        following = stats(first_excluded+1, None)[0]
        require(first_excluded-a >= 3 and following-first_excluded == 2,
                ('endpoint reduction', n, s))
        for b in range(s, first_excluded):
            c = stats(s, b)[1]
            bad = s < q and s < b
            for child_bad, tail in enumerate(dp(b+1, r-1)):
                if tail is None:
                    continue
                index = bad or child_bad
                total = c + tail
                if best[index] is None or total < best[index]:
                    best[index] = total
        return tuple(best)

    result = dp(1, n)
    dp.cache_clear()
    return result


def check_proof(k, n, order, stats, mass, d):
    q = n-2
    require(q >= k >= 2 and d == 2*weight(q)/3, ('budget', k, n))
    require(sorted(mass(i) for i in range(1, q+1)) ==
            [weight(i) for i in range(q, 0, -1)], ('prefix', order, q))
    for s in range(1, q):
        u, v = sorted((mass(s), mass(s+1)))
        pair = stats(s, s+1)
        require(pair == (s+mass(s+1)/(u+v), u*v/(u+v)), ('pair', order, s))
        require(u >= weight(q) and v >= 2*weight(q) and
                pair[1] == 1/(1/u+1/v) >= 1/F(2**q + 2**(q-1)) == d,
                ('pair bound', order, q, s))
        if s == q-1 and order == tuple(range(1, k)):
            require(pair[1] == d, ('identity pair', n))

    third = F(1, 3)
    for ends, offsets, mids in [
        ((q, q+2), (0, 4*third, 4), (F(-1, 2), 2*third, 8*third)),
        ((q+1, q+3), (third, 7*third, 5), (-third, 4*third, 11*third)),
    ]:
        bounds = [*range(1, q), *ends, None]
        runs = [stats(s, b) for s, b in zip([1]+[b+1 for b in bounds[:-1]], bounds)]
        centers, costs = zip(*runs)
        require(len(runs) == n and sum(costs) == d, ('configuration', n, ends))
        require(centers[-3:] == tuple(q+x for x in offsets), ('centers', n, ends))
        midpoints = [(a+b)/2 for a, b in zip(centers, centers[1:])]
        require(midpoints[-3:] == [q+x for x in mids], ('midpoints', n, ends))
        require(all(b < m < b+1 for b, m in zip(bounds, midpoints)), ('gaps', n, ends))


def main():
    x = F(1, 2)
    require((1/(1-x), x/(1-x)**2, 2*x*x/(1-x)**3) == (2, 2, 4), 'series')
    # The largest state start grows by at most four per finite run
    # after q; include the test of the first excluded endpoint as well.
    for m in range(1, 11+4*13+6):
        require(all(a-b == m**r*weight(m) for r, (a, b) in
                    enumerate(zip(geometric(m), geometric(m+1)))), ('moments', m))
    distributions = cases = hint_cases = 0
    for k in range(2, 8):
        for order in permutations(range(1, k)):
            stats, mass = distribution(k, order)
            distributions += 1
            for n in range(k+2, k+7):
                d = F(1, 3*2**(n-3))
                check_proof(k, n, order, stats, mass, d)
                good, bad = split_minima(n, stats)
                require(min(good, bad) == good == d < bad,
                        ('split minima', order, n, good, bad, d))
                if k <= 5 and n <= k+4:
                    require(bad >= 3*d/2, ('hint margin', order, n))
                    if order == tuple(range(1, k)):
                        require(bad == 3*d/2, ('identity margin', k, n))
                    hint_cases += 1
                cases += 1
            stats.cache_clear()
    print(f'Exact DP: {distributions} permutations, {cases} cases (k=2..7, n=k+2..k+6).')
    print('All optima equal 2^(3-n)/3; all bad-split minima are strictly larger.')
    print(f'Hint range: bad/optimal >= 3/2 in {hint_cases} cases; equality for identity orders.')
    print('All proof arithmetic and configuration checks passed.')


if __name__ == '__main__':
    main()
