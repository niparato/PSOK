"""Independent, deterministic audit of the finite claims in PROOF.md.

Uses the stochastic model and objective in paper.txt, Section 3. No solver code
is imported. Every transcendental quantity is enclosed by rational intervals;
no floating point, sampling, or numerical tolerances are used. Finite tests do
not replace the martingale and calculus arguments for arbitrary horizons.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb, factorial, isqrt

SCALE = 1 << 100


def require(ok, message):
    if not ok:
        raise AssertionError(message)


class Box:
    """Outward-rounded exact interval arithmetic on a fixed rational lattice."""
    def __init__(self, lo, hi=None):
        lo, hi = Q(lo), Q(lo if hi is None else hi)
        require(lo <= hi, 'reversed interval')
        if lo == hi:
            self.lo = self.hi = lo  # Preserve exact rational equalities.
        else:
            self.lo = Q((lo * SCALE).__floor__(), SCALE)
            self.hi = Q((hi * SCALE).__ceil__(), SCALE)

    def __add__(self, other):
        other = box(other)
        return Box(self.lo + other.lo, self.hi + other.hi)

    __radd__ = __add__

    def __neg__(self):
        return Box(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + -box(other)

    def __rsub__(self, other):
        return box(other) + -self

    def __mul__(self, other):
        other = box(other)
        ends = [x*y for x in (self.lo, self.hi)
                for y in (other.lo, other.hi)]
        return Box(min(ends), max(ends))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = box(other)
        require(other.lo > 0 or other.hi < 0, 'division through zero')
        return self * Box(1/other.hi, 1/other.lo)

    def square(self):
        lower = 0 if self.lo <= 0 <= self.hi else min(self.lo**2, self.hi**2)
        return Box(lower, max(self.lo**2, self.hi**2))


def box(x):
    return x if isinstance(x, Box) else Box(x)


def overlap(a, b):
    a, b = box(a), box(b)
    return max(a.lo, b.lo) <= min(a.hi, b.hi)


@lru_cache(None)
def exp_at(x):
    x = Q(x)
    if x == 0:
        return Box(1)
    if x < 0:
        return Box(1) / exp_at(-x)
    # Positive Taylor series, with the remaining terms bounded geometrically.
    n = max(80, 4*x.__ceil__())
    term = Q(1)
    total = term
    for j in range(1, n+1):
        term *= x/j
        total += term
    first = term*x/(n+1)
    tail = first/(1-x/(n+2))
    return Box(total, total+tail)


def exp(x):
    x = box(x)
    return Box(exp_at(x.lo).lo, exp_at(x.hi).hi)


@lru_cache(None)
def log_at(x):
    x = Q(x)
    require(x > 0, 'nonpositive log argument')
    if x == 1:
        return Box(0)
    if x < 1:
        return -log_at(1/x)
    # Reduce to [1,2]; integrate the geometric series for 2/(1-z^2).
    power = 0
    while x > 2:
        x /= 2
        power += 1
    z = (x-1)/(x+1)
    n = 90
    total = 2*sum((z**(2*j+1)/Q(2*j+1) for j in range(n)), Q(0))
    tail = 2*z**(2*n+1)/((2*n+1)*(1-z*z))
    result = Box(total, total+tail)
    return result + power*log_at(Q(2)) if power else result


def log(x):
    x = box(x)
    return Box(log_at(x.lo).lo, log_at(x.hi).hi)


@lru_cache(None)
def root(x):
    x = Q(x)
    require(x >= 0, 'negative square root')
    k = isqrt((x.numerator*SCALE*SCALE)//x.denominator)
    return Box(Q(k, SCALE), Q(k if k*k*x.denominator == x.numerator*SCALE*SCALE else k+1, SCALE))


def clip(x):
    return Box(max(Q(0), min(Q(1), x.lo)),
               max(Q(0), min(Q(1), x.hi)))


def confidence_budget(k, t):
    target, power, exponent = 2*k*t*t, 1, 0
    while power < target:
        power *= 2
        exponent += 1
    return exponent


def gibbs(q, values, eta):
    weights = [qa*exp(eta*v) for qa, v in zip(q, values)]
    z = sum(weights, Box(0))
    if sum(qa > 0 for qa in q) == 1:
        return [Box(int(qa > 0)) for qa in q], z
    return [w/z for w in weights], z


def objective(p, q, r, eta):
    value = Box(0)
    for pa, qa, ra in zip(p, q, r):
        if qa:
            value += pa*(ra-log(pa/qa)/eta)
        else:
            require(pa.lo == pa.hi == 0, 'mass outside reference support')
    return value


def noise_law(kind, mean):
    if kind == 'bernoulli':
        return [(y-mean, p) for y, p in ((Q(0), 1-mean), (Q(1), mean)) if p]
    if kind == 'sign':
        return [(Q(-1), Q(1, 2)), (Q(1), Q(1, 2))]
    require(kind == 'wide', 'unknown noise law')
    return [(Q(j-8, 2), Q(comb(16, j), 2**16)) for j in range(17)]


COUNTERS = dict(trees=0, leaves=0, nodes=0, zero=0, early=0, late=0,
                unsaturated=0, bad_leaves=0, adaptive_nodes=0)


def tree(tmax, reference, means, eta, kind):
    k = len(reference)
    q, r = tuple(map(Q, reference)), tuple(map(Q, means))
    eta = Q(eta)
    require(sum(q) == 1 and min(q) >= 0 and all(0 <= x <= 1 for x in r), 'invalid instance')
    laws = [noise_law(kind, ra) for ra in r]
    for law in laws:
        require(sum(p for _, p in law) == 1, 'noise mass')
        require(sum(e*p for e, p in law) == 0, 'noise mean')
        require(sum(e*e*p for e, p in law) <= 1, 'noise variance')
    # Centered Bernoulli noise is 1/2-sub-Gaussian by Hoeffding's lemma.
    # Sign laws are conditionally 1-sub-Gaussian by cosh(x)<=exp(x^2/2).
    # The wide law is the sum of 16 independent signs divided by 4.
    L = confidence_budget(k, tmax)
    optimal, zr = gibbs(q, r, eta)
    jstar = objective(optimal, q, r, eta)
    history = [[] for _ in r]  # noises, not rewards
    mass = Box(0)
    bad = Box(0)
    expected_loss = Box(0)
    realized = Box(0)
    predictable = Box(0)
    moments = [[Box(0) for _ in range(tmax)] for _ in r]
    tails = [[Box(0) for _ in range(tmax)] for _ in r]
    late_cost = [[Box(0) for _ in range(tmax)] for _ in r]

    @lru_cache(None)
    def node(state):
        indices, charges, modes = [], [], []
        local_good = True
        for a, (n, total_noise) in enumerate(state):
            if n:
                m = r[a]+total_noise/n
                local_good &= total_noise**2 <= 2*L*n
            if not n:
                u, h, mode = Box(1), Box(eta/2), 'zero'
            elif n < 2*L*eta*eta:
                u = clip(Box(m)+root(Q(2*L, n)))
                h, mode = 2*root(Q(2*L, n)), 'early'
                if u.lo > 0 and u.hi < 1:
                    COUNTERS['unsaturated'] += 1
            else:
                u, h, mode = clip(Box(m)), Box(2*eta*(m-r[a])**2), 'late'
            COUNTERS[mode] += 1
            indices.append(u)
            charges.append(h)
            modes.append(mode)
        p, zu = gibbs(q, indices, eta)
        direct = jstar-objective(p, q, r, eta)
        identity = (log(zr)-log(zu))/eta + sum(
            (pa*(u-ra) for pa, u, ra in zip(p, indices, r)), Box(0))
        require(overlap(direct, identity), 'objective / loss identity mismatch')
        differences = [u-ra for qa, u, ra in zip(q, indices, r) if qa]
        if all(d.lo == d.hi == differences[0].lo for d in differences):
            # Exact Gibbs invariance under adding a constant on the support.
            require(direct.lo <= 0 <= direct.hi, 'constant-shift zero loss')
            direct = Box(0)
        # All loss tests use enclosures of the actual objective, not just its tangent.
        require(direct.lo >= 0, 'Gibbs optimality / nonnegative regret')
        require(direct.hi <= eta/2, 'unconditional loss cap')
        tangent = Box(0)
        for a, (pa, u, ra) in enumerate(zip(p, indices, r)):
            x = eta*(u-ra)
            g = (x+exp(-x)-1)/eta
            tangent += pa*g
            if local_good:
                if x.lo == x.hi == 0:
                    require(charges[a].lo >= 0, 'zero error charge')
                else:
                    require(g.hi <= charges[a].lo, 'per-arm charge bound')
        if direct.lo == direct.hi == 0 and tangent.lo == tangent.hi == 0:
            pass  # Exact equality, not an approximate comparison.
        else:
            require(direct.hi <= tangent.lo, 'log-tangent inequality')
        if local_good:
            require(direct.hi <= sum((pa*h for pa, h in zip(p, charges)), Box(0)).lo,
                    'good-history policy charge')
        if state != tuple((0, Q(0)) for _ in r) and any(
                pa.hi < qa or pa.lo > qa for pa, qa in zip(p, q)):
            COUNTERS['adaptive_nodes'] += 1
        COUNTERS['nodes'] += 1
        return p, direct, charges, modes

    def walk(t, prob, accumulated_loss, accumulated_charge, good):
        nonlocal mass, bad, expected_loss, realized, predictable
        if t == tmax:
            COUNTERS['leaves'] += 1
            mass += prob
            expected_loss += prob*accumulated_loss
            realized += prob*accumulated_charge
            if not good:
                COUNTERS['bad_leaves'] += 1
                bad += prob
            for a, seq in enumerate(history):
                for n in range(1, tmax+1):
                    stopped = sum(seq[:n], Q(0))
                    moments[a][n-1] += prob*stopped**2
                    if len(seq) >= n and stopped**2 > 2*L*n:
                        tails[a][n-1] += prob
            return
        state = tuple((len(seq), sum(seq, Q(0))) for seq in history)
        p, loss, charges, modes = node(state)
        predictable += prob*sum((pa*h for pa, h in zip(p, charges)), Box(0))
        for a, pa in enumerate(p):
            if not q[a]:
                continue
            if modes[a] == 'late':
                n = len(history[a])
                late_cost[a][n-1] += prob*pa*charges[a]
            for e, pe in laws[a]:
                history[a].append(e)
                n = len(history[a])
                ok = sum(history[a], Q(0))**2 <= 2*L*n
                walk(t+1, prob*pa*pe, accumulated_loss+loss,
                     accumulated_charge+charges[a], good and ok)
                history[a].pop()

    walk(0, Box(1), Box(0), Box(0), True)
    require(mass.lo <= 1 <= mass.hi, 'trajectory probability mass')
    require(bad.hi <= Q(1, tmax), 'confidence failure budget')
    require(overlap(realized, predictable), 'predictable / realized charge mismatch')
    require(expected_loss.hi <= realized.lo + eta/2, 'unconditional expected charge bound')
    H = sum((Q(1, n) for n in range(1, tmax+1)), Q(0))
    require(expected_loss.hi <= eta*k*(1+8*L+2*H), 'intermediate cumulative bound')
    final_bound = eta*k*(19+26*log_at(Q(tmax)).lo/log_at(Q(2)).hi)
    require(expected_loss.hi <= final_bound, 'claimed constants')
    for a in range(k):
        for n in range(1, tmax+1):
            require(moments[a][n-1].hi <= n, 'stopped second moment')
            require(tails[a][n-1].hi <= 2*exp_at(Q(-L)).lo, 'stopped tail bound')
            require(late_cost[a][n-1].hi <= 2*eta/n, 'late-count expected cost')
    if kind == 'wide':
        require(bad.lo > 0, 'wide-noise case never exercised bad event')
    COUNTERS['trees'] += 1


def scalar_and_accounting_checks():
    scalar_cases = 0
    for x in (Q(j, 16) for j in range(-64, 65)):
        g = Box(x)+exp_at(-x)-1
        if x:
            require(g.lo >= 0, 'g nonnegative')
            if x > 0:
                require(g.hi <= x and g.hi <= x*x/2, 'one-sided g estimates')
            if abs(x) <= 1:
                require(g.hi <= 2*x*x, 'two-sided g estimate')
        scalar_cases += 1
    # The factorial inequality proves the sub-Gaussian certificate for sign laws.
    for j in range(65):
        require(factorial(2*j) >= 2**j*factorial(j), 'sign mgf coefficient bound')
    grids = 0
    for k, t in product(range(1, 17), range(1, 65)):
        L = confidence_budget(k, t)
        require(2**(L-1) < 2*k*t*t <= 2**L, 'ceil logarithm')
        require(Q(2*k*t, 2**L) <= Q(1, t), 'union budget with e>=2')
        H = sum((Q(1, n) for n in range(1, t+1)), Q(0))
        if t > 1:
            require(H <= 1+log_at(Q(t)).lo, 'harmonic integral')
        if k <= t:
            require(2**L <= 4*t**3, 'L simplification')
            rhs = 19+26*log_at(Q(t)).lo/log_at(Q(2)).hi
            require(1+8*L+2*H <= rhs, 'final constant simplification')
        else:
            require(Q(t, 2) <= Q(k, 2), 'K>T cap shortcut')
        for eta in (Q(1, 32), Q(1, 4), Q(1, 2), Q(1), Q(4)):
            early = [n for n in range(1, t+1) if n < 2*L*eta*eta]
            total = sum((2*root(Q(2*L, n)) for n in early), Box(0))
            require(total.hi <= 8*L*eta, 'early-count sum')
            grids += 1
    # Equality at the switching threshold belongs to the late branch.
    for L, eta, n in ((2, Q(1, 2), 1), (8, Q(1, 2), 4), (2, Q(1), 4)):
        require(n == 2*L*eta*eta and not n < 2*L*eta*eta, 'threshold equality')
    return scalar_cases, grids


def main():
    scalars, grids = scalar_and_accounting_checks()
    for t, q, r, eta, noise in product(
            (1, 4), ((Q(0), Q(1)), (Q(1, 3), Q(2, 3))),
            ((Q(0), Q(1)), (Q(1, 4), Q(3, 4))),
            (Q(1, 8), Q(1, 2), Q(2)), ('bernoulli', 'sign')):
        tree(t, q, r, eta, noise)
    for eta in (Q(1, 8), Q(1, 2)):
        tree(2, (Q(1, 3), Q(2, 3)), (Q(1, 4), Q(3, 4)), eta, 'wide')
    tree(3, (Q(1, 6), Q(1, 3), Q(1, 2)), (Q(0), Q(1, 2), Q(1)), Q(1, 4), 'sign')
    # Longer one-arm histories reach non-saturated optimistic indices.
    tree(32, (Q(1),), (Q(0),), Q(2), 'bernoulli')
    require(all(COUNTERS[key] for key in
                ('zero', 'early', 'late', 'unsaturated', 'bad_leaves', 'adaptive_nodes')),
            f'missing branch coverage: {COUNTERS}')
    print('PASS: independent exact rational-interval stochastic bandit enumeration')
    print('Coverage:', ', '.join(f'{key}={value}' for key, value in COUNTERS.items()))
    print(f'PASS: {scalars} scalar cases, {grids} budget/early-sum cases; threshold equalities')
    print('PASS: Gibbs objective, loss cap/charges, confidence failures, stopped moments/tails,')
    print('      predictable versus sampled costs, late charges, and both cumulative bounds.')
    print('Finite checks only: generality and the martingale conditioning require analytic review.')


if __name__ == '__main__':
    main()
