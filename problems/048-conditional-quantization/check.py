"""Exact run-partition search; all costs are expressed as savings over {0}."""
from fractions import Fraction as F


def require(test, message):
    if not test:
        raise ArithmeticError(message)


N = 30
TMAX = 4 * N
mass = [F(0)]
first = [F(0)]
N0 = 128
for j in range(1, max(TMAX, 2*200+3) + 1):  # also compare the Proposition 12 case
    w = F(1, 2**j)
    mass.append(mass[-1] + w)
    first.append(first[-1] + w / j)


def av(i, j):
    return (first[j] - first[i-1]) / (mass[j] - mass[i-1])


def gain(i, j):
    return (first[j] - first[i-1]) * av(i, j)


G = {(i, j): gain(i, j)
     for j in range(1, TMAX + 1) for i in range(1, j + 1)}


def consistent(runs):
    """Strict Voronoi boundaries, including the one with the zero tail."""
    centers = [av(i, j) for i, j in runs] + [F(0)]
    for (_, j), a, b in zip(runs, centers, centers[1:]):
        if not F(1, j+1) < (a+b)/2 < F(1, j):
            return False
    return True


dp = {(0, 0): F(0)}
for k in range(1, N):
    for t in range(k, TMAX+1):
        dp[k, t] = max(dp[k-1, i-1] + G[i, t]
                       for i in range(k, t+1) if (k-1, i-1) in dp)

def optimal_runs(k, t):
    if k == 0:
        yield []
        return
    for i in range(k, t+1):
        if (k-1, i-1) in dp and dp[k-1, i-1] + G[i, t] == dp[k, t]:
            for prev in optimal_runs(k-1, i-1):
                yield prev + [(i, t)]


print(' n  singleton indices | other runs | first index at 0 | cutoff d')
equal = []
smaller = []
cutoff_exponents = [14, 17, 20, 23, 28, 30, 33, 35, 37,
                    40, 42, 44, 47, 49, 51, 53, 56, 58,
                    60, 62, 64, 66, 69, 71, 73, 75, 77]
for n in range(4, N+1):
    T = 4*n
    best = max(dp[n-1, t] for t in range(n-1, T+1))
    # If the zero tail starts beyond T+1, at most n-1 runs meet 1..T.
    omitted_bound = dp[n-1, T] + F(1, 2**T * (T+1)**2)
    margin = best - omitted_bound
    require(margin > 0, f'inconclusive truncation for n={n}')
    d = 0  # least d >= 0 with cutoff margin >= 2**(-d)
    while margin * 2**d < 1:
        d += 1
    require(d == cutoff_exponents[n-4], f'cutoff certificate n={n}')
    runs = [(i, i) for i in range(1, n-1)] + [(n-1, 2*n-1)]
    require(consistent(runs), f'candidate boundaries n={n}')
    cand = sum(G[r] for r in runs)
    require(best >= cand, f'missing candidate n={n}')
    (equal if best == cand else smaller).append(n)
    opts = [v for t in range(n-1, T+1) if dp[n-1, t] == best
            for v in optimal_runs(n-1, t)]
    expected = (runs if n <= 7 else
                [(i, i) for i in range(1, n-2)] + [(n-2, n-1), (n, 2*n+1)])
    require(opts == [expected] and consistent(expected), f'optimal splits n={n}')
    for v in opts:
        blocks = [(i, j) for i, j in v if i < j]
        print(f'{n:2}  1..{blocks[0][0]-1} |', *(f'[{i},{j}]' for i, j in blocks),
              '|', v[-1][1]+1, '|', d)

u, v, z = av(7, 15), av(6, 7), av(8, 17)
require((u, v, z) == (F(2951392, 23017995), F(10, 63), F(710519533, 6267020760)),
        'n=8 centroids')
