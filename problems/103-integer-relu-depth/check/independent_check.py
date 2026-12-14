"""Independent finite checks of SOLUTION.md (Python 3.12, standard library).

No code is taken from check.py. Instead of the described small-network
exhaustion and depth-1..5 tournaments, use seeded sign-certified networks,
serial signed-channel maximum circuits above the depth cap, and a rational
four-symbol grid. Polytope checks enumerate all hulls of subsets of a 3 by 3
point set and use supporting hyperplanes and pulling triangulations, not
lifted mixed cells or a binomial table. Simplex lattice volumes are gcds of
integer minors, so no lattice-basis choices or floating arithmetic are needed.
These finite experiments do not prove the infinite geometric/depth theorem.
"""

import argparse
from dataclasses import dataclass
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product
from math import gcd, prod
from random import Random


COUNTS = {}


def count(name, amount=1):
    COUNTS[name] = COUNTS.get(name, 0) + amount


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


@dataclass(frozen=True)
class Network:
    n: int
    # A bias is its stored (numerator, positive denominator), not reduced.
    layers: tuple

    def parameters(self):
        w = self.n
        h = 2
        denominators = []
        previous = self.n
        for weights, biases in self.layers:
            require(len(weights) == len(biases) > 0, 'invalid layer width')
            w = max(w, len(weights))
            for row, (a, b) in zip(weights, biases):
                require(len(row) == previous and b > 0, 'invalid affine row')
                require(all(type(c) is int for c in row), 'noninteger weight')
                h = max(h, abs(a), *(abs(c) for c in row))
                denominators.append(b)
            previous = len(weights)
        require(previous == 1, 'output is not scalar')
        return (w + 1) * h, prod(denominators)


def layer(rows, biases=None):
    rows = tuple(tuple(row) for row in rows)
    return rows, tuple(biases if biases is not None else [(0, 1)] * len(rows))


