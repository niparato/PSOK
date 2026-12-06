"""Independent, exact audit of the proposed game, using (5), (9)-(10), (24)-(26).

No solver checker is read or imported. Sparse polynomial identities are checked
symbolically, not by fitting their values on a grid. Policy grids are exhaustive
only on the stated finite grids. The continuum/analytic arguments remain
mathematical arguments; this program does not pretend to enumerate Borel policies.
"""
from fractions import Fraction as F
from itertools import product
from math import comb


class Poly:
    """Rational polynomials in v,d,e,z, for exact integration and identities."""
    def __init__(self, terms=0):
        if isinstance(terms, Poly):
            terms = terms.a
        if not isinstance(terms, dict):
            terms = {(0, 0, 0, 0): F(terms)}
        self.a = {k: F(c) for k, c in terms.items() if c}

    def __add__(self, other):
        out = self.a.copy()
        for k, c in Poly(other).a.items():
            out[k] = out.get(k, F(0)) + c
        return Poly(out)

    __radd__ = __add__

    def __neg__(self):
        return Poly({k: -c for k, c in self.a.items()})

    def __sub__(self, other):
        return self + -Poly(other)

    def __rsub__(self, other):
        return Poly(other) + -self

    def __mul__(self, other):
        out = {}
        for a, c in self.a.items():
            for b, f in Poly(other).a.items():
                k = tuple(i + j for i, j in zip(a, b))
                out[k] = out.get(k, F(0)) + c*f
        return Poly(out)

    __rmul__ = __mul__

    def __pow__(self, n):
        assert isinstance(n, int) and n >= 0
        out = Poly(1)
        for _ in range(n):
            out = out*self
        return out

    def at(self, substitutions):
        out = Poly()
        for powers, c in self.a.items():
            term = Poly(c)
            for j, n in enumerate(powers):
                term *= Poly(substitutions.get(j, variables[j]))**n
            out += term
        return out

    def integral(self, j=3, upper=1):
        out = Poly()
        for powers, c in self.a.items():
            n = powers[j] + 1
            rest = list(powers)
            rest[j] = 0
            out += Poly({tuple(rest): c/F(n)}) * Poly(upper)**n
        return out

    def number(self):
        assert all(not any(k) for k in self.a), self.a
        return sum(self.a.values(), F(0))

    def __eq__(self, other):
        return self.a == Poly(other).a


variables = [Poly({tuple(int(i == j) for i in range(4)): 1}) for j in range(4)]
v, d, e, z = variables
counts = {}


def require(condition, label):
    if not condition:
        raise AssertionError(label)
    counts[label.split(':')[0]] = counts.get(label.split(':')[0], 0) + 1


def level(x):
    return 1 + (1+x)*F(1, 100)


def reservoir(x):
    return (16*level(x)-F(3, 2))*F(1, 5)


# Six rewards, ordered exactly as f1,g1,h1,f2,g2,h2 in paper (5).
def six(kind, x):
    if kind == 'main':
        return 0, level(x), 0, level(x), 0, 0
    if kind == 'probe':
        return -1, 3*x, -1, x, 0, 0
    if kind == 'high':
        return -1, 6*x, -1, x, 0, 0
    if kind == 'guard':
        return x, 2, x, -1, 0, 0
    assert kind == 'reservoir'
    return F(-9, 10), F(-9, 10), F(-9, 10), reservoir(x), reservoir(x), reservoir(x)


def expectation(rewards, future, p, r, q):
    a, b, c, f, g, h = rewards
    # Four disjoint events, generated from the independent private uniforms.
    return tuple(p*(1-r)*alone + p*r*joint + (1-p)*q*follow
                 + (1-p)*(1-q)*tail
                 for alone, joint, follow, tail in ((a, c, b, future[0]),
                                                   (g, h, f, future[1])))


def admissible(rewards, future, p, q):
    now = expectation(rewards, future, p, F(1, 3), q)
    # Compare with both pure current leader deviations and both follower choices.
    leader = all(now[0] >= expectation(rewards, future, a, F(1, 3), q)[0]
                 for a in (0, 1))
    follower = all(now[1] >= expectation(rewards, future, p, F(1, 3), b)[1]
                   for b in (0, 1))
    return leader and follower, now


