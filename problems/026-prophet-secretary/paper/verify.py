"""Independent one-sided check of the 128-level witness, using integer residuals."""

from bisect import bisect_right
from fractions import Fraction
from math import comb


N = 2**22
J = 128
SCALE = 125 * 2**96
RATE = Fraction(407, 1000)
SURE = Fraction(411, 500)


def encode(value):
    scaled = value * SCALE
    if scaled.denominator != 1:
        raise ValueError("reward grid")
    return int(scaled)


def levels():
    for i in range(1, J + 1):
        u = Fraction(2 * i - 1, 256)
        yield (1224 + 192 * u + 25 * u**2) / 1000


def online(prizes):
    grid = [encode(value) for value in prizes]
    suffix = [0] * (J + 1)
    for i in reversed(range(J)):
        suffix[i] = suffix[i + 1] + grid[i]

    top = SCALE * N
    denominator = RATE.denominator * J * N**2
    rare_weight = RATE.denominator * J
    medium_weight = RATE.numerator * N

    def advance(x):
        i = bisect_right(grid, x)
        medium_excess = suffix[i] - (J - i) * x
        gain = rare_weight * (top - x) + medium_weight * medium_excess
        return x + gain // denominator

    sure = encode(SURE)
    a, b = 0, sure
    for k in range(1, N + 1):
        a = advance(a)
        b = (k * advance(b) + max(sure, a)) // (k + 1)
    return Fraction(b, SCALE), Fraction(b + 2 * N, SCALE)


def prophet(prizes):
    low = high = last = SURE
    for i, value in enumerate([*prizes, N]):
        tail = Fraction(1, N**2) + (J - i) * RATE / (J * N)
        partial = sum((-1)**(k + 1) * comb(N, k) * tail**k
                      for k in range(1, 22))
        low += (value - last) * (partial - comb(N, 22) * tail**22)
        high += (value - last) * partial
        last = value
    return low, high


def check_cell(name, bounds, left):
    lo, hi = bounds
    if not Fraction(left, 10**15) < lo <= hi < Fraction(left + 1, 10**15):
        raise ValueError(name, bounds)
    print(f"{name}: strictly in ({left}, {left + 1}) / 10^15")


def main():
    prizes = list(levels())
    b0, b1 = online(prizes)
    p0, p1 = prophet(prizes)
    check_cell("online", (b0, b1), 1440756556923018)
    check_cell("prophet", (p0, p1), 1993752842706145)
    check_cell("ratio", (b0 / p1, b1 / p0), 722635487238960)
    print("PASS")


if __name__ == "__main__":
    main()
