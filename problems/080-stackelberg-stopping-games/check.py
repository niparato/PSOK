"""Exact checks for PROOF.md. No input files, simulations, or numerical solvers."""
from fractions import Fraction as Q
from itertools import product
from math import comb


Z, ONE = Q(0), Q(1)
HALF = Q(1, 2)
A = Q(-9, 10)


def check(ok, context):
    if not ok:
        raise AssertionError(context)


def m(x):
    return 1 + (1 + x) / 100


def B(x):
    return (16 * m(x) - Q(3, 2)) / 5


def rewards(row, x):
    """Return payoff pairs for leader stops (either reply), follower alone stops."""
    return {
        'I': ((Z, Z), (m(x), m(x))),
        'P': ((-ONE, Z), (3*x, x)),
        'H': ((-ONE, Z), (6*x, x)),
        'G': ((x, Z), (Q(2), -ONE)),
        'E': ((A, B(x)), (A, B(x))),
    }[row]


def primitives():
    # Interval endpoints suffice for affine rewards and affine baseline mixtures.
    for x in (Z, ONE):
        for row in 'IPHGE':
            S, F = rewards(row, x)
            check(max(map(abs, S+F)) <= 6 and max(S[1], F[1]) <= 3, (row, x))
            check(sum(map(abs, S+S+F)) <= 36, 'six rewards')
    check((m(Z), m(ONE)) == (Q(101, 100), Q(51, 50)), 'm endpoints')
    check(Q(3, 2) < B(Z) <= B(ONE) < 3, 'terminal follower bound')
    check((3*6 + 5*A)/16 == Q(27, 32), 'upper b1')
    check((3*3 + 5*B(ONE))/16 < Q(3, 2), 'upper b2')
    check(5*B(Z)/16 >= 1-Q(3, 32) > Q(27, 32), 'lower b2')
    check(HALF*Q(3, 2) == Q(3, 4) < 1, 'thresholds inside interval')
    check(1 + (m(ONE)/2)**2 - Q(3, 2) == -Q(2399, 10000) < 0, 'final gap')
    for x in (Z, Q(1, 5), ONE):
        check(B(x) == (1-x)*B(Z) + x*B(ONE), 'affine terminal expectation')
        for N in range(1, 9):
            law = [comb(N, j)*x**j*(1-x)**(N-j) for j in range(N+1)]
            var = sum(mass*(Q(j, N)-x)**2 for j, mass in enumerate(law))
            check(sum(law) == 1 and var == x*(1-x)/N <= ONE/(4*N), 'Bernstein variance')
        probe_mass = ref_mass = Z
        for n in range(1, 33):
            beta = Q(1, 2**n)
            monomial_integral = ONE/(n+1)
            for s in (-1, 1):
                k = 1 + s*(x**n - monomial_integral)
                endpoints = [1+s*(t-monomial_integral) for t in (Z, ONE)]
                check(0 <= min(endpoints) <= k <= max(endpoints) <= 2, 'kernel range')
                check(1+s*(monomial_integral-ONE/(n+1)) == 1, 'kernel integral')
                prob, ref = beta*k/16, beta/8
                check(prob/ref <= 8 and k/Q(1, 4) <= 8, 'probe density bounds')
                probe_mass += prob
                ref_mass += ref
            # Geometric remainder equals beta after n sign-pairs.
            check(probe_mass + beta/8 == Q(1, 8), 'paired transition mass')
            check(ref_mass + beta/4 == Q(1, 4), 'paired reference mass')
        other = [Q(1, 8), Q(1, 8), 5*(1-x)/8, 5*x/8]
        check(sum(other) + Q(1, 8) == 1 and max(other)/Q(1, 8) <= 8, 'other transitions')
        check(Q(1, 4) + 4*Q(1, 8) + Q(1, 4) == 1 and ONE/Q(1, 8) == 8, 'reference')


def action(S, F, b, p, q):
    """One-step expectation and necessary rational-action tests (allow off-path q)."""
    c = tuple(q*f + (1-q)*t for f, t in zip(F, b))
    val = tuple(p*s + (1-p)*t for s, t in zip(S, c))
    ok = val[0] == max(S[0], c[0]) and (p == 1 or c[1] == max(F[1], b[1]))
    return ok, val


def local_cases():
    mesh = [Q(j, 4) for j in range(5)]
    mixes = [Z, HALF, ONE]
    count = 0
    for row, z, v, d in product('PHG', mesh, mesh[:-1], mesh[:-1]):
        S, F = rewards(row, z)
        valid = 0
        for p, q in product(mixes, repeat=2):
            ok, val = action(S, F, (v, d), p, q)
            count += 1
            if not ok:
                continue
            valid += 1
            if row == 'G':
                check(val[0] == max(z, v), 'leader guard value')
                if z != v:
                    check(val == (S if z > v else (v, d)), (row, z, v, d))
            else:
                check(p == 0 and val[1] == max(z, d), 'follower guard value')
                if z != d:
                    check(val == (F if z > d else (v, d)), (row, z, v, d))
        check(valid, 'local guard action exists')
    for e, p, q in product((Z, ONE), mixes, mixes):
        S, F = rewards('E', e)
        ok, val = action(S, F, (HALF*A, HALF*B(e)), p, q)
        if ok:
            check(val == S, 'reservoir')
        count += 1
    # Check all three signs, both under the inequality and under equality in (1).
    for x, D, slack, p, q in product(mesh, [-HALF, Z, HALF], mesh, mixes, mixes):
        S, F = rewards('I', x)
        b = (-D-slack, m(x)+D)
        ok, (U, W) = action(S, F, b, p, q)
        count += 1
        if not ok:
            continue
        if D > 0:
            check((p, U, W) == (1, 0, 0), 'strict positive D')
        elif D < 0:
            check(U == W, 'strict negative D')
            if not slack:
                check(p == 0 and U == m(x), 'strict case on diagonal')
        else:
            check(W == (1-p)*m(x) and (p == 0 or U == 0), 'tie case')
    return count