def check_primitives():
    for kind, x in product(('main', 'probe', 'high', 'guard', 'reservoir'), (F(0), F(1))):
        data = six(kind, x)
        require(max(map(abs, data)) <= 6 and sum(map(abs, data)) <= 36,
                'data: bounded six rewards')
        require(max(data[3:]) <= 3, 'data: follower global upper bound')
        for p, q in product((F(0), F(1, 2), F(1)), repeat=2):
            require(expectation(data, (v, d), p, 0, q)
                    == expectation(data, (v, d), p, 1, q), 'data: r cancels')
    require(F(3, 2) < reservoir(0) <= reservoir(1) < 3, 'bounds: reservoirs')
    require((18+5*F(-9, 10))*F(1, 16) == F(27, 32), 'bounds: leader continuation')
    require((9+5*reservoir(1))*F(1, 16) < F(3, 2), 'bounds: follower continuation')
    require(5*reservoir(0)*F(1, 16) >= F(29, 32) > F(27, 32), 'bounds: player order')
    require(level(0) == F(101, 100) and level(1) == F(51, 50), 'bounds: reward range')
    # k=1+s*(t-c), t=x**n in [0,1], c=1/(n+1) in (0,1/2].
    # Extremes of this affine expression occur at rectangle vertices.
    for sign, t, c in product((-1, 1), (0, 1), (0, F(1, 2))):
        require(0 <= 1+sign*(t-c) <= 2, 'kernel: universal density envelope')
    for n in range(1, 33):
        beta = F(1, 2**n)
        ks = [1+s*(z**n-F(1, n+1)) for s in (-1, 1)]
        require(sum(ks) == 2, 'kernel: paired cancellation')
        for k in ks:
            require(k.integral() == 1, 'kernel: exact normalization')
        # The remaining geometric sum is exactly 2**(-n), not discarded.
        partial = sum((F(1, 2**j) for j in range(1, n+1)), F(0))
        require(partial+beta == 1 and beta*F(1, 2) == F(1, 2**(n+1)),
                'kernel: geometric mass and remainder recurrence')
    require(F(1, 4)+4*F(1, 8)+2*F(1, 8) == 1, 'kernel: reference probability')
    require(2*F(1, 8)+F(1, 8)+F(5, 8) == 1, 'kernel: outgoing probability')
    # Destination densities: I->P cancels beta; P->I uses k; E->E is atomic.
    for k in (0, 2):
        require(F(k, 16)/F(1, 8) <= 8 and F(k)/F(1, 4) <= 8,
                'kernel: interval density bound')
    require(F(5, 8)/F(1, 8) <= 8 and 1/F(1, 8) == 8,
            'kernel: atomic density bound')
    require((1-z)*reservoir(0)+z*reservoir(1) == reservoir(z), 'kernel: affine baseline')
    require(F(1, 2) < 1, 'data: discount contraction')


# Integrate the terminal rewards themselves on the two threshold regions.
# Unlike a numerical quadrature, these are identities for arbitrary v,d.
def integrated_auxiliary(kind):
    cut = v if kind == 'guard' else d
    data = six(kind, z)
    right = (data[0], data[4]) if kind == 'guard' else (data[1], data[3])
    return tuple(Poly(tail).integral(upper=cut)
                 + Poly(pay).integral() - Poly(pay).integral(upper=cut)
                 for tail, pay in zip((v, d), right))


rows = {kind: integrated_auxiliary(kind) for kind in ('probe', 'high', 'guard')}


def evaluate_row(kind, first, second):
    return tuple(a.at({0: first, 1: second}).number() for a in rows[kind])


