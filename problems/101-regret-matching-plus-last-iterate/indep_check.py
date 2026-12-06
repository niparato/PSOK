"""Independent exact audit of the two smoothed algorithms in paper.txt.

No solver-checker imports. Geometry is reconstructed by active constraints in
arbitrary small dimensions; projections are certified by their normal cones.
Finite tests cannot certify an all-real, all-time theorem or alternating PRM+.
"""
from fractions import Fraction as R
from itertools import combinations, product
from collections import Counter

COUNTS = Counter()


def require(condition, label):
    if not condition:
        raise AssertionError(label)
    COUNTS['checks'] += 1


def inner(a, b):
    return sum((x * y for x, y in zip(a, b, strict=True)), R(0))


def difference(a, b):
    return tuple(x - y for x, y in zip(a, b, strict=True))


def squared(a):
    return inner(a, a)


def unit(n, i):
    return tuple(R(k == i) for k in range(n))


def solve(rows, rhs):
    """Unique rational solution, or None for a singular square system."""
    n = len(rhs)
    a = [list(map(R, row)) + [R(b)] for row, b in zip(rows, rhs, strict=True)]
    for col in range(n):
        pivot = next((k for k in range(col, n) if a[k][col]), None)
        if pivot is None:
            return None
        a[col], a[pivot] = a[pivot], a[col]
        scale = a[col][col]
        a[col] = [x / scale for x in a[col]]
        for k in range(n):
            if k != col:
                scale = a[k][col]
                a[k] = [x - scale * y for x, y in zip(a[k], a[col], strict=True)]
    return tuple(row[-1] for row in a)


def vertices(n, inequalities, equality):
    """Enumerate vertices with a.x >= b and one independent equality."""
    found = set()
    for active in combinations(inequalities, n - 1):
        rows = [equality[0]] + [a for a, _ in active]
        rhs = [equality[1]] + [b for _, b in active]
        v = solve(rows, rhs)
        if v is not None and all(inner(a, v) >= b for a, b in inequalities):
            found.add(v)
    return sorted(found)


def simplex_constraints(n):
    return [(unit(n, k), R(0)) for k in range(n)]


def closest_point(target, inequalities):
    """Enumerate affine projections onto every possible active face.

    Precomputed Gram inverses are cached per polytope. A feasible stationary
    projection onto the true face occurs in this list, so the least distance
    among feasible candidates is the exact Euclidean projection.
    """
    key = tuple(inequalities)
    if key not in FACE_CACHE:
        n = len(target)
        faces = []
        for size in range(n):
            for active in combinations(inequalities, size):
                rows = [(R(1),) * n] + [a for a, _ in active]
                rhs = (R(1),) + tuple(b for _, b in active)
                gram = [[inner(a, b) for b in rows] for a in rows]
                invcols = [solve(gram, unit(len(rows), i)) for i in range(len(rows))]
                if all(c is not None for c in invcols):
                    faces.append((rows, rhs, invcols))
        FACE_CACHE[key] = faces
    candidates = []
    for rows, rhs, inverse in FACE_CACHE[key]:
        residual = [inner(a, target) - b for a, b in zip(rows, rhs, strict=True)]
        multipliers = [sum(inverse[j][i] * residual[j] for j in range(len(rows)))
                       for i in range(len(rows))]
        p = tuple(target[k] - sum(multipliers[j] * rows[j][k]
                                  for j in range(len(rows))) for k in range(len(target)))
        if all(inner(a, p) >= b for a, b in inequalities):
            candidates.append(p)
    require(bool(candidates), 'nearest equilibrium exists')
    return min(candidates, key=lambda p: squared(difference(target, p)))


FACE_CACHE = {}


