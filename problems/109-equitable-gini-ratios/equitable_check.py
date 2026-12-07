"""Own exact check for Walsh, "Equitable Mechanism Design for Facility Location" (IJCAI 2025, pp. 275-283):
Theorem 4 (MIDORNEAREST (n^2+n)/(n^2+1)-approximates the complemented Gini index of utilities; worst case 6/5) and
Theorem 7 (ENDPOINT_gamma with gamma = 1/4 gives ratio 15/14). Utilities u_i = 1 - (distance to the nearest facility),
index I = 1 - sum_{i,j}|u_i - u_j| / (2 n sum_i u_i); ratio = best index / mechanism index. Agents on the grid
{0, 1/12, ..., 1}; the best index is taken over comparison locations on the grid {0, 1/24, ..., 1} (one facility for
MIDORNEAREST, two for ENDPOINT), which is a lower bound on the optimum, so every reported violation is a real one.
usage: py -3.12 equitable_check.py <max agents>"""
import itertools
import sys
from fractions import Fraction as F

GRID = [F(i, 12) for i in range(13)]
COMP = [F(i, 24) for i in range(25)]


def index(xs, ys):
    u = [1 - min(abs(x - y) for y in ys) for x in xs]
    s = sum(u)
    if s == 0:
        return None
    return 1 - sum(abs(a - b) for a in u for b in u) / (2 * len(u) * s)


def midornearest(xs):
    x1, xn = min(xs), max(xs)
    return [xn] if xn < F(1, 2) else [x1] if x1 > F(1, 2) else [F(1, 2)]


def endpoint(xs, g=F(1, 4)):
    x1, xn = min(xs), max(xs)
    if len(xs) <= 2:
        return [x1, xn]
    return [min(max(x1, g), xn), max(x1, min(1 - g, xn))]


def best(xs, k):
    sets = [[y] for y in COMP] if k == 1 else [[a, b] for a in COMP for b in COMP]
    return max(v for v in (index(xs, ys) for ys in sets) if v is not None)


def main():
    top = int(sys.argv[1])
    for n in range(1, top + 1):
        worst = {'mid': F(0), 'end': F(0)}
        viol = {'mid printed': 0, 'mid 6/5': 0, 'end 15/14': 0}
        first = {}
        for xs in itertools.combinations_with_replacement(GRID, n):
            r_mid = best(xs, 1) / index(xs, midornearest(xs))
            r_end = best(xs, 2) / index(xs, endpoint(xs))
            worst['mid'], worst['end'] = max(worst['mid'], r_mid), max(worst['end'], r_end)
            for key, r, bound in (('mid printed', r_mid, F(n * n + n, n * n + 1)), ('mid 6/5', r_mid, F(6, 5)),
                                  ('end 15/14', r_end, F(15, 14))):
                if r > bound:
                    viol[key] += 1
                    first.setdefault(key, (tuple(str(x) for x in xs), str(r)))
        print(f'n={n}: worst ratio MIDORNEAREST {worst["mid"]}, ENDPOINT_1/4 {worst["end"]}; violations {viol}; '
              f'first {first}')


if __name__ == '__main__':
    main()