def check_symbolic_algebra():
    P, H, G = (rows[k] for k in ('probe', 'high', 'guard'))
    require(P == (v*d+F(3, 2)*(1-d*d), F(1, 2)*(1+d*d)), 'algebra: probe integration')
    require(H == (v*d+3*(1-d*d), F(1, 2)*(1+d*d)), 'algebra: high integration')
    require(G == (F(1, 2)*(1+v*v), v*d), 'algebra: guard integration')
    require(sum(P)-2 == d*(v-d), 'algebra: probe factorization')
    require(sum(H+G)-4 == (v-d)*(F(1, 2)*(v+d)+2*d), 'algebra: uniform factorization')
    reference = [evaluate_row(k, F(1, 2), F(1, 2)) for k in rows]
    total = tuple(sum(pair[j] for pair in reference) for j in (0, 1))
    require(total == (F(9, 2), F(3, 2)), 'algebra: reference means')
    require((total[0]+5*F(-9, 10))*F(1, 16) == 0, 'algebra: leader calibration')
    require((total[1]+5*reservoir(z))*F(1, 16) == level(z), 'algebra: follower calibration')
    t = P[1]
    require(2*(d-e)*(t-t.at({1: e})) == (d-e)**2*(d+e), 'algebra: centered positive factor')
    require((2*d-1)*(t-t.at({1: F(1, 2)})) == (d-F(1, 2))**2*(d+F(1, 2)),
            'algebra: diagonal positive factor')
    diagonal_uniform = (H[1]+G[1]).at({0: d})
    require((2*d-1)*(diagonal_uniform-diagonal_uniform.at({1: F(1, 2)}))
            == 3*(d-F(1, 2))**2*(d+F(1, 2)), 'algebra: uniform diagonal factor')
    require(1+F(51, 100)**2-F(3, 2) == F(-2399, 10000) < 0, 'algebra: final contradiction')


def check_policies():
    grid = [F(i, 4) for i in range(5)]
    for kind, x, first, second in product(rows, [F(i, 6) for i in range(7)], grid[:-1], grid[:-1]):
        found = False
        for p, q in product(grid, repeat=2):
            ok, value = admissible(six(kind, x), (first, second), p, q)
            if not ok:
                counts['rejected local policies'] = counts.get('rejected local policies', 0)+1
                continue
            found = True
            if kind == 'guard':
                require(value[0] == max(x, first), 'local: leader guard optimum')
                if x != first:
                    require(value == ((first, second) if x < first else (x, 0)), 'local: guard threshold')
            else:
                require(p == 0 and value[1] == max(x, second), 'local: follower threshold optimum')
                if x != second:
                    require(value == ((first, second) if x < second else (six(kind, x)[1], x)),
                            'local: follower threshold values')
        require(found, 'local: nonvacuous enumeration')
    for x, gap, slack, p, q in product((F(0), F(1, 2), F(1)),
                                      (F(-1, 4), F(0), F(1, 4)),
                                      (F(0), F(1, 8), F(1, 2)), grid, grid):
        ok, value = admissible(six('main', x), (-gap-slack, level(x)+gap), p, q)
        if not ok:
            continue
        if gap > 0:
            require(p == 1 and value == (0, 0), 'local: positive gap')
        elif gap < 0:
            require(value[0] == value[1], 'local: negative gap equality')
            if slack == 0:
                require(p == 0 and value == (level(x), level(x)), 'local: negative diagonal gap')
                require((value[1]-1)*gap < 0, 'local: strict integral sign')
        else:
            require(value[1] == (1-p)*level(x), 'local: zero gap follower')
            require(p == 0 or value[0] == 0, 'local: zero gap leader')
    for j, first, second, p, q in product((0, 1), (F(-3), F(0), F(3)),
                                         (F(-1), F(0), F(3, 2)), grid, grid):
        ok, value = admissible(six('reservoir', j), (first, second), p, q)
        if ok:
            require(value == (F(-9, 10), reservoir(j)), 'local: forced reservoir values')


def average(poly):
    return Poly(poly).integral().number()


