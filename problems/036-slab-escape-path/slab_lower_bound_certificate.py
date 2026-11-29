"""Rational checks for the width-one lower bound 3.8031. Python 3.8+."""

from fractions import Fraction as Q
from math import isqrt


def sqrt_bounds(x, scale=10**14):
    """Rational bounds for the nonnegative square root, rounded outwards."""
    k = isqrt(x.numerator * scale**2 // x.denominator)
    return Q(k, scale), Q(k + 1, scale)


def atan_bounds(x):
    """The 50th and 51st partial sums of the alternating series."""
    assert 0 < x < 1
    lower = sum((-1)**j * x**(2*j + 1) / (2*j + 1) for j in range(50))
    return lower, lower + x**101 / 101


def planar_constant():
    # Chan et al., section 2. The polynomial is strictly increasing for u>0.
    low, high = Q(104359010, 10**8), Q(104359011, 10**8)
    def poly(u):
        return 3*u**6 + 36*u**4 + 16*u**2 - 64
    assert poly(low) < 0 < poly(high)
    z0, z1 = sqrt_bounds(low**2 - 1)[0], sqrt_bounds(high**2 - 1)[1]
    def ratio(u):
        return (4 - u**2) / (4*u)
    # c = u + 2z - 2 atan(z) + 2 atan((4-u^2)/(4u)).
    c0 = low + 2*z0 - 2*atan_bounds(z1)[1] + 2*atan_bounds(ratio(high))[0]
    c1 = high + 2*z1 - 2*atan_bounds(z0)[0] + 2*atan_bounds(ratio(low))[1]
    assert Q(227829, 100000) < c0 <= c1 < Q(227830, 100000)


def projection_bound():
    s, a, end, count = Q(21, 50), Q(42, 25), Q(103, 200), 64
    step = end / count

    def h_bounds(q):
        m = sqrt_bounds(1 + (a + q/s)**2)
        n = sqrt_bounds(1 + (a - q/s)**2)
        return (m[0] + n[0])/2, (m[1] + n[1])/2

    def polynomial(t):
        return 2 + t**2 + t**4/12 + t**6/40 + 5*t**8/448

    values = [h_bounds(i*step) for i in range(count + 1)]
    cost = Q(0)
    for left, right in zip(values, values[1:]):
        t0 = (right[0] - left[1]) / step
        t1 = (right[1] - left[0]) / step
        assert 0 < t0 <= t1 < Q(5, 8)
        cost += step * polynomial(t0)

    cos_lower = sqrt_bounds(1 - s**2)[0]
    assert cos_lower > Q(90752410, 10**8)
    assert values[-1][1] < Q(208578986, 10**8)
    assert cost > Q(108026510, 10**8)
    lower_bound = (Q(227829, 100000) + 3*a*cos_lower + cost) / values[-1][1]
    assert lower_bound > Q(38031044, 10**7) > Q(38031, 10000)


if __name__ == "__main__":
    planar_constant()
    projection_bound()
    print("Verified with rational arithmetic: m_3 > 3.8031044 > 3.8031.")