def integer_trace(net, numerator, denominator=1, zero=False):
    """Return D*denominator times each layer, including partial-sum maxima."""
    _, d = net.parameters()
    scale = d * denominator
    values = [d * v for v in numerator]
    trace, peaks = [], []
    for j, (weights, biases) in enumerate(net.layers):
        out, peak = [], 0
        for row, (a, b) in zip(weights, biases):
            total = 0
            for c, v in zip(row, values):
                total += c * v
                peak = max(peak, abs(total))
            total += 0 if zero else a * (scale // b)
            peak = max(peak, abs(total))
            out.append(max(0, total) if j + 1 < len(net.layers) else total)
        values = out
        trace.append(tuple(values))
        peaks.append(peak)
    return trace, peaks, scale


def rational_trace(net, x, zero=False):
    """Separate unscaled evaluator for cross-checking returned witnesses."""
    values = list(map(Q, x))
    trace = []
    for j, (weights, biases) in enumerate(net.layers):
        values = [sum((Q(c) * v for c, v in zip(row, values)), Q(0))
                  + (0 if zero else Q(a, b))
                  for row, (a, b) in zip(weights, biases)]
        if j + 1 < len(net.layers):
            values = [max(Q(0), v) for v in values]
        trace.append(tuple(values))
    return trace


def directions(n):
    return [(1,) * n, (-1,) * n] + [tuple(s if i == j else 0 for i in range(n))
                                                 for j in range(n) for s in (1, -1)]


def refute(net, variant='correct'):
    b, _ = net.parameters()
    t = 1 if variant == 'scale-one' else b ** len(net.layers) + 1
    probes = directions(net.n)
    if variant == 'no-constants':
        probes = probes[2:]
    if variant == 'no-negative-units':
        probes = probes[:2] + probes[2::2]
    evaluations = 0
    for z in probes:
        x = tuple(t * v for v in z)
        trace, _, scale = integer_trace(net, x)
        evaluations += 1
        if trace[-1][0] != scale * max(x):
            return x, evaluations
    return None, evaluations


def random_biases(rng, width):
    # Some deliberately unreduced encodings exercise the stored-numerator H.
    return [(rng.randrange(-7, 8) * f, rng.randrange(1, 8) * f)
            for f in (rng.randrange(1, 4) for _ in range(width))]


def promised_networks():
    rng = Random(103061)
    for n in range(3, 7):
        cap = (n - 1).bit_length() - 1
        for depth in range(cap + 1):
            for trial in range(32):
                for sign in (1, -1):
                    widths = [n] + [rng.randrange(1, n + 3) for _ in range(depth)] + [1]
                    layers = []
                    for j, (a, b) in enumerate(zip(widths, widths[1:])):
                        rows = [[rng.randrange(-3, 4) if j == 0 else rng.randrange(4)
                                 for _ in range(a)] for _ in range(b)]
                        if j == depth:
                            rows = [[sign * c for c in row] for row in rows]
                        layers.append(layer(rows, random_biases(rng, b)))
                    # After the first layer all weights are nonnegative, before
                    # the optional final negation. Thus F is convex or concave.
                    yield f'random-{n}-{depth}-{trial}-{sign}', Network(n, tuple(layers))
    for trial in range(32):
        a, b = rng.randrange(1, 5), rng.randrange(1, 5)
        # On C1 the first hinge is linear and the second negative convex;
        # on C2 both are linear; on C3 the second is zero. This certifies
        # concave, affine, convex respectively, without numerical shape tests.
        yield f'mixed-cones-{trial}', Network(3, (
            layer([[1, -1, 0], [0, 1, -1]], random_biases(rng, 2)),
            layer([[a, -b]], random_biases(rng, 1))))


def mutation_witnesses():
    n = 3
    identity = [[int(i == j) for i in range(n)] for j in range(n)]
    yield 'no-constants', 'sum-positive-parts', Network(n, (layer(identity), layer([[1] * n])))
    # Narrow integer tents along an injective integer projection of S.
    # Each triple's zero-bias output is (1-2+1)*rho(w.x)=0. Thus F=0,
    # globally convex, even though N interpolates M on every unscaled probe.
    projection = (4, 12, 36)
    rows, biases, output = [], [], []
    for z in directions(n):
        center = sum(a * b for a, b in zip(projection, z))
        for offset, coefficient in ((-1, 1), (0, -2), (1, 1)):
            rows.append(projection)
            biases.append((-center - offset, 1))
            output.append(max(z) * coefficient)
    yield 'scale-one', 'biased-tent-interpolation', Network(n, (
        layer(rows, biases), layer([output])))
    # x1 + rho(x2-x1) + rho(x3-x1) is convex; signed copies encode x1.
    yield 'no-negative-units', 'overcounted-maximum', Network(n, (
        layer([[1, 0, 0], [-1, 0, 0], [-1, 1, 0], [-1, 0, 1]]),
        layer([[1, -1, 1, 1]])))


def check_networks():
    rng = Random(103062)
    cases = list(promised_networks()) + [(name, net) for _, name, net in mutation_witnesses()]
    for name, net in cases:
        cap = (net.n - 1).bit_length() - 1
        require(len(net.layers) - 1 <= cap, f'{name}: depth cap')
        b, d = net.parameters()
        t = b ** len(net.layers) + 1
        x, used = refute(net)
        require(x is not None, f'{name}: refuter found no disagreement')
        require(used <= 2 * net.n + 2, f'{name}: evaluation budget')
        require(rational_trace(net, x)[-1][0] != max(x), f'{name}: false witness {x}')
        # Verify that it really returns the first disagreement, not just any one.
        expected = None
        for position, z in enumerate(directions(net.n), 1):
            probe = tuple(t * v for v in z)
            value = rational_trace(net, probe)[-1][0]
            if value != max(probe):
                expected = (probe, position)
                break
        require((x, used) == expected, f'{name}: wrong first disagreement')
        count('refuter evaluations', used)
        count('promised networks')
        for _ in range(3):
            q = rng.randrange(2, 10)
            u = tuple(rng.randrange(-17, 18) for _ in range(net.n))
            biased = rational_trace(net, [Q(v, q) for v in u])
            free = rational_trace(net, [Q(v, q) for v in u], zero=True)
            integers, _, scale = integer_trace(net, u, q)
            for j, (left, right, ints) in enumerate(zip(biased, free, integers), 1):
                require(all(abs(a - c) <= b ** j for a, c in zip(left, right)),
                        f'{name}: layer {j} bias bound at {u}/{q}: {left}, {right}')
                require(tuple(v * scale for v in left) == ints, f'{name}: evaluator mismatch')
                count('layer bias bounds')
            count('rational inputs')
        found = False
        for z in directions(net.n):
            f, _, _ = integer_trace(net, z, zero=True)
            delta = f[-1][0] - d * max(z)
            probe = tuple(t * v for v in z)
            biased, peaks, scale = integer_trace(net, probe)
            free, _, _ = integer_trace(net, probe, zero=True)
            require(free[-1][0] == t * f[-1][0], f'{name}: homogeneity')
            for j, peak in enumerate(peaks, 1):
                require(peak <= scale * b ** j * t, f'{name}: magnitude bound layer {j}')
                count('integer magnitude bounds')
            if delta:
                found = True
                require(delta % d == 0 and abs(delta) >= d, f'{name}: integer gap')
                actual = abs(biased[-1][0] - scale * max(probe))
                lower = t * abs(delta) - scale * b ** len(net.layers)
                require(actual >= lower >= scale, f'{name}: transfer at {z}: {actual}, {lower}')
                count('directional transfer gaps')
        require(found, f'{name}: no zero-bias probe gap')


def maximum_network(n, reverse=False):
    """Serial max circuit, using signed channels, with 2n hidden layers."""
    rows = [[s * int(i == j) for i in range(n)] for j in range(n) for s in (1, -1)]
    layers = [layer(rows)]
    order = list(range(n))
    if reverse:
        order.reverse()
    # Keep original signed inputs followed by signed current maximum.
    rows = [[int(i == j) for i in range(2 * n)] for j in range(2 * n)]
    rows += [[int(i == 2 * order[0] + k) for i in range(2 * n)] for k in (0, 1)]
    layers.append(layer(rows))
    for j in order[1:]:
        rows = [[int(i == k) for i in range(2 * n + 2)] for k in range(2 * n)]
        hinge = [0] * (2 * n + 2)
        hinge[-2:] = [1, -1]
        hinge[2 * j], hinge[2 * j + 1] = -1, 1
        layers.append(layer(rows + [hinge]))
        rows = [[int(i == k) for i in range(2 * n + 1)] for k in range(2 * n)]
        current = [0] * (2 * n + 1)
        current[2 * j], current[2 * j + 1], current[-1] = 1, -1, 1
        layers.append(layer(rows + [current, [-v for v in current]]))
    layers.append(layer([[0] * (2 * n) + [1, -1]]))
    return Network(n, tuple(layers))


def check_cones():
    # Integers represent a rational grid divided by six. It includes ties,
    # zero, and both signs; its spacing is deliberately nonuniform.
    for n in range(3, 7):
        for reverse in (False, True):
            net = maximum_network(n, reverse)
            for z in directions(n):
                values, _, scale = integer_trace(net, z)
                require(values[-1][0] == scale * max(z), f'max circuit S, n={n}, z={z}')
            count('probe-agreeing maximum circuits')
            for x in product((-9, -2, 0, 4), repeat=n):
                trace, _, scale = integer_trace(net, x, 6)
                value = trace[-1][0]
                require(6 * value == scale * max(x), f'max grid n={n}, x={x}/6, found={value}/{scale}')
                for i in range(n):
                    if x[i] != max(x):
                        continue
                    coefficients = [x[i] - x[j] for j in range(n)]
                    reconstructed = tuple(x[i] - coefficients[j] for j in range(n))
                    require(reconstructed == x and min(coefficients) >= 0, 'cone decomposition')
                    t = x[i] - min(x)
                    y = tuple((t if i == j else 0) - x[j] for j in range(n))
                    require(y[i] == max(y), f'second cone decomposition: {x}, {i}, {y}')
                    # F=M is affine on each cone; either shape sign is valid.
                    require(t - x[i] == max(y), 'subadditivity equality on cone')
                    count('cone decomposition cells')
                count('rational grid network points')
            # Independent Fraction evaluation at all probes and a nonsymmetric point.
            for x in directions(n) + [tuple(Q(j - 2, j + 1) for j in range(n))]:
                require(rational_trace(net, x)[-1][0] == max(x), 'maximum Fraction evaluation')


def check_limitation():
    rows = [[int(i == j) for i in range(5)] for j in range(5)]
    rows += [[-int(i == j) for i in range(5)] for j in range(2)]
    # Copy the seven nonnegative channels, then form p1-p2 and q1-q2 hinges.
    second = [[int(i == j) for i in range(7)] for j in range(7)]
    second += [[1, -1, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 1, -1]]
    net = Network(5, (layer(rows), layer(second), layer([[-3, 1, 1, 1, 1, -1, 0, 4, 1]])))
    samples = [(z, max(z)) for z in directions(5)] + [((1, 0, 1, 0, 0), 2)]
    for x, expected in samples:
        trace, _, scale = integer_trace(net, x)
        value = trace[-1][0]
        require(value == scale * expected, f'G({x}): expected {expected}, found {value}/{scale}')
        require(rational_trace(net, x)[-1][0] == expected, f'G rational evaluation at {x}')
        count('limitation network values')
    require(refute(net)[0] is None, 'G should evade probes (not a promised network)')


def determinant(matrix):
    """Fraction-free elimination, with exact divisibility checks."""
    n = len(matrix)
    if n == 0:
        return 1
    a = [list(row) for row in matrix]
    sign, previous = 1, 1
    for k in range(n - 1):
        pivot = next((i for i in range(k, n) if a[i][k]), None)
        if pivot is None:
            return 0
        if pivot != k:
            a[k], a[pivot] = a[pivot], a[k]
            sign = -sign
        p = a[k][k]
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                numerator = a[i][j] * p - a[i][k] * a[k][j]
                require(numerator % previous == 0, 'nonexact determinant elimination')
                a[i][j] = numerator // previous
            a[i][k] = 0
        previous = p
    return sign * a[-1][-1]


def canonical(points):
    return tuple(sorted(set(map(tuple, points))))


@cache
def projection(points):
    """Select independent coordinate columns by exact rational elimination."""
    base = points[0]
    a = [[Q(v - b) for v, b in zip(p, base)] for p in points[1:]]
    rank, columns = 0, []
    for j in range(len(base)):
        pivot = next((i for i in range(rank, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        p = a[rank][j]
        a[rank] = [v / p for v in a[rank]]
        for i in range(rank + 1, len(a)):
            c = a[i][j]
            if c:
                a[i] = [v - c * w for v, w in zip(a[i], a[rank])]
        columns.append(j)
        rank += 1
        if rank == len(a):
            break
    return tuple(columns)


@cache
def facets(points):
    columns = projection(points)
    r = len(columns)
    if r == 0:
        return ()
    coords = [tuple(p[j] for j in columns) for p in points]
    found, planes = set(), set()
    for ids in combinations(range(len(points)), r):
        origin = coords[ids[0]]
        edges = [tuple(a - b for a, b in zip(coords[i], origin)) for i in ids[1:]]
        normal = tuple((-1) ** j * determinant([[e[k] for k in range(r) if k != j] for e in edges])
                       for j in range(r))
        divisor = gcd(*normal)
        if not divisor:
            continue
        normal = tuple(v // divisor for v in normal)
        if next(v for v in normal if v) < 0:
            normal = tuple(-v for v in normal)
        offset = sum(a * b for a, b in zip(normal, origin))
        plane = (normal, offset)
        if plane in planes:
            continue
        planes.add(plane)
        values = [sum(a * b for a, b in zip(normal, p)) - offset for p in coords]
        if min(values) < 0 < max(values):
            continue
        face = tuple(points[i] for i, v in enumerate(values) if v == 0)
        if len(face) != len(points):
            found.add(face)
    require(found, f'no facets in positive dimension: {points}')
    return tuple(sorted(found))


@cache
def simplices(points):
    if not projection(points):
        return ((points[0],),)
    # Lexicographically first point is an exposed vertex (successive tiny
    # perturbations of coordinate objectives suffice on a finite set).
    apex = points[0]
    return tuple((apex,) + simplex for face in facets(points) if apex not in face
                 for simplex in simplices(face))


@cache
def volume(points):
    """Normalized volume in the saturated lattice of the affine span.

    For independent integer edge rows, gcd of maximal minors is the index
    of their row lattice in its saturation (integer elimination/Smith form).
    Thus it is precisely the simplex's normalized volume, also in lower
    dimension. Pulling simplices have disjoint relative interiors.
    """
    r = len(projection(points))
    if r == 0:
        return 1
    total = 0
    for simplex in simplices(points):
        edges = [tuple(a - b for a, b in zip(p, simplex[0])) for p in simplex[1:]]
        minors = [abs(determinant([[row[j] for j in columns] for row in edges]))
                  for columns in combinations(range(len(points[0])), r)]
        v = gcd(*minors)
        require(v > 0, f'degenerate pulling simplex: {simplex}')
        total += v
    return total


@cache
def faces(points):
    result = {points}
    for face in facets(points):
        result.update(faces(face))
    return frozenset(result)


@cache
def even_faces(points, r):
    return all(volume(face) % 2 == 0 for face in faces(points) if len(projection(face)) >= r)


def ambient_volume(points):
    return volume(points) if len(projection(points)) == len(points[0]) else 0


def planar_hull(points):
    points = canonical(points)
    if len(points) < 3:
        return points
    def cross(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    lower, upper = [], []
    for chain, ordered in ((lower, points), (upper, reversed(points))):
        for p in ordered:
            while len(chain) >= 2 and cross(chain[-2], chain[-1], p) <= 0:
                chain.pop()
            chain.append(p)
    return canonical(lower[:-1] + upper[:-1])


def polygon_info(points):
    """Independent shoelace/edge-gcd check of the generic geometry engine."""
    if len(points) == 1:
        return 0, True, True
    if len(points) == 2:
        length = gcd(*(a - b for a, b in zip(*points)))
        return 0, length % 2 == 0, True
    # Sort boundary vertices without angles: monotone chains.
    def cross(a, b, c):
        return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    chains = []
    for ordered in (points, reversed(points)):
        chain = []
        for p in ordered:
            while len(chain) >= 2 and cross(chain[-2], chain[-1], p) <= 0:
                chain.pop()
            chain.append(p)
        chains.append(chain)
    boundary = chains[0][:-1] + chains[1][:-1]
    edges = list(zip(boundary, boundary[1:] + boundary[:1]))
    v = abs(sum(a[0]*b[1]-a[1]*b[0] for a, b in edges))
    e1 = v % 2 == 0 and all(gcd(b[0]-a[0], b[1]-a[1]) % 2 == 0 for a, b in edges)
    return v, e1, v % 2 == 0


def check_planar():
    grid = list(product((-1, 0, 1), repeat=2))
    hulls = sorted({planar_hull([grid[i] for i in range(9) if mask >> i & 1])
                    for mask in range(1, 1 << 9)})
    info = {}
    for p in hulls:
        info[p] = polygon_info(p)
        v, e1, e2 = info[p]
        require((ambient_volume(p), even_faces(p, 1), even_faces(p, 2)) == (v, e1, e2),
                f'planar geometry disagreement: {p}')
    count('planar input subsets', 511)
    count('distinct planar hulls', len(hulls))
    for i, p in enumerate(hulls):
        for q in hulls[i:]:
            s = planar_hull([tuple(a + b for a, b in zip(x, y)) for x in p for y in q])
            h = planar_hull(p + q)
            for z in (s, h):
                if z not in info:
                    info[z] = polygon_info(z)
            vp, ep1, ep2 = info[p]
            vq, eq1, eq2 = info[q]
            vs, es1, es2 = info[s]
            vh, _, eh2 = info[h]
            require((vs - vp - vq) % 2 == 0, f'2D ambient parity: {p}, {q}, volumes {vp},{vq},{vs}')
            count('2D ambient parity pairs')
            if ep1 and eq1:
                require(es1, f'2D Minkowski E1: {p}, {q}')
                require(eh2, f'2D hull E2: {p}, {q}, volume {vh}')
                count('2D E1 sum and hull implications')
            if ep2 and eq2:
                require(es2, f'2D Minkowski E2: {p}, {q}')
                # E4 in dimension two is vacuous; count separately.
                count('2D E2 sum implications')


def transform(points, rng):
    d = len(points[0])
    points = [list(p) for p in points]
    # Elementary integer shears, swaps, and translations preserve lattices.
    for _ in range(3):
        i, j = rng.sample(range(d), 2)
        c = rng.choice((-1, 1))
        for p in points:
            p[i] += c * p[j]
    shift = [rng.randrange(-1, 2) for _ in range(d)]
    return canonical(tuple(a + b for a, b in zip(p, shift)) for p in points)


def check_four_dimensional():
    rng = Random(103064)
    unit = canonical([(0,) * 4] + [tuple(int(i == j) for i in range(4)) for j in range(4)])
    require(volume(unit) == 1, f'4D unit simplex volume: {volume(unit)}')
    unit2 = canonical([(0, 0), (1, 0), (0, 1)])
    require(volume(unit2) == 1, '2D unit simplex volume')
    # Independent known-volume anchors: cubes and nonsaturated segments.
    require(volume(canonical(product((0, 1), repeat=4))) == 24, '4D cube volume')
    require(volume(canonical([(0, 0, 0, 0), (2, 4, 6, 8)])) == 2, 'segment saturation')
    count('exact volume anchors', 4)
    pairs = []
    for trial in range(12):
        a = rng.randrange(1, 5)
        b = rng.randrange(1, 5)
        p = transform(list(unit)[:a + 1], rng)
        q = transform(list(unit)[-b - 1:], rng)
        pairs.append((p, q))
        # Dilation by two makes every positive-dimensional face even.
        pairs.append((canonical(tuple(2*v for v in x) for x in p),
                      canonical(tuple(2*v for v in x) for x in q)))
    for _ in range(4):
        p = canonical(tuple(rng.randrange(-1, 2) for _ in range(4)) for _ in range(5))
        q = canonical(tuple(rng.randrange(-1, 2) for _ in range(4)) for _ in range(5))
        pairs.append((p, q))
        pairs.append((canonical(tuple(2*v for v in x) for x in p),
                      canonical(tuple(2*v for v in x) for x in q)))
    doubled = canonical(tuple(2*v for v in x) for x in unit)
    pairs.extend(((unit, unit), (doubled, unit), (doubled, doubled)))
    # Segment pairs also satisfy E2 without dilation, testing lower dimensions.
    for p, q in pairs:
        s = canonical(tuple(a+b for a, b in zip(x, y)) for x in p for y in q)
        h = canonical(p + q)
        vp, vq, vs = map(ambient_volume, (p, q, s))
        require((vs - vp - vq) % 2 == 0,
                f'4D ambient parity P={p}, Q={q}, volumes={vp},{vq},{vs}')
        count('4D ambient parity pairs')
        if len(projection(s)) == 4:
            count('4D full-dimensional sums')
        for r in (1, 2, 4):
            if even_faces(p, r) and even_faces(q, r):
                require(even_faces(s, r), f'4D Minkowski E{r}: P={p}, Q={q}')
                require(even_faces(h, 2*r), f'4D hull E{2*r}: P={p}, Q={q}')
                count(f'4D E{r} sum and hull implications')
                if len(projection(h)) >= 2*r:
                    count(f'4D nonvacuous hull E{2*r} implications')
        for z in (p, q, s, h):
            count('4D face instances', len(faces(z)))
        count('4D polytope pairs')


def check_mutations():
    for variant, name, net in mutation_witnesses():
        x, used = refute(net)
        require(x is not None and rational_trace(net, x)[-1][0] != max(x),
                f'{variant}: baseline witness failed')
        bad, calls = refute(net, variant)
        require(bad is None, f'{variant}: mutation was not caught by {name}, returned {bad}')
        # Supply an explicit disagreement even at the mutation's own scale.
        if variant == 'scale-one':
            extra = (2, 2, 2)
        elif variant == 'no-constants':
            extra = (1, 1, 1)
        else:
            extra = (-1, 0, 0)
        value = rational_trace(net, extra)[-1][0]
        require(value != max(extra), f'{variant}: no actual disagreement at {extra}')
        print(f'CAUGHT {variant}: {name}; mutant exhausted {calls} probes without a witness; '
              f'N{extra}={value}, M={max(extra)}; baseline returned {x} in {used} evaluations')
        count('mutations caught')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mutate', action='store_true')
    args = parser.parse_args()
    check_networks()
    check_cones()
    check_limitation()
    check_planar()
    check_four_dimensional()
    print('Independent exact checks completed:')
    for key, value in sorted(COUNTS.items()):
        print(f'  {key}: {value}')
    if args.mutate:
        check_mutations()
        require(COUNTS.get('mutations caught') == 3, 'not every mutation was caught')
        print('MUTATION FAILURE: all 3 deliberately incorrect refuters were caught.')
        return 1
    print('PASS (integer and Fraction decisions only)')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