def check_continuum_profiles():
    # Genuine Lebesgue polynomial profiles, not discretized point masses.
    # Three actual sign pairs plus an exactly normalized uniform remainder.
    probes = [(F(1, 2**(n+1)), 1+s*(z**n-F(1, n+1)))
              for n in range(1, 4) for s in (-1, 1)] + [(F(1, 8), Poly(1))]
    require(sum((weight*k for weight, k in probes), Poly()) == 1, 'profiles: normalized finite kernel')
    options = [(a, b) for a in (F(0), F(3, 4), F(3, 2))
               for b in (F(0), F(3, 4), F(3, 2)) if a <= b]
    bernstein = [(1-z)**2, 2*z*(1-z), z*z]
    for coefficients in product(options, repeat=3):
        U, W = [sum((basis*pair[j] for basis, pair in zip(bernstein, coefficients)), Poly())
                for j in (0, 1)]
        u, w = average(U)*F(1, 2), average(W)*F(1, 2)
        h, g = evaluate_row('high', u, w), evaluate_row('guard', u, w)
        leader, follower = Poly(h[0]+g[0]), Poly(h[1]+g[1])
        factored = Poly((u-w)*(F(1, 2)*(u+w)+2*w))
        centered = F(0)
        diagonal = (2*w-1)*F(3, 2)*(w*w-F(1, 4))
        for weight, kernel in probes:
            a, b = average(kernel*U)*F(1, 2), average(kernel*W)*F(1, 2)
            lp, wp = evaluate_row('probe', a, b)
            leader += weight*kernel*lp
            follower += weight*kernel*wp
            factored += weight*kernel*b*(a-b)
            centered += weight*(b-w)**2*(b+w)
            diagonal += weight*(b-F(1, 2))**2*(b+F(1, 2))
        b1 = (leader+5*F(-9, 10))*F(1, 16)
        D = (follower+5*reservoir(z))*F(1, 16)-level(z)
        require(16*(b1+D) == factored, 'profiles: aggregate polynomial identity')
        require(16*average((W-2*w)*D) == centered >= 0, 'profiles: centered integral identity')
        require((centered == 0) == (W == 2*w), 'profiles: moment separation')
        if U == W:
            require(b1+D == 0, 'profiles: equal player cancellation')
            require(16*average((W-1)*D) == diagonal >= 0, 'profiles: diagonal integral identity')
        counts['Lebesgue profiles'] = counts.get('Lebesgue profiles', 0)+1


def check_moment_and_scope():
    # Exact polynomial binomial identities underlying the Bernstein argument.
    for n in range(1, 13):
        probabilities = [comb(n, j)*z**j*(1-z)**(n-j) for j in range(n+1)]
        require(sum(probabilities) == 1, 'moments: binomial normalization')
        require(sum((F(j, n)-z)*p for j, p in enumerate(probabilities)) == 0,
                'moments: binomial mean')
        require(sum((F(j, n)-z)**2*p for j, p in enumerate(probabilities)) == z*(1-z)*F(1, n),
                'moments: binomial variance')
    # Exhibit a leader policy for which Theorem 3.33's null-tie hypothesis fails.
    # Main p=1-1/m, P/H p=0, G p=1 above 1/2 and 0 below, E p=1.
    # Follower values: main=1, P/H=max(z,1/2), G=1/2 below 1/2, 0 above.
    # Their discounted means make b2=m identically; these are Bellman-optimal.
    aux_mean = (Poly(F(1, 2)).integral(upper=F(1, 2))
                + z.integral() - z.integral(upper=F(1, 2))).number()
    guard_mean = F(1, 2)*F(1, 2)
    require(aux_mean == F(5, 8), 'scope: explicit follower probe value')
    require((2*aux_mean+guard_mean+5*reservoir(z))*F(1, 16) == level(z),
            'scope: positive-measure main indifference set')
    for x in (F(0), F(1, 3), F(1)):
        p = 1-1/level(x)
        require(0 <= p <= 1 and (1-p)*level(x) == 1, 'scope: explicit main follower Bellman value')


def main():
    check_primitives()
    check_symbolic_algebra()
    check_policies()
    check_continuum_profiles()
    check_moment_and_scope()
    print('PASS: independent exact audit; all checks survived.')
    for name, count in sorted(counts.items()):
        print(f'  {name}: {count}')
    print('Verified: six rewards, kernel masses/density bounds, local action cases,')
    print('symbolic threshold integrals and factorizations, both integral identities,')
    print('Bernstein moments, final strict bound, and failure of Theorem 3.33 hypothesis.')
    print('Not a finite-state nonexistence inference: analyticity, Polish/Borel facts,')
    print('and uniqueness from all moments are reviewed mathematically in REVIEW.md.')


if __name__ == '__main__':
    main()