class Game:
    def __init__(self, rows):
        self.A = tuple(tuple(map(R, row)) for row in rows)
        self.m, self.n = len(self.A), len(self.A[0])
        self.cols = tuple(zip(*self.A))
        self.D = max(self.m, self.n)
        self.B = 4 * self.D
        self.L = 8 * self.D**2 * max(R(1), *(abs(a) for row in self.A for a in row))
        # Independently solve both minimax linear programs by vertex enumeration.
        xi = [(unit(self.m, i) + (R(0),), R(0)) for i in range(self.m)]
        xi += [(tuple(-a for a in col) + (R(1),), R(0)) for col in self.cols]
        yi = [(unit(self.n, j) + (R(0),), R(0)) for j in range(self.n)]
        yi += [(row + (R(-1),), R(0)) for row in self.A]
        xv = vertices(self.m + 1, xi, ((R(1),) * self.m + (R(0),), R(1)))
        yv = vertices(self.n + 1, yi, ((R(1),) * self.n + (R(0),), R(1)))
        self.value = min(v[-1] for v in xv)
        require(self.value == max(v[-1] for v in yv), 'primal-dual minimax agreement')
        self.xopt = simplex_constraints(self.m) + [(tuple(-a for a in c), -self.value) for c in self.cols]
        self.yopt = simplex_constraints(self.n) + [(a, self.value) for a in self.A]
        self.eq = (min(v[:-1] for v in xv if v[-1] == self.value)
                   + min(v[:-1] for v in yv if v[-1] == self.value))
        require(self.gap(self.eq) == 0, 'LP saddle pair')
        # Each gap cell is a product of a maximizing-column region and a
        # minimizing-row region. Include weak ties and all lower-dimensional cells.
        xs, ys = set(), set()
        for col in self.cols:
            constraints = simplex_constraints(self.m) + [(difference(col, c), R(0)) for c in self.cols]
            xs.update(vertices(self.m, constraints, ((R(1),) * self.m, R(1))))
        for row in self.A:
            constraints = simplex_constraints(self.n) + [(difference(a, row), R(0)) for a in self.A]
            ys.update(vertices(self.n, constraints, ((R(1),) * self.n, R(1))))
        gaps = [self.gap(x + y) for x, y in product(xs, ys)]
        require(min(gaps) == 0, 'zero-gap cell vertex')
        self.delta = min((v for v in gaps if v > 0), default=None)
        require((self.delta is None) == (len(set(a for row in self.A for a in row)) == 1),
                'zero-gap exception iff constant matrix')
        COUNTS['cell_vertices'] += len(gaps)

    def normalize(self, w):
        x, y = w[:self.m], w[self.m:]
        require(min(w) >= 0 and sum(x) >= 1 and sum(y) >= 1, 'clipped-domain feasibility')
        return tuple(a / sum(x) for a in x) + tuple(b / sum(y) for b in y)

    def gap(self, strategy):
        x, y = strategy[:self.m], strategy[self.m:]
        return max(inner(x, c) for c in self.cols) - min(inner(a, y) for a in self.A)

    def F(self, w):
        z = self.normalize(w)
        x, y = z[:self.m], z[self.m:]
        losses = tuple(inner(row, y) for row in self.A)
        value = inner(x, losses)
        return tuple(a - value for a in losses) + tuple(value - inner(x, c) for c in self.cols)

    def project(self, w):
        return clipped_projection(w[:self.m]) + clipped_projection(w[self.m:])

    def nearest(self, z):
        result = closest_point(z[:self.m], self.xopt) + closest_point(z[self.m:], self.yopt)
        require(self.gap(result) == 0, 'nearest point has zero gap')
        return result

    def metric(self, vector, r=R(1), s=R(1)):
        return squared(vector[:self.m]) / r + squared(vector[self.m:]) / s

    def lift(self, z, r, s):
        return tuple(r * a for a in z[:self.m]) + tuple(s * a for a in z[self.m:])


def clipped_projection(v):
    """Sorted threshold construction in any dimension; exact KKT certificate."""
    p = tuple(max(R(0), a) for a in v)
    if sum(p) < 1:
        descending = sorted(v, reverse=True)
        for k in range(1, len(v) + 1):
            threshold = (sum(descending[:k]) - 1) / k
            if k == len(v) or descending[k] <= threshold:
                break
        p = tuple(max(R(0), a - threshold) for a in v)
    normal = difference(v, p)
    multiplier = max(normal)
    require(min(p) >= 0 and sum(p) >= 1, 'projection feasible')
    require(multiplier <= 0 and multiplier * (sum(p) - 1) == 0, 'mass KKT')
    require(all(a <= multiplier and (b == 0 or a == multiplier)
                for a, b in zip(normal, p, strict=True)), 'coordinate KKT')
    COUNTS['projections'] += 1
    return p


def advance(g, w, u, eta, predictive):
    h = g.project(tuple(a - eta * b for a, b in zip(w, g.F(u), strict=True)))
    nxt = g.project(tuple(a - eta * b for a, b in zip(w, g.F(h), strict=True)))
    return h, nxt, h if predictive else nxt


