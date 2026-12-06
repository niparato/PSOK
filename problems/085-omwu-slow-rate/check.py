"""Exact checks for the 4 by 4 counterexample (no third-party modules)."""
from fractions import Fraction as F
from itertools import product, permutations

bits = tuple(product(range(2), repeat=2))
eta = F(1, 1024)
h = eta / 4
c = F(1, 4)


def instance(k):
    a, b, eps = (F(1, k**d) for d in (3, 2, 12))
    A, A0 = [], []
    for i, r in bits:
        row, additive = [], []
        for j, l in bits:
            f, g = (i-a)*(j-b), (r-c)*(l-c)
            additive.append((f+b*g)/4)
            row.append((f+b*g+eps*f*g)/4)
        A.append(row)
        A0.append(additive)
    return a, b, eps, A, A0


def dot(u, v):
    return sum(x*y for x, y in zip(u, v, strict=True))


def gap(A, p, q):
    return max(dot(col, p) for col in zip(*A)) - min(dot(row, q) for row in A)


def prod_law(a, c):
    return [(a if i else 1-a)*(c if r else 1-c) for i, r in bits]


def binary(a, b, u, v):
    return max(-b*(u-a), (1-b)*(u-a)) + max(a*(v-b), -(1-a)*(v-b))


def determinant3(M):
    result = 0
    for i, j, l in permutations(range(3)):
        sign = (-1)**((i > j) + (i > l) + (j > l))
        result += sign*M[0][i]*M[1][j]*M[2][l]
    return result


def matrix_checks(k):
    a, b, eps, A, A0 = instance(k)
    assert max(abs(x) for row in A for x in row) <= F(3, 4)
    assert sum(x*x for row in A for x in row) <= 4**2
    assert eta <= F(1, 4*(54*4+9))
    p, q = prod_law(a, c), prod_law(b, c)
    assert sum(p) == sum(q) == 1 and min(p+q) > 0
    assert all(dot(row, q) == 0 for row in A)
    assert all(dot(col, p) == 0 for col in zip(*A))
    assert determinant3(A) != 0  # leading minor; normalized kernels unique

    laws = [[F(z, 3) for z in t] for t in product(range(4), repeat=4) if sum(t) == 3]
    for p, q in product(laws, repeat=2):
        u, U = p[2]+p[3], p[1]+p[3]
        v, V = q[2]+q[3], q[1]+q[3]
        d1, d2 = binary(a, b, u, v), binary(c, c, U, V)
        assert d1 >= 0 and d2 >= 0
        d0, d = gap(A0, p, q), gap(A, p, q)
        assert 4*d0 == d1+b*d2 and abs(d-d0) <= eps/2
        if max(abs(U-c), abs(V-c)) >= F(1, 32) or v <= b/2:
            assert d >= b/1024
    return len(laws)**2


def certificate(k):
    # All inequalities in k below have their worst endpoint at k=1024
    # after the substitutions shown in the proof (equalities are identities).
    a, b, eps, _, _ = instance(k)
    s = h*b
    N, S, T = 1/(h*a), k**4/h, k**5/(64*h)
    assert all(t.denominator == 1 for t in (N, S, T))
    assert 0 < N < S < T and T == 64*k**5
    mixed = h*eps*(T+2)
    assert mixed/b == F(1, 64*k**5)+2*h/k**10
    assert mixed <= s  # equivalently k^-5/64 + 2h k^-10 <= h
    # The per-score tolerance s, including the sign of each history correction.
    assert h*a*N+h+s <= 2 and 1+3**2 == 10
    assert F(1, 10)-b >= F(1, 16) and 1/(1-h-s) <= 2
    assert 2*h*(1+16/h) == 2*h+32 <= 34
    x_upper = -h*N/10+h*T*b+h+s
    assert h*T*b == 1/(64*a) and F(1, 10)-F(1, 64)-a*(h+s) >= F(1, 16)
    assert x_upper <= -1/(16*a) and 2*(16*a)**2 == 512*a*a <= a/2
    y_upper = 34+h+s-h*a*(S-N)/2
    assert h*a*(S-N) == k-1 and y_upper <= -F(k, 4)
    assert 6*F(4, k)**3 == F(384, k**3) <= b/2
    # Early convex-energy certificate, based on gradient and score errors.
    graderr = 3*s/4 + 3*(s/4)
    assert graderr == 3*s/2 and 2*s*graderr*S == 3*h
    init = 2*2*(c-F(1, 2))**2
    near = 2*F(1, 16)**2 / ((c-F(1, 16))*(1-c-F(1, 16)))
    assert init == F(1, 4) and near == F(2, 33) and init-3*h > near
    assert F(1, 16)-s/4 >= F(1, 32)
    early, late = b*c/32/4, (1-a)*(b/2)/4
    assert early == b/512 and late >= b/16
    assert min(early, late)-eps/2 >= b/1024
    assert b**5*T**2 == 64**2 and F(1, 2)-F(2, 5) == F(1, 10)


# Independent direct-update test. Intervals are outward-rounded only when
# stored; everything within a step is exact rational arithmetic.
D = 2**100


def outward(lo, hi):
    assert lo <= hi
    return F((lo*D)//1, D), F(-((-hi*D)//1), D)


def payoff_bounds(row, law):
    terms = [(a*lo, a*hi) if a >= 0 else (a*hi, a*lo) for a, (lo, hi) in zip(row, law)]
    return sum(t[0] for t in terms), sum(t[1] for t in terms)


def exp_bounds(x):
    # For |x| <= 1/2 the absolute series tail after degree 8 is
    # <= |x|^9 sum_{j>=0} (1/2)^j (even dropping the factorials).
    assert abs(x) <= F(1, 2)
    term = val = F(1)
    for n in range(1, 9):
        term *= x/n
        val += term
    err = 2*abs(x)**9
    return val-err, val+err


def step(law, feedback, old_feedback, rate):
    weights = []
    for (lo, hi), (l, r), (L, R) in zip(law, feedback, old_feedback):
        x, y = sorted((rate*(2*l-R), rate*(2*r-L)))
        xl, yr = exp_bounds(x)[0], exp_bounds(y)[1]
        assert min(lo, xl) > 0
        weights.append((lo*xl, hi*yr))
    dl, dr = map(sum, zip(*weights))
    return [outward(l/dr, r/dl) for l, r in weights]


def direct(k, steps):
    _, b, _, A, _ = instance(k)
    p = q = [(c, c)]*4
    oldp, oldq = p, q
    for _ in range(steps):
        loss = [payoff_bounds(row, q) for row in A]
        gain = [payoff_bounds(col, p) for col in zip(*A)]
        nextp = step(p, loss, [payoff_bounds(row, oldq) for row in A], -eta)
        nextq = step(q, gain, [payoff_bounds(col, oldp) for col in zip(*A)], eta)
        p, oldp, q, oldq = nextp, p, nextq, q
        dg_lo = (max(payoff_bounds(col, p)[0] for col in zip(*A))
                 - min(payoff_bounds(row, q)[1] for row in A))
        assert dg_lo >= b/1024


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O; checks use assertions.')
    for k in (1024, 1025, 2048):
        certificate(k)
        count = matrix_checks(k)
        direct(k, 16)
        print(f'k={k}: all-time certificate to T={64*k**5}; equilibrium, {count} strategy pairs and 16 direct interval steps OK')
    print('Verified: min gap >= k^-2/1024 at T=64 k^5 (4 x 4 counterexample).')
