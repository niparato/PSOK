"""Exact checks for PROOF.md. Run with py -3.12 tools/check.py."""
from fractions import Fraction as F
from itertools import product
from math import isqrt


if not __debug__:
    raise RuntimeError('Assertions must be enabled')


D = 4  # product of two two-action simplices has four coordinates
zero = (F(0),) * 4


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def add(a, b):
    return tuple(x + y for x, y in zip(a, b, strict=True))


def diff(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def dist2(a, b):
    v = diff(a, b)
    return dot(v, v)


def harmonic(n):
    h = [F(0)]
    for i in range(1, n + 1):
        h.append(h[-1] + F(1, i))
    return h


def root_ceiling(n):
    u = isqrt(isqrt(n))
    return u + (u**4 < n)


def schedules(n):
    h = harmonic(n)
    q = root_ceiling(n)
    return ([F(0)] + [4 * i / h[i] for i in range(1, n + 1)],
            [4 + F(i, q) for i in range(n + 1)])


def weight_error(b, n):
    return sum(max(0, b[n] / n - (b[i] - b[i - 1]))
               for i in range(1, n + 1)) / b[n]


def check_schedules(limit):
    h = harmonic(limit)
    a, _ = schedules(limit)
    for n in range(1, limit + 1):
        assert a[n] > a[n - 1]
        j = sum(1 / u for u in a[1:n + 1])
        assert j <= h[n]**2 / 4 and j / a[n] <= h[n]**3 / (16 * n)
        assert a[n] / n == 4 / h[n] and 1 / a[n] == h[n] / (4*n)
        assert h[n]**4 <= 4**4 * n
        if n & (n - 1) == 0:
            assert h[n] >= 1 + F(n.bit_length() - 1, 2)
        assert a[1] >= a[n] / n
        if n >= 2:
            assert a[n] - a[n-1] == 4/h[n] * (1 - F(n-1, n) / h[n-1])
            assert a[n] - a[n-1] >= 4/h[n] * (1 - 1/h[n-1])
        k = isqrt(n)
        assert weight_error(a, n) <= sum(1/h[i] for i in range(1, n)) * F(1,n) <= F(k,n) + 1/h[k]
        _, b = schedules(n)
        q = root_ceiling(n)
        assert (q-1)**4 < n <= q**4 <= 16*n
        j = sum(1 / u for u in b[1:])
        assert weight_error(b, n) == 4/b[n]
        assert (1 / b[n])**4 * n**3 <= 16
        assert (b[n] / n - F(4,n))**4 * n <= 1
        assert j <= q * h[n] and (j/h[n])**4 <= 16*n
        # Divide by D (B=D), then compare the two parts of (1).
        outside = (b[n] + 4*j)/n + 2/b[n]
        inside = 2*(4*j/b[n] + weight_error(b, n))
        assert outside**4 * n <= 41**4 and inside**4 * n <= 12**8
    assert 5 + 8*4 + 4 == 41 and 2*(16*4+8) == 12**2 and 41+12 == 53


def response(c, b):
    # Minimize <c,v> + b ||v||^2/2 on each simplex independently.
    result = []
    for i in (0, 2):
        p = max(F(0), min(F(1), (1 + (c[i+1] - c[i])/b)/2))
        result.extend((p, 1-p))
    # First-order optimality against every vertex, including clipped cases.
    for i in (0, 2):
        assert sum(result[i:i+2]) == 1 and min(result[i:i+2]) >= 0
        grad = [c[k] + b*result[k] for k in (i, i+1)]
        assert min(grad) >= dot(grad, result[i:i+2])
    return tuple(result)


def losses(A, z):
    a, b, c, d = A
    x, xx, y, yy = z
    return (a*y+b*yy, c*y+d*yy, -a*x-c*xx, -b*x-d*xx)


def gap(A, z):
    rows = [dot(A[i:i+2], z[2:]) for i in (0, 2)]
    cols = [dot(A[k::2], z[:2]) for k in (0, 1)]
    g = max(cols) - min(rows)
    assert 0 <= g <= 1
    return g


def regularizer(v):
    return dot(v, v) / 2


def check_game(A, b):
    s = h = psum = zsum = zero
    j = penalty = F(0)
    value = -b[0] * regularizer((F(1,2),)*4)
    B = 1  # tighter than D for squared Euclidean norm on this product
    for t in range(1, len(b)):
        z = response(add(s, h), b[t])
        last_h, h = h, losses(A, z)
        assert dot(h, h) <= D and dot(h, z) == 0
        s = add(s, h)
        p = response(s, b[t])
        assert b[t]**2 * dist2(p,z) <= dist2(last_h,h) <= 4*D
        reg = regularizer(p)
        assert 0 <= reg <= B
        beta = b[t] - b[t-1]
        old, value = value, -dot(s,p) - b[t]*reg
        assert value-old <= -dot(h,p)-beta*reg <= 2*D/b[t]-beta*reg
        j += 1/b[t]
        penalty += beta*reg
        assert value <= 2*D*j - penalty
        zsum, psum = add(zsum,z), add(psum,p)
        w, u = (tuple(v/t for v in vs) for vs in (zsum, psum))
        assert s == losses(A,zsum) and dot(s,w) == 0
        assert dist2(w,u) <= 4*D*(j/t)**2 and dot(s,u) <= 2*D*j
        assert gap(A,w) <= (value + B*b[t])/t <= (2*D*j + B*b[t])/t
        e = regularizer(u) + (dot(s,u)+value)/b[t]
        error = 4*D*j/b[t] + B*weight_error(b,t)
        assert dist2(p,u)/2 <= e <= error
        base = (B*b[t]+4*D*j)/t + 2*D/b[t]
        assert max(0, gap(A,z)-base)**2 <= 2*D*error


def main():
    check_schedules(128)
    games = list(product((F(0), F(1,2), F(1)), repeat=4))
    for i in (3, 5, 17, 257):
        delta = F(1,i)
        A = (F(1,2)+delta, F(1,2), F(0), F(1))
        for p in (F(0), F(1,2), F(1)):
            assert losses(A, (p,1-p,p,1-p))[:2] == (F(1,2)+delta*p,1-p)
        games.append(A)
    steps = schedules(24)
    for A in games:
        for b in steps:
            check_game(A, b)
    print(f'Passed: exact schedule checks through 128; {len(games)} two-action matrices, '
          'both schedules, every iterate through 24. Quadratic optima, potentials and gap bounds verified.')


if __name__ == '__main__':
    main()