def local_checks(g, w, u, h, nxt, unext, eta, t=None):
    B, L = g.B, g.L
    z, zh = g.normalize(w), g.normalize(h)
    gap, halfgap = g.gap(z), g.gap(zh)
    Rw, Sw = sum(w[:g.m]), sum(w[g.m:])
    require(1 <= Rw <= B and 1 <= Sw <= B, 'block mass bound')
    near = g.nearest(z)
    dist2 = squared(difference(z, near))
    fw, fu, fh = g.F(w), g.F(u), g.F(h)
    require(gap >= 0 and halfgap >= 0, 'gap nonnegative')
    require(all(-f <= (a - b) / eta for f, a, b in zip(fu, h, w, strict=True)), 'residual coordinate signs')
    require(gap == -min(fw[:g.m]) - min(fw[g.m:]), 'residual is gap')
    for v1, v2 in ((w, h), (w, u), (h, u)):
        length2 = squared(difference(v1, v2))
        require(squared(difference(g.normalize(v1), g.normalize(v2))) <= 4 * g.D * length2,
                'normalization Lipschitz')
        require(squared(difference(g.F(v1), g.F(v2))) <= L**2 * length2, 'operator Lipschitz')
        require((g.gap(g.normalize(v1)) - g.gap(g.normalize(v2)))**2 <= L**2 * length2,
                'gap Lipschitz')
    if g.delta is None:
        require(w == h == nxt and gap == halfgap == 0, 'constant-game stationary path')
        return
    delta = g.delta
    K = 32 * B**2 / (delta**2 * eta**2) + R(B, 2)
    q = 1 - 1 / (4 * K)
    require(0 < q < 1, 'strict contraction factor')
    require(delta**2 * dist2 <= 4 * gap**2, 'equation (2)')
    matched = g.lift(near, Rw, Sw)
    trial = g.metric(difference(w, matched), Rw, Sw) + g.metric(difference(w, u), Rw, Sw) / 2
    require(g.metric(difference(w, matched), Rw, Sw) <= B * dist2, 'matched position error')
    # These are fixed comparator tests, NOT a discretized computation of min E.
    for star, r, s in ((g.eq, R(1), R(1)), (near, R(B), R(1)),
                       (near, R(1), R(B)), (near, Rw, Sw),
                       (g.eq, R(B + 1, 2), R(3, 2))):
        p = g.lift(star, r, s)
        v = difference(h, p)
        minty = inner(fh[:g.m], v[:g.m]) / r + inner(fh[g.m:], v[g.m:]) / s
        x, y = zh[:g.m], zh[g.m:]
        xs, ys = star[:g.m], star[g.m:]
        saddle_difference = sum(x[i] * g.A[i][j] * ys[j] - xs[i] * g.A[i][j] * y[j]
                                for i in range(g.m) for j in range(g.n))
        require(minty == saddle_difference and minty >= 0, 'equation (3), unequal masses')
        a2 = g.metric(difference(h, w), r, s)
        b2 = g.metric(difference(nxt, h), r, s)
        c2 = g.metric(difference(w, u), r, s)
        before = g.metric(difference(w, p), r, s) + c2 / 2
        after = g.metric(difference(nxt, p), r, s) + g.metric(difference(nxt, unext), r, s) / 2
        require(after + (a2 + b2 + c2) / 4 <= before, 'equation (4)')
        require(eta**2 * gap**2 <= 8 * B * (a2 + c2), 'equation (5)')
        require(trial <= 4 * B * gap**2 / delta**2 + B * c2 / 2, 'matched energy bound')
        require(trial <= K * (a2 + c2), 'equation (89), trial upper bound for min E')
        require(gap**2 <= L**2 * B * before and halfgap**2 <= 9 * L**2 * B * before,
                'output estimate in fixed metric')
        require(g.metric(difference(fh, fu), r, s) <= L**2 * B * g.metric(difference(h, u), r, s),
                'weighted Lipschitz')
        COUNTS['comparators'] += 1
    if t is not None:
        require(gap**2 <= 4 * L**2 * B * q**t, 'equation (1), current iterate')
        require(halfgap**2 <= 36 * L**2 * B * q**t, 'equation (1), intermediate iterate')
        require(2 * (squared(difference(w, h)) + squared(difference(h, nxt))) <= 32 * B * q**t,
                'squared two-segment path upper bound')
    COUNTS['updates'] += 1


