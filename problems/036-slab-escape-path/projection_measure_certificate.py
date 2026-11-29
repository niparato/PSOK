"""Exact certificate for the projection-only relaxation of the spatial slab problem.

Run with Python 3.8+. All interval endpoints are integers scaled by 10**12.
The certificate holds for every 2.27828 <= c <= 2.27831, with
B = 13*c/12 + 3/c and h = sqrt(B**2 - 13). On the unit sphere it proves

    H(n) = mean_{i,j=+-1} sqrt(B**2 - (3*n[0]+2*i*n[1]+j*h*n[2])**2) >= c.

The only analytic input is H(n) >= c when n[2] = 0. This follows by
maximizing B(theta)**2 = c**2 + x**2 + y**2 + x**2*y**2/c**2 over theta,
where x = 3*cos(theta), y = 2*sin(theta). The maximum is B**2.
"""

from math import isqrt

SCALE = 10**12


class Interval:
    """Closed real interval [lo / SCALE, hi / SCALE]."""

    def __init__(self, lo, hi=None):
        self.lo = lo
        self.hi = lo if hi is None else hi

    def __add__(self, other):
        other = interval(other)
        return Interval(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Interval(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + (-interval(other))

    def __rsub__(self, other):
        return interval(other) - self

    def __mul__(self, other):
        other = interval(other)
        products = [a * b for a in (self.lo, self.hi) for b in (other.lo, other.hi)]
        return Interval(min(products) // SCALE, -(-max(products) // SCALE))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = interval(other)
        assert other.lo > 0
        reciprocal = Interval(SCALE**2 // other.hi, -(-SCALE**2 // other.lo))
        return self * reciprocal

    def square(self):
        low = 0 if self.lo <= 0 <= self.hi else min(self.lo**2, self.hi**2)
        high = max(self.lo**2, self.hi**2)
        return Interval(low // SCALE, -(-high // SCALE))

    def sqrt(self):
        assert self.lo >= 0
        return Interval(isqrt(self.lo * SCALE), 1 + isqrt(self.hi * SCALE))


def interval(a):
    return a if isinstance(a, Interval) else Interval(a * SCALE)


C = Interval(2278280000000, 2278310000000)
B = 13 * C / 12 + interval(3) / C
H = (B.square() - 13).sqrt()


def chart_vector(chart, p, t):
    one = interval(1)
    return ((one, p, t), (p, one, t), (p, t, one))[chart]


def certify_by_support(chart, p, t):
    # N(x)=|x| H(x/|x|) is the mean of the four convex seminorms |q cross x|,
    # with q=(3,2i,jh). Their sum is 4*N. A subgradient G of that sum at
    # the center gives 4*N(x) >= G dot x by positive homogeneity.
    # G dot x - 4*c*|x| is concave, so it suffices to check the four corners.
    center = chart_vector(chart, Interval((p.lo + p.hi) // 2), Interval((t.lo + t.hi) // 2))
    center_norm_sq = sum(y.square() for y in center)
    gradient = [0, 0, 0]
    for i in (-1, 1):
        for j in (-1, 1):
            q = (3, 2 * i, j * H)
            a = sum(x * y for x, y in zip(center, q))
            radicand = B.square() * center_norm_sq - a.square()
            if radicand.lo <= 0:
                return False
            denom = radicand.sqrt()
            for k in range(3):
                gradient[k] += (B.square() * center[k] - a * q[k]) / denom

    for p_corner in (p.lo, p.hi):
        for t_corner in (t.lo, t.hi):
            x = chart_vector(chart, Interval(p_corner), Interval(t_corner))
            dot = sum(a * b for a, b in zip(gradient, x))
            norm = sum(y.square() for y in x).sqrt()
            if dot.lo < (4 * C * norm).hi:
                return False
    return True


def certify_by_convexity(p, t):
    # On chart (1,p,t), use evenness in t and convexity from 0 up to t.hi.
    # A summand is f=sqrt(B**2-x**2), x=(a+b*t)/sqrt(k+t**2),
    # with a=3+2*i*p, b=j*h, k=1+p**2. Its second derivative is
    # -x*xpp/f - B**2*xp**2/f**3. Enclose the sum's derivative directly.
    t = Interval(0, t.hi)
    k = 1 + p.square()
    denom_sq = k + t.square()
    denom = denom_sq.sqrt()
    derivative_lower = 0
    for i in (-1, 1):
        a = 3 + i * 2 * p
        for j in (-1, 1):
            b = j * H
            x = (a + b * t) / denom
            radicand = B.square() - x.square()
            if radicand.lo <= 0:
                return False
            f = radicand.sqrt()
            xp = (b * k - a * t) / (denom * denom_sq)
            xpp = (-a * k + 2 * a * t.square() - 3 * b * k * t) / (denom * denom_sq.square())
            derivative_lower += (-x * xpp / f - B.square() * xp.square() / (radicand * f)).lo
    return derivative_lower >= 0


def certify_chart(chart):
    # Reflections reduce to the first octant. Rescaling the largest
    # coordinate to 1 gives three square charts, each with p,t in [0,1].
    stack = [(0, SCALE, 0, SCALE, 0)]
    support_cells = convex_cells = split_cells = max_depth = 0
    while stack:
        a, b, c, d, depth = stack.pop()
        p, t = Interval(a, b), Interval(c, d)
        if certify_by_support(chart, p, t):
            support_cells += 1
            continue
        if (chart == 0 and a >= SCALE // 5 and b <= 6 * SCALE // 10
                and d <= SCALE // 4 and certify_by_convexity(p, t)):
            convex_cells += 1
            continue
        if depth >= 12:
            raise ArithmeticError(f"Uncertified cell in chart {chart}: {(a, b, c, d)}")
        split_cells += 1
        max_depth = max(max_depth, depth + 1)
        pm, tm = (a + b) // 2, (c + d) // 2
        for p0, p1 in ((a, pm), (pm, b)):
            for t0, t1 in ((c, tm), (tm, d)):
                stack.append((p0, p1, t0, t1, depth + 1))
    return support_cells, convex_cells, split_cells, max_depth


if __name__ == "__main__":
    print("chart, support leaves, convexity leaves, subdivisions, max depth")
    for chart_index in range(3):
        print(chart_index + 1, *certify_chart(chart_index))