for a, b, j, recip in [(F(1, 6), u, 6, F(92071980, 13575449)),
                        (u, 0, 15, F(23017995, 1475696)),
                        (F(1, 5), v, 5, F(630, 113)),
                        (v, z, 7, F(12534041520, 1705284733)),
                        (z, 0, 17, F(12534041520, 710519533))]:
    require(2/(a+b) == recip and j < recip < j+1, 'n=8 boundary')
delta = G[6, 7] + G[8, 17] - G[6, 6] - G[7, 15]
require(delta == F(1092145824090862231, 2571446300511615477350400) > 0, 'witness gain')
r_lower = 3 * sum(F(i+1, 2**i * (8+i)) for i in range(7))
require(r_lower == F(333461, 274560) > F(6, 5), 'exchange distance')
require(F(255, 511) > F(49, 100) and F(49, 100)*F(6, 5)**2 > F(2, 3),
        'exchange saving exceeds pair cost')
require(delta > F(1, 2**7 * 42**2) * (F(49, 100)*F(6, 5)**2 - F(2, 3)),
        'eight-point exchange margin')
require(equal == list(range(4, 8)) and smaller == list(range(8, N+1)), 'search results')
print('Exact search, certified infinite-tail cutoff for each n:')
print('V_n = W_n:', *equal)
print('V_n < W_n:', *smaller)
print('n=8 witness: W_8 minus witness error =', delta)
for n in [*range(8, N0), 200]:
    require(gain(n-2, n-1) + gain(n, 2*n+1) > gain(n-2, n-2) + gain(n-1, 2*n-1),
            f'shifted split at n={n}')
print('Exact shifted-set improvement: 8..127 and 200.')

p = [F(1, 2**i) for i in range(9)]
U8 = sum(i*i*w for i, w in enumerate(p)) - sum(i*w for i, w in enumerate(p))**2 / sum(p)
require(U8 == F(240385, 65408), 'nine-term index variance')
a = N0
require(2*U8*F(a, a+7)**4 > F(11, 2) >
        4 + F(4, 3)*F(a*a, (a-2)*(a-1))**2 + F(a*a, 2**(a+3)), 'uniform bounds')
require(F(a*a, (a-2)*(a-1)) < F(128, 125) and F(4, 3)*F(128, 125)**2 < F(7, 5)
        and F(a*a, 2**(a+3)) == F(1, 2**117) < F(1, 10), 'upper bound factors')
require(2*U8 > 7 and F(128, 135)**4 > F(4, 5), 'lower bound factors')
print('Scaled bounds for n >= 128: D(S_n) below 11/2, W_n above 11/2.')
# Constants for the all-n classification, and exact local cost cross-checks.
u2 = sum(i*i*p[i] for i in range(3)) - sum(i*p[i] for i in range(3))**2 / sum(p[:3])
require(u2 == F(13, 14) and 4 + F(4, 3)*F(64, 42)**2 + F(1, 32) < 8*u2,
        'three-atom exclusion')
require(8**3 < 2**11 and F(9, 8)**3 < 2 and F(6, 7)*F(5, 3)**2 > 2,
        'tail decay and shortening margin')
for n in [*range(7, N0), 200]:
    # F(n) - F(n+1): cancel the common all-zero cost from n+1 onward.
    scale = 2**n * n**4
    saving = F(1, 2**n * n**2) - gain(n, 2*n+1) + gain(n+1, 2*n+3)
    require(scale*saving < 2, f'last-run saving n={n}')
    if n >= 8:
        r1, r2, r3, r4 = (F(n*n, (n-d)*(n-d+1)) for d in range(1, 5))
        upper = 4 + F(4, 3)*r2**2 + F(n*n, 2**(n+3))
        require(upper < min(F(16, 3)*r4**2, 8*u2), f'prefix exclusion n={n}')
        require((8*r3**2 + 2*r1**2 - 4*r2**2)/3 > 2, f'extra pair cost n={n}')
print('Classification: prefix, last-run and pair bounds verified at test indices.')
print('All checks passed.')