def starts(n, extra=False):
    out = set(unit(n, i) for i in range(n))
    out.add((R(1, n),) * n)
    if extra:
        out.add(tuple(R(2 * (i + 1), n * (n + 1)) for i in range(n)))
    return sorted(out)


def exercise(rows, extra=False):
    g = Game(rows)
    max_eta = 1 / (8 * g.B * g.L)
    M = max(R(1), *(abs(a) for row in g.A for a in row))
    require(g.L**2 >= 6 * g.D**4 * M**2, 'paper Lipschitz step range')
    require(g.L**2 >= 36 * g.D**3 * M**2, 'derived Lipschitz constant')
    for eta in ((max_eta, max_eta / 3) if extra else (max_eta,)):
        require((8 * eta * g.L)**2 * g.B <= 1, 'weighted stepsize condition')
        for x, y, predictive in product(starts(g.m, extra), starts(g.n, extra), (False, True)):
            w = u = x + y
            for t in range(3):
                h, nxt, unext = advance(g, w, u, eta, predictive)
                local_checks(g, w, u, h, nxt, unext, eta, t)
                require(g.metric(difference(w, g.eq)) + g.metric(difference(w, u)) / 2 <= 4,
                        'equal-mass boundedness energy')
                require(squared(w) <= 16, 'Euclidean boundedness')
                w, u = nxt, unext
                COUNTS['trajectory_steps'] += 1
        # Nontrajectory histories exercise the local claims far from w=u,
        # including large and independent block masses and active zero entries.
        if extra:
            w = g.lift(starts(g.m)[0] + starts(g.n)[-1], R(g.B), R(1))
            u = g.lift(starts(g.m)[-1] + starts(g.n)[0], R(1), R(g.B))
            for predictive in (False, True):
                h, nxt, unext = advance(g, w, u, eta, predictive)
                local_checks(g, w, u, h, nxt, unext, eta)
                COUNTS['off_path_steps'] += 1
    COUNTS['games'] += 1


def main():
    # Projection boundary tests, independently of any game trajectory.
    for n in range(1, 5):
        for v in product((R(-2), R(-1), R(0), R(1, 2), R(2)), repeat=n):
            clipped_projection(v)
    # Young-inequality certificate: the error majorant minus the cross term
    # equals tau*((a-b)^2+(c-b)^2). The remaining descent coefficients follow.
    tau = R(1, 8)
    require((1 - tau, 1 - 2 * tau - R(1, 2), R(1, 2) - tau)
            == (R(7, 8), R(1, 4), R(3, 8)), 'descent coefficient arithmetic')
    require(9 * 4 == 36 and 2 * 4 * 4 == 32 and 32 * 4 == 128,
            'output and tail constants')
    for entries in product(range(-1, 2), repeat=4):
        exercise((entries[:2], entries[2:]))
    exercise(((3, 0), (-2, 2)))
    print('PASS: original finite suite: 82 games, both algorithms, 9 starts, 3 steps (4428 steps).', flush=True)
    additional = [
        ((0,),), ((R(7, 3),),), ((2, -1, 0),), ((2,), (-1,), (0,)),
        ((0, 1, -1), (-1, 0, 1), (1, -1, 0)),
        ((0, 0, 1), (0, 0, 1), (-1, -1, 0)),
        ((2, -1, 3), (0, 2, -2)), ((2, 0), (-1, 3), (1, -2)),
        ((R(1, 3), R(-2, 5)), (R(7, 4), R(2, 3))),
        ((100, -200), (-300, 400)), ((-2, -2, -2), (-2, -2, -2)),
    ]
    for rows in additional:
        exercise(rows, extra=True)
    print('PASS: extended rational, rectangular, 1-action, 3x3, degenerate, constant and scaled games;')
    print('      two stepsizes, unequal-mass comparators and independent off-path histories.')
    print('COUNTS:', ', '.join(f'{k}={v}' for k, v in sorted(COUNTS.items())))
    print('PASS: all finite checks survived. No claim of exhaustive real-game/time coverage,')
    print('      exact minimization over comparator metrics, or a result for alternating PRM+.')


if __name__ == '__main__':
    main()
