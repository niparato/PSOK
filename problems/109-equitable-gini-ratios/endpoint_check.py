"""Check the outside review's Theorem 6 counterexample for Walsh (IJCAI 2025): ENDPOINT (facilities at x_1 and x_n) on
one agent at 0, seven at 1/2 and four at 1, against facilities at 1/4 and 3/4; and the formula
R_E(n) = max_{1<=k<=n-2} n(2n-k)/(n(2n-k)-k(n-k)) (k agents at 1/2, the others at the two ends) for n = 3..16.
usage: py -3.12 endpoint_check.py"""
from fractions import Fraction as F


def index(xs, ys):
    u = [1 - min(abs(x - y) for y in ys) for x in xs]
    return 1 - sum(abs(a - b) for a in u for b in u) / (2 * len(u) * sum(u))


xs = [F(0)] + [F(1, 2)] * 7 + [F(1)] * 4
mech, comp = index(xs, [min(xs), max(xs)]), index(xs, [F(1, 4), F(3, 4)])
print('12 agents: ENDPOINT index', mech, 'comparison index', comp, 'ratio', comp / mech, '> 35/29:', comp / mech > F(35, 29))
for n in range(3, 17):
    best = max((F(n * (2 * n - k), n * (2 * n - k) - k * (n - k)), k) for k in range(1, n - 1))
    ks = [F(0)] + [F(1, 2)] * best[1] + [F(1)] * (n - 1 - best[1])
    direct = index(ks, [F(1, 4), F(3, 4)]) / index(ks, [F(0), F(1)])
    print(f'n={n}: R_E = {best[0]} ({float(best[0]):.6f}) at k={best[1]}; direct {direct}; exceeds 35/29: {best[0] > F(35, 29)}')
