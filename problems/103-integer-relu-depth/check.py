"""Exact finite checks for PROOF.md. Run with Python 3.12, without -O."""
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, prod

if not __debug__:
    raise SystemExit('checks require assertions')


def directions(n):
    for s in (1, -1):
        yield (s,) * n
        for i in range(n):
            yield tuple(s * int(i == j) for j in range(n))


def dot(row, v):
    return sum(a*b for a, b in zip(row, v, strict=True))


# A layer is a list of (weight row, bias) pairs. Direct mathematical evaluator,
# independent of denominator clearing and the error estimates.
def direct(net, x, bias=True):
    v = tuple(map(Q, x))
    for j, layer in enumerate(net):
        v = tuple(dot(row, v) + (b if bias else 0) for row, b in layer)
        if j + 1 < len(net):
            v = tuple(max(0, u) for u in v)
    assert len(v) == 1
    return v[0]


def test_probes(net, promised=True):
    n = len(net[0][0][0])
    L = len(net)
    assert n >= 3 and 1 << (L-1) <= n-1
    w = max(n, *(len(layer) for layer in net))
    width = n
    coeff = []
    biases = []
    for layer in net:
        assert layer
        for row, b in layer:
            assert len(row) == width and all(a.denominator == 1 for a in row)
            coeff.extend(map(int, row))
            biases.append(Q(b))
        width = len(layer)
    assert width == 1
    H = max(2, *(abs(a) for a in coeff), *(abs(b.numerator) for b in biases))
    B = (w+1)*H
    T = B**L + 1
    D = prod(b.denominator for b in biases)
    # Sufficient even with this lower proxy for the record length.
    m = max(n, len(coeff) + len(biases), H.bit_length(),
            max(b.denominator.bit_length() for b in biases))
    assert w+1 <= 2**m and H <= 2**m and L <= m
    assert B <= 2**(2*m) and T <= 2**(2*m*m+1)
    assert D <= 2**(m*m) and D*(T-1)*T <= 2**(5*m*m+1)
    S = list(directions(n))
    assert len(set(S)) == len(S) == 2*n+2
    witness = None
    # Do not stop at first witness in regression tests; check *all* evaluations.
    for z in S:
        x = tuple(T*u for u in z)
        v = [D*u for u in x]
        f = list(z)  # bias-free network at z
        bound = D*T
        diff = D
        for j, layer in enumerate(net):
            bound *= B
            diff *= B
            values, fvals = [], []
            for row, b in layer:
                a = b.numerator*(D//b.denominator)
                for c, u in zip(row, v, strict=True):
                    a += int(c)*u
                    assert abs(a) <= bound
                g = dot(row, f)
                if j+1 < L:
                    a, g = max(0, a), max(0, g)
                assert abs(a - D*T*g) <= diff
                values.append(a)
                fvals.append(g)
            v, f = values, fvals
        scaled_error = v[0] - D*max(x)
        if f[0] != max(z):
            assert abs(scaled_error) >= D
        if witness is None and scaled_error:
            witness = x
    if promised:
        assert witness is not None
    if witness is not None:
        assert direct(net, witness) != max(witness)
    return witness


def small_nets():
    # Exhaust ternary affine rows, then single ternary hinges with all ternary
    # output weights and biases from a signed binary choice in both layers.
    count = 0
    bs = (-Q(1, 2), Q(2, 3))
    for row in product((-1, 0, 1), repeat=3):
        for b in bs:
            test_probes([[(row, b)]])
            count += 1
            for c, d in product((-1, 0, 1), bs):
                test_probes([[(row, b)], [([c], d)]])
                count += 1
    # Two direction templates, independent sign choices for their slopes,
    # nonnegative second-layer row and signed readout (convex or concave F).
    for s, t, a, b, c in product((-1, 1), (-1, 1), range(3), range(3), (-1, 1)):
        net = [[([s, -s, 0, s, 0], Q(7, 4)), ([0, t, -t, 0, t], -Q(5, 3))],
               [([a, b], -Q(1, 7))], [([c], Q(3, 2))]]
        test_probes(net)
        count += 1
    return count


def tournament(k):
    # At n=2**k+1, compute the maximum of all but the last coordinate.
    # Each current scalar is represented by its row on the previous layer.
    n = (1 << k) + 1
    rows = [[int(i == j) for j in range(n)] for i in range(n-1)]
    net = []
    for _ in range(k):
        layer = []
        for u, v in zip(rows[::2], rows[1::2], strict=True):
            layer.extend([([a-b for a, b in zip(u, v, strict=True)], 0),
                          (v, 0), ([-b for b in v], 0)])
        net.append(layer)
        rows = [[(1, 1, -1)[j % 3] if j//3 == i else 0
                 for j in range(len(layer))] for i in range(len(layer)//3)]
    net.append([(rows[0], 0)])
    return net


def deep_tests():
    for k in range(1, 6):
        n = (1 << k) + 1
        net = tournament(k)
        misses = []
        for z in directions(n):
            y = direct(net, z)
            assert y == max(z[:-1])
            if y != max(z):
                misses.append(z)
        assert misses == [(0,)*(n-1) + (1,)]
        test_probes(net)
        biased = [[(r, Q((-1)**i * (i+3), i+2)) for i, (r, _) in enumerate(layer)]
                  for layer in net]
        test_probes(biased)


def cone_grid():
    for n in (3, 4, 5):
        for x in product(range(-2, 3), repeat=n):
            for i, xi in enumerate(x):
                if xi != max(x):
                    continue
                t = xi-min(x)
                coeff = [0 if j == i else xi-x[j] for j in range(n)]
                assert min(coeff) >= 0 and tuple(xi-a for a in coeff) == x
                y = [int(j == i)*t - x[j] for j in range(n)]
                assert max(y) == y[i]


def twice_area(pts):
    # Convex hull by two monotone chains; shoelace gives ambient norm. volume.
    pts = sorted(set(pts))
    if len(pts) <= 2:
        return 0

    def chain(seq):
        h = []
        for x, y in seq:
            while len(h) >= 2:
                (a, b), (c, d) = h[-2:]
                if (c-a)*(y-b) > (d-b)*(x-a):
                    break
                h.pop()
            h.append((x, y))
        return h[:-1]
    h = chain(pts) + chain(reversed(pts))
    return abs(sum(x*v-y*u for (x,y), (u,v) in zip(h, h[1:]+h[:1], strict=True)))


def parity_tests():
    for k in range(8):
        r = 1 << k
        assert all(comb(r, a) % 2 == 0 for a in range(1, r))
        for a in range(r):
            for b in range(r-a, r):
                assert comb(a+b, a) % 2 == 0
    square = list(product(range(2), repeat=2))
    shapes = [s for i in range(1, 5) for s in combinations(square, i)]
    assert twice_area(square[:3]) == 1
    for p, q in product(shapes, repeat=2):
        area = twice_area((x+u, y+v) for x, y in p for u, v in q)
        assert (area - twice_area(p) - twice_area(q)) % 2 == 0
        if all((x-u) % 2 == (y-v) % 2 == 0 for s in (p, q)
               for (x, y), (u, v) in combinations(s, 2)):
            assert twice_area(p+q) % 2 == 0
    # E_1 integral segments of even lattice length, arbitrary directions:
    # their hull has even area even for skew placement (in the plane).
    segments = [(p, (p[0]+2*u, p[1]+2*v)) for p in square
                for u, v in product(range(-1, 2), repeat=2)]
    for p, q in product(segments, repeat=2):
        assert twice_area(p+q) % 2 == 0


def limitation():
    eye = [[int(i == j) for j in range(5)] for i in range(5)]
    layer1 = [(r, 0) for r in eye + [[-a for a in r] for r in eye[:2]]]
    layer2 = [([int(i == j) for j in range(7)], 0) for i in range(7)]
    layer2 += [([1,-1,0,0,0,0,0], 0), ([0,0,0,0,0,1,-1], 0)]
    net = [layer1, layer2, [([-3,1,1,1,1,-1,0,4,1], 0)]]
    assert test_probes(net, promised=False) is None
    for z in directions(5):
        assert direct(net, z) == max(z)
    x = (1, 0, 1, 0, 0)
    assert direct(net, x) == 2 and max(x) == 1


if __name__ == '__main__':
    cone_grid()
    parity_tests()
    count = small_nets()
    deep_tests()
    limitation()
    print(f'Passed: cone grids, lattice parity samples, {count} exhaustive small candidates,')
    print('tournaments at depths 1 through 5 with and without biases, and the off-promise probe limitation.')