def threshold_integral(row, v, d):
    # Integrate directly, exactly: on each side of the threshold the outcome
    # is affine in z, hence its mean on the subinterval is its midpoint value.
    split = v if row == 'G' else d
    ans = [Z, Z]
    for lo, hi in ((Z, split), (split, ONE)):
        if lo == hi:
            continue
        z = (lo+hi)/2
        S, F = rewards(row, z)
        p = int(row == 'G' and z > v)
        q = int(row != 'G' and z > d)
        ok, val = action(S, F, (v, d), p, q)
        check(ok, 'integrated actions must be best replies')
        for j in (0, 1):
            ans[j] += (hi-lo)*val[j]
    return tuple(ans)


def rows(v, d):
    return ((d*v + 3*(1-d*d)/2, (1+d*d)/2),
            (d*v + 3*(1-d*d), (1+d*d)/2),
            ((1+v*v)/2, v*d))


def tables():
    grid = [Q(j, 8) for j in range(9)]
    for v, d in product(grid, repeat=2):
        P, H, G = r = rows(v, d)
        check(r == tuple(threshold_integral(i, v, d) for i in 'PHG'), 'integrated table')
        check(sum(P)-2 == d*(v-d), 'probe sum')
        check(sum(H+G)-4 == (v-d)*((v+d)/2+2*d), 'uniform sum')
        e = HALF
        tdiff = (1+d*d)/2 - (1+e*e)/2
        check(tdiff == (d-e)*(d+e)/2, 'probe difference of squares')
        check(2*(d-e)*tdiff >= 0, 'diagonal sign')
        diff = (1+3*d*d)/2 - (1+3*e*e)/2
        check((2*d-1)*diff >= 0, 'uniform diagonal sign')
    r = rows(HALF, HALF)
    check(tuple(map(sum, zip(*r))) == (Q(9, 2), Q(3, 2)), 'reference calibration')
    for x in (Z, ONE):
        check((Q(9, 2)+5*A)/16 == 0 and (Q(3, 2)+5*B(x))/16 == m(x), 'baseline')


def tiny_profiles():
    # Discretize the main measure, center each probe using that exact measure.
    # Each of two positive probe weights represents a sign pair. No sampling.
    pts = (Z, HALF, ONE)

    def mean(vec):
        return sum(vec)/len(pts)

    probes = []
    for n, weight in ((1, Q(2, 3)), (2, Q(1, 3))):
        center = mean([x**n for x in pts])
        for s in (-1, 1):
            k = tuple(1 + s*(x**n-center) for x in pts)
            probes.append((weight/2, k))
    check(all(mean(k) == 1 for _, k in probes), 'normalized discrete densities')
    options = [(u, w) for u in (Z, HALF, ONE) for w in (Z, HALF, ONE) if u <= w]
    count = 0
    for profile in product(options, repeat=len(pts)):
        U, W = zip(*profile)
        u, w = mean(U)/2, mean(W)/2
        H, G = (threshold_integral(row, u, w) for row in 'HG')
        b1, D, rhs = [], [], []
        cent = diag = Z
        P = []
        for coef, k in probes:
            v = mean([a*b for a, b in zip(k, U)])/2
            d = mean([a*b for a, b in zip(k, W)])/2
            l, t = threshold_integral('P', v, d)
            P.append((coef, k, l, t, d*(v-d)))
            cent += coef*2*(d-w)*(d*d-w*w)/2
            diag += coef*(2*d-1)*(d*d-Q(1, 4))/2
        for j, x in enumerate(pts):
            l = sum(c*k[j]*lp for c, k, lp, _, _ in P)
            t = sum(c*k[j]*tp for c, k, _, tp, _ in P)
            b1.append((l + H[0]+G[0]+5*A)/16)
            D.append((t + H[1]+G[1]+5*B(x))/16-m(x))
            rhs.append(sum(c*k[j]*term for c, k, _, _, term in P)
                       + (u-w)*((u+w)/2+2*w))
            check(16*(b1[j]+D[j]) == rhs[j] <= 0, 'aggregate factorization')
        check(16*mean([(a-2*w)*b for a, b in zip(W, D)]) == cent >= 0, 'centered identity')
        check((cent == 0) == (len(set(W)) == 1), 'moment separation on three points')
        if U == W:
            diag += (2*w-1)*3*(w*w-Q(1, 4))/2
            check(16*mean([(a-1)*b for a, b in zip(W, D)]) == diag >= 0, 'diagonal identity')
            check(all(val == 0 for val in rhs), 'equality on diagonal')
        count += 1
    return count


if __name__ == '__main__':
    primitives()
    cases = local_cases()
    tables()
    profiles = tiny_profiles()
    print(f'Exact checks passed: game data, value bounds, {cases} local action cases,')
    print(f'threshold integrals, calibration, and both moment tests ({profiles} small profiles).')
    print('Continuum conclusion: the two analytic-gap cases are excluded in PROOF.md.')
