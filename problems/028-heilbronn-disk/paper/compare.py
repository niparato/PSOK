"""Check the two disk normalizations of Stead's public convex-region coordinates."""

from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from sys import argv
from urllib.request import urlopen

STEAD17 = (
    "https://raw.githubusercontent.com/tejstead/heilbronn-site/"
    "05ceee7c0ee97ce9bf29f98671234a5716c93c9b/"
    "tests/fixtures/golden/convex-n17/coordinates.txt"
)
STEAD18 = "https://math.tejstead.com/heilbronn/convex/18/points.csv"


def coords(text):
    return [tuple(map(Q, line.replace(",", " ").split())) for line in text.splitlines()
            if line.strip() and not line.startswith("#") and line != "x,y"]


def solve(rows, rhs):
    """Solve the square rational system by pivoted Gauss-Jordan elimination."""
    table = [list(row) + [value] for row, value in zip(rows, rhs, strict=True)]
    for col in range(len(table)):
        pivot = next(i for i in range(col, len(table)) if table[i][col])
        table[col], table[pivot] = table[pivot], table[col]
        divisor = Q(table[col][col])
        table[col] = [v / divisor for v in table[col]]
        for i, row in enumerate(table):
            if i != col:
                table[i] = [v - row[col] * t for v, t in zip(row, table[col])]
    return [row[-1] for row in table]


def double_area(triangle):
    (x, y), (u, v), (w, z) = triangle
    return abs((u - x) * (z - y) - (w - x) * (v - y))


def compare17(points, pi_lo, pi_hi):
    assert len(points) == 17
    contacts = [points[i-1] for i in (1, 5, 7, 8, 10)]
    form = [(x*x, 2*x*y, y*y, x, y) for x, y in contacts]
    a, b, c, s, t = solve(form, [1]*5)
    h = a*c - b*b
    assert a > 0 and h > 0
    u, v = solve([(2*a, 2*b), (2*b, 2*c)], [-s, -t])
    rho = 1 + a*u*u + 2*b*u*v + c*v*v
    assert rho > 0
    for x, y in points:
        dx, dy = x - u, y - v
        assert a*dx*dx + 2*b*dx*dy + c*dy*dy <= rho

    centered = [(x - u, y - v) for x, y in contacts]
    moments = [(1, x, y, x*x, x*y) for x, y in centered]
    weights = solve(zip(*moments), [1, 0, 0, rho*c/(2*h), -rho*b/(2*h)])
    assert min(weights) > 0
    assert sum(w*y*y for w, (_, y) in zip(weights, centered)) == rho*a/(2*h)
    area = min(map(double_area, combinations(points, 3))) / 2
    scaled_squared = area**2 * h / rho**2
    assert (pi_hi * Q("0.01696954566973"))**2 < scaled_squared
    assert scaled_squared < (pi_lo * Q("0.01696954566977"))**2


def compare18(points, pi_hi):
    assert len(points) == 18
    scaled = [(10**15*x, 10**15*y) for x, y in points]
    assert all(x.denominator == 1 and y.denominator == 1 for x, y in scaled)
    values = {t: double_area([scaled[i-1] for i in t]) for t in combinations(range(1, 19), 3)}
    minimum = min(values.values())
    assert minimum == 36477790926981733342264463289
    assert values[1, 13, 18] == values[11, 15, 17] == minimum
    m = max(x*x + y*y for x, y in scaled)
    assert m == 342779254637478737419548232426
    assert minimum / (2*m*pi_hi) > Q("0.01693690811377")


def arctan_bounds(k):
    lo = sum(Q((-1)**j, (2*j+1)*k**(2*j+1)) for j in range(16))
    return lo, lo + Q(1, 33*k**33)


def main():
    if len(argv) == 1:
        texts = []
        for url in (STEAD17, STEAD18):
            with urlopen(url, timeout=30) as response:
                texts.append(response.read().decode("utf-8"))
    elif len(argv) == 3:
        texts = [Path(name).read_text() for name in argv[1:]]
    else:
        raise SystemExit("Usage: python3 compare.py [stead17.txt stead18.csv]")
    a, b = arctan_bounds(5)
    c, d = arctan_bounds(239)
    pi_lo, pi_hi = 16*a - 4*d, 16*b - 4*c
    compare17(coords(texts[0]), pi_lo, pi_hi)
    compare18(coords(texts[1]), pi_hi)
    print("PASS (both Stead comparisons)")


if __name__ == "__main__":
    main()
