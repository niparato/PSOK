"""Independent exact review of Section 5, using weighted squared distances.

No solver code is imported or executed.  The finite optimizer minimizes actual
within-run squared errors (not savings).  Infinite tails are bounded, never
rounded.  The all-n conclusions still require the analytic arguments reviewed
in REVIEW.md; a finite program cannot establish them by sampling.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import sys

R = Fraction


def check(condition, label):
    if not condition:
        raise ArithmeticError(label)


def atom(j):
    return R(1, j)


def weight(j):
    return R(1, 1 << j)


@lru_cache(None)
def block(lo, hi):
    """Mean and SSE by online weighted least squares, directly from P."""
    mass = R(0)
    mean = R(0)
    error = R(0)
    for j in range(lo, hi + 1):
        w, x = weight(j), atom(j)
        new_mass = mass + w
        error += mass * w / new_mass * (x - mean) ** 2
        mean += w / new_mass * (x - mean)
        mass = new_mass
    return mean, error


def original(n):
    return [(j, j) for j in range(1, n - 1)] + [(n - 1, 2*n - 1)]


def shifted(n):
    return [(j, j) for j in range(1, n - 2)] + [(n - 2, n - 1), (n, 2*n + 1)]


def centers_for(runs):
    return [block(a, b)[0] for a, b in runs] + [R(0)]


def brute_cells(runs, n):
    """All centers vs all atoms before the tail; a monotone tail certificate."""
    centers = centers_for(runs)
    check(len(centers) == n and len(set(centers)) == n and centers[-1] == 0,
          f'cardinality/conditional point: n={n}')
    check(all(a > b for a, b in zip(centers, centers[1:])), 'ordered centers')
    j = 1
    for cell, (lo, hi) in enumerate(runs):
        check(lo == j, 'nonempty contiguous run')
        for j in range(lo, hi + 1):
            distances = [(atom(j) - c)**2 for c in centers]
            check(distances[cell] == min(distances) and distances.count(min(distances)) == 1,
                  f'nearest-center condition: n={n}, atom={j}')
        j = hi + 1
    # For every l >= j, x_l <= x_j < smallest_positive_center/2.
    check(2*atom(j) < centers[-2], f'infinite zero cell: n={n}')
    check(R(1, 1 << (j - 1)) > 0, 'positive probability of the fixed cell')
    return centers


def finite_distortion(centers, last):
    return sum((weight(j) * min((atom(j) - c)**2 for c in centers)
                for j in range(1, last + 1)), R(0))


def assigned_through(runs, last):
    end = runs[-1][1]
    check(last >= end, 'common-tail comparison cutoff')
    return sum((block(a, b)[1] for a, b in runs), R(0)) + sum(
        (weight(j) * atom(j)**2 for j in range(end + 1, last + 1)), R(0))


def finite_optimizer():
    limit = 120
    # Build errors incrementally, separately from block(), with direct moments.
    costs = {}
    for start in range(1, limit + 1):
        m = s = q = R(0)
        for stop in range(start, limit + 1):
            w, x = weight(stop), atom(stop)
            m += w
            s += w*x
            q += w*x*x
            costs[start, stop] = q - s*s/m
    zero_prefix = [R(0)]
    for j in range(1, limit + 1):
        zero_prefix.append(zero_prefix[-1] + weight(j)*atom(j)**2)

    # dp[k][t] = (least SSE on 1..t, number of minimizing partitions, one path).
    dp = [{0: (R(0), 1, ())}]
    for cells in range(1, 30):
        row = {}
        for end in range(cells, limit + 1):
            best, count, path = None, 0, None
            for prev_end, (prefix_cost, ways, prefix_path) in dp[-1].items():
                if prev_end >= end:
                    continue
                cost = prefix_cost + costs[prev_end + 1, end]
                if best is None or cost < best:
                    best, count = cost, ways
                    path = prefix_path + ((prev_end + 1, end),)
                elif cost == best:
                    count += ways
            row[end] = best, count, path
        dp.append(row)

    # Exhaustively enumerate all cut subsets in a small problem, without DP.
    exhaustive = 0
    for end in range(1, 13):
        for cells in range(1, min(end, 4) + 1):
            best, count = None, 0
            for cuts in combinations(range(1, end), cells - 1):
                edges = (0,) + cuts + (end,)
                value = sum((block(a + 1, b)[1] for a, b in zip(edges, edges[1:])), R(0))
                exhaustive += 1
                if best is None or value < best:
                    best, count = value, 1
                elif value == best:
                    count += 1
            check(dp[cells][end][:2] == (best, count), 'exhaustive cut-subset validation')
    print(f'Exhaustive small-partition cross-check: {exhaustive} partitions.')

    exponents = (14, 17, 20, 23, 28, 30, 33, 35, 37, 40, 42, 44, 47,
                 49, 51, 53, 56, 58, 60, 62, 64, 66, 69, 71, 73, 75, 77)
    for n in range(2, 31):
        cutoff = 4*n
        k = n - 1
        options = [(dp[k][end][0] + zero_prefix[cutoff] - zero_prefix[end], end)
                   for end in range(k, cutoff + 1)]
        best = min(value for value, _ in options)
        endpoints = [end for value, end in options if value == best]
        ways = sum(dp[k][end][1] for end in endpoints)
        # Any partition whose final free atom is beyond cutoff has restricted
        # cost >= dp[k][cutoff]: split/refit if fewer than k cells meet 1..cutoff.
        # Our winning full cost is at most best + the displayed rigorous tail.
        remainder_bound = R(1, (1 << cutoff)*(cutoff + 1)**2)
        margin = dp[k][cutoff][0] - best - remainder_bound
        check(margin > 0, f'uncertified infinite search cutoff n={n}')
        expected = ([(1, 2)] if n == 2 else [(1, 1), (2, 4)] if n == 3
                    else original(n) if n <= 7 else shifted(n))
        check(ways == 1 and list(dp[k][endpoints[0]][2]) == expected,
              f'unique global optimizer n={n}')
        brute_cells(expected, n)
        if n >= 4:
            brute_cells(original(n), n)
            candidate_value = assigned_through(original(n), cutoff)
            check((candidate_value == best) == (n <= 7), f'candidate equality n={n}')
            exponent = 0
            while margin < R(1, 1 << exponent):
                exponent += 1
            check(exponent == exponents[n - 4], f'published cutoff exponent n={n}')
            print(f'n={n:2}: unique optimum verified; tail={expected[-1][1]+1}; cutoff d={exponent}')
    print('Global exact search: alpha_n optimal exactly at 4..7 within 4..30.')


def variance_offsets(h):
    """Pairwise variance identity, an independent finite-sum calculation."""
    total = sum((weight(i) for i in range(h + 1)), R(0))
    return sum((weight(i)*weight(j)*(i-j)**2 for i in range(h + 1)
                for j in range(i + 1, h + 1)), R(0)) / total


def numerical_claims():
    old = brute_cells(original(8), 8)
    new = brute_cells(shifted(8), 8)
    u, v, z = block(7, 15)[0], block(6, 7)[0], block(8, 17)[0]
    check((u, v, z) == (R(2951392, 23017995), R(10, 63), R(710519533, 6267020760)),
          'eight-center means')
    # The same infinite tail at zero cancels; enumerate every earlier atom.
    delta = finite_distortion(old, 17) - finite_distortion(new, 17)
    check(delta == R(1092145824090862231, 2571446300511615477350400) and delta > 0,
          'exact n=8 counterexample')
    pairs = ((atom(6), u), (u, 0), (atom(5), v), (v, z), (z, 0))
    reciprocals = (R(92071980, 13575449), R(23017995, 1475696), R(630, 113),
                   R(12534041520, 1705284733), R(12534041520, 710519533))
    for (a, b), value, cut in zip(pairs, reciprocals, (6, 15, 5, 7, 17)):
        check(2/(a+b) == value and cut < value < cut+1, 'reciprocal table')

    lower_r = sum((R(3*(i+1), (1 << i)*(8+i)) for i in range(7)), R(0))
    check(lower_r == R(333461, 274560) and lower_r > R(6, 5), 'exchange distance bound')
    exchange_constant = R(49, 100)*R(6, 5)**2 - R(2, 3)
    check(R(255, 511) > R(49, 100) and exchange_constant > 0, 'exchange constant')
    check(delta > weight(7)*R(1, 42)**2*exchange_constant, 'exchange witness lower bound')
    check(sum((i*weight(i+1) for i in (1, 2, 3)), R(0)) == R(11, 16),
          'boundary offset constant')
    check(R(6, 7)*R(5, 3)**2 > 2, 'shortening constant')
    check(R(9, 8)**3/2 < 1 and 8**3 < 2**11, 'tail monotonicity constants')
    check(R(4, 3)**2/2 == R(8, 9), 'quadratic tail monotonicity')

    u2, u8 = variance_offsets(2), variance_offsets(8)
    check((u2, u8) == (R(13, 14), R(240385, 65408)), 'finite offset variances')
    upper128 = 4 + R(4, 3)*R(128**2, 126*127)**2 + R(128**2, 2**131)
    lower128 = 2*u8*R(128, 135)**4
    check(upper128 < R(11, 2) < lower128, 'large-n separation at 128')
    check(R(128**2, 126*127) < R(128, 125) and R(4, 3)*R(128, 125)**2 < R(7, 5)
          and R(128**2, 2**131) == R(1, 2**117) < R(1, 10), 'upper intermediate bounds')
    check(2*u8 > 7 and 5*128**4 > 4*135**4, 'lower intermediate bounds')
    check(4 + R(4, 3)*R(64, 42)**2 + R(1, 32) < 8*u2, 'triple exclusion at 8')

    for n in range(7, 201):
        # F(n)-F(n+1): integrate on a common finite prefix; tails cancel.
        end = 2*n + 3
        f_n = block(n, 2*n+1)[1] + sum(
            (weight(j)*atom(j)**2 for j in range(2*n+2, end+1)), R(0))
        f_next = block(n+1, end)[1]
        difference = f_n - f_next
        check(difference < 2*weight(n)/n**4, f'one-run deletion bound n={n}')
        a = block(n, 2*n+1)[0]
        check(atom(n+1) < a < 2*atom(2*n+1), f'last-run boundary n={n}')
        if n < 8:
            continue
        # Local error difference suffices: all earlier singleton errors vanish.
        old_local = block(n-1, 2*n-1)[1] + weight(2*n)*atom(2*n)**2 + weight(2*n+1)*atom(2*n+1)**2
        new_local = block(n-2, n-1)[1] + block(n, 2*n+1)[1]
        check(old_local > new_local, f'full shifted comparison n={n}')
        r = {d: R(n*n, (n-d)*(n-d+1)) for d in range(1, 5)}
        scale = (1 << n)*n**4
        upper = 4 + R(4, 3)*r[2]**2 + R(n*n, 1 << (n+3))
        check(upper < R(16, 3)*r[4]**2 and upper < 8*u2, f'prefix/triple exclusion n={n}')
        check((8*r[3]**2 + 2*r[1]**2 - 4*r[2]**2)/3 > 2, f'extra-pair inequality n={n}')
        check(scale*block(n-2, n-1)[1] == R(4, 3)*r[2]**2, 'scaled pair identity')
        if n in (8, 127, 128, 200):
            brute_cells(original(n), n)
            brute_cells(shifted(n), n)
    print('Eight-point witness exact improvement:', delta)
    print('All rational tables/constants and local comparisons through 200 verified.')
    print('In particular Proposition 12 is contradicted at n=200 under its stated definitions.')
    print('Asymptotic and all-n steps: analytic, not certified merely by these samples.')


def main():
    finite_optimizer()
    numerical_claims()
    print('PASS: every independent finite check survived (exact arithmetic only).')


if __name__ == '__main__':
    try:
        main()
    except Exception as error:
        print(f'FAIL: {type(error).__name__}: {error}', file=sys.stderr)
        sys.exit(1)
