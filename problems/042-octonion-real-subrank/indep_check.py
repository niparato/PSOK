"""Independent exact review checks for Conjecture 4.15.

Paper: Definition 1.1 and Proposition 5.1.  A restriction is tested by
contracting its three maps, or by independence modulo off-diagonal products.
The algebra is built from oriented Fano lines, not from tools/check.py.
Finite checks are not a substitute for the real-space argument in PROOF.md.
Only the standard library is used; all arithmetic is integer or Fraction.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, permutations


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def unit(n, i):
    return tuple(int(j == i) for j in range(n))


def plus(u, v):
    return tuple(a + b for a, b in zip(u, v, strict=True))


def scale(c, v):
    return tuple(c * a for a in v)


def inner(u, v):
    return sum(a * b for a, b in zip(u, v, strict=True))


def conjugate(v):
    return (v[0],) + tuple(-a for a in v[1:])


# Basis: 1, i, j, k, l, il, jl, kl.  Each oriented line (a,b,c)
# specifies e_a e_b=e_c and its cyclic permutations.  Reversal changes sign.
LINES = ((1, 2, 3), (1, 4, 5), (2, 4, 6), (3, 4, 7),
         (1, 7, 6), (2, 5, 7), (3, 6, 5))
TABLE = {}
for index in range(8):
    TABLE[0, index] = (1, index)
    TABLE[index, 0] = (1, index)
for index in range(1, 8):
    TABLE[index, index] = (-1, 0)
for a, b, c in LINES:
    for i, j, k in ((a, b, c), (b, c, a), (c, a, b)):
        require((i, j) not in TABLE and (j, i) not in TABLE,
                "Fano lines repeat a pair")
        TABLE[i, j] = (1, k)
        TABLE[j, i] = (-1, k)
require(len(TABLE) == 64, "incomplete multiplication table")


def product(u, v):
    n = len(u)
    require(n == len(v) and n in (4, 8), "wrong algebra dimension")
    result = [0] * n
    for i, a in enumerate(u):
        for j, b in enumerate(v):
            sign, k = TABLE[i, j]
            require(k < n, "quaternion summand is not closed")
            result[k] += sign * a * b
    return tuple(result)


def transpose(matrix):
    return [list(row) for row in zip(*matrix, strict=True)]


def matmul(a, b):
    cols = transpose(b)
    return [[inner(row, col) for col in cols] for row in a]


def matrix_sum(a, b):
    return [list(plus(row, other)) for row, other in zip(a, b, strict=True)]


def matrix_scale(c, a):
    return [list(scale(c, row)) for row in a]


def left_matrix(v):
    return transpose([product(v, unit(len(v), i)) for i in range(len(v))])


def reduce_rows(rows, ncols):
    a = [[Fraction(x) for x in row] for row in rows]
    require(all(len(row) == ncols for row in a), "ragged matrix")
    pivots = []
    for col in range(ncols):
        p = next((i for i in range(len(pivots), len(a)) if a[i][col]), None)
        if p is None:
            continue
        r = len(pivots)
        a[r], a[p] = a[p], a[r]
        divisor = a[r][col]
        a[r] = [x / divisor for x in a[r]]
        for i in range(len(a)):
            if i != r and a[i][col]:
                multiplier = a[i][col]
                a[i] = [x - multiplier * y for x, y in zip(a[i], a[r], strict=True)]
        pivots.append(col)
    return a, pivots


def dimension(rows, ncols):
    return len(reduce_rows(rows, ncols)[1])


def nullspace(rows, ncols):
    a, pivots = reduce_rows(rows, ncols)
    result = []
    for free in range(ncols):
        if free in pivots:
            continue
        v = [Fraction(0)] * ncols
        v[free] = Fraction(1)
        for row, pivot in enumerate(pivots):
            v[pivot] = -a[row][free]
        result.append(tuple(v))
    return result


H = [unit(4, i) for i in range(4)]
O = [unit(8, i) for i in range(8)]
ZERO = (0, 0, 0, 0)


def algebra_checks():
    # Identify our Fano convention with the claimed Cayley--Dickson convention.
    for u in O:
        for v in O:
            x, z, a, b = u[:4], u[4:], v[:4], v[4:]
            doubled = plus(product(x, a), scale(-1, product(conjugate(b), z)))
            doubled += plus(product(b, x), product(z, conjugate(a)))
            require(product(u, v) == doubled, "doubling convention mismatch")
    for a in H:
        for b in H:
            require(conjugate(product(a, b)) == product(conjugate(b), conjugate(a)),
                    "quaternion conjugation")
            require(product(a, b)[0] == product(b, a)[0], "real-part symmetry")
            for c in H:
                require(product(product(a, b), c) == product(a, product(b, c)),
                        "quaternion associativity")

    # Full polynomial certificate N(uv)-N(u)N(v)=0, not sampled norms.
    # A monomial is indexed by sorted pairs of u and v variable indices.
    coefficients = defaultdict(int)
    entries = [[] for _ in range(8)]
    for (i, j), (sign, out) in TABLE.items():
        entries[out].append((i, j, sign))
    for terms in entries:
        for i, j, s in terms:
            for k, ell, t in terms:
                key = (tuple(sorted((i, k))), tuple(sorted((j, ell))))
                coefficients[key] += s * t
    for i in range(8):
        for j in range(8):
            coefficients[((i, i), (j, j))] -= 1
    require(not any(coefficients.values()), "norm polynomial has a nonzero coefficient")

    matrices = [left_matrix(v) for v in O]
    identity = [list(v) for v in O]
    for i, a in enumerate(matrices):
        for j, b in enumerate(matrices):
            expected = matrix_scale(2 * int(i == j), identity)
            require(matrix_sum(matmul(transpose(a), b), matmul(transpose(b), a))
                    == expected, "right-input norm polarization")
            require(matrix_sum(matmul(a, transpose(b)), matmul(b, transpose(a)))
                    == expected, "left-input norm polarization")

    # All coefficients of L_u L_v^t L_u = 2<u,v>L_u - |u|^2 L_v.
    # u is quadratic and v linear, so these 36*8 cases are exhaustive.
    for i in range(8):
        for k in range(i, 8):
            for j in range(8):
                lhs = matmul(matmul(matrices[i], transpose(matrices[j])), matrices[k])
                rhs = matrix_scale(2 * int(i == j), matrices[k])
                if i != k:
                    lhs = matrix_sum(lhs, matmul(matmul(matrices[k], transpose(matrices[j])),
                                                matrices[i]))
                    rhs = matrix_sum(rhs, matrix_scale(2 * int(k == j), matrices[i]))
                else:
                    rhs = matrix_sum(rhs, matrix_scale(-1, matrices[j]))
                require(lhs == rhs, "reflection-transport polynomial")
    print("PASS: Fano/doubling tables, quaternion identities, full norm polynomial,")
    print("      both polarized identities and all 288 reflection coefficients.")


def lower_bound_checks():
    xs = O[:3]
    ys = (O[0], plus(scale(-1, O[2]), scale(-1, O[5])), O[4])
    decoder = (plus(O[0], O[7]), scale(-1, O[3]), O[6])
    expected_sparse = ({0: 1}, {2: -1, 5: -1}, {4: 1},
                       {1: 1}, {3: -1, 4: 1}, {5: 1},
                       {2: 1}, {0: 1, 7: -1}, {6: 1})
    products = [product(x, y) for x in xs for y in ys]
    for v, sparse in zip(products, expected_sparse, strict=True):
        require({i: a for i, a in enumerate(v) if a} == sparse, "displayed product table")
    require(dimension(xs, 8) == dimension(ys, 8) == dimension(decoder, 8) == 3,
            "witness map ranks")
    # Direct three-factor tensor contraction as in Definition 1.1.
    for i in range(3):
        for j in range(3):
            for k in range(3):
                value = sum(xs[i][a] * ys[j][b] * sign * decoder[k][out]
                            for (a, b), (sign, out) in TABLE.items())
                require(value == int(i == j == k), "restriction is not I_3")
    off = [products[3 * i + j] for i in range(3) for j in range(3) if i != j]
    require(dimension(off, 8) == 5 and dimension(products, 8) == 8,
            "witness quotient dimensions")
    survivors = 0
    for first in O:
        for third in O:
            second = scale(-1, plus(product(O[1], third), product(O[2], first)))
            right = (first, second, third)
            noise = [product(xs[i], right[j]) for i in range(3) for j in range(3) if i != j]
            diagonal = [product(xs[i], right[i]) for i in range(3)]
            survivors += dimension(noise + diagonal, 8) - dimension(noise, 8) == 3
    require(survivors == 32, "structured search count differs from NOTES.md")
    print("PASS: all nine displayed products and all 27 I_3 coefficients;")
    print(f"      quotient dimensions 5/8; {survivors}/64 structured witnesses.")


def small_case_checks():
    # Calibrate the paper's smaller division-algebra examples by direct
    # restrictions.  The general norm/division-algebra upper bound is an
    # analytic fact, not inferred from these coordinate searches.
    for n, xs, ys, outputs in ((2, (0,), (0,), (0,)),
                               (4, (0, 1), (0, 2), (0, 3))):
        r = len(xs)
        for i in range(r):
            for j in range(r):
                sign, axis = TABLE[xs[i], ys[j]]
                decoded = tuple(sign * int(axis == out) for out in outputs)
                require(decoded == tuple(int(i == j == k) for k in range(r)),
                        "small division-algebra witness")
        target = r + 1
        tested = 0
        for left in combinations(range(n), target):
            for right in permutations(range(n), target):
                killed = {TABLE[left[i], right[j]][1]
                          for i in range(target) for j in range(target) if i != j}
                diagonal = {TABLE[left[i], right[i]][1] for i in range(target)}
                require(len(diagonal - killed) < target,
                        "unexpected small coordinate restriction")
                tested += 1
        require(tested == (2 if n == 2 else 96), "small search coverage")
    print("PASS: direct I_1 / I_2 restrictions for C / H; all 2 / 96 larger")
    print("      coordinate matchings excluded (not an arbitrary-real upper-bound test).")


def coordinate_search():
    # Proposition 5.1 specialized to signed coordinate products: killing all
    # off-diagonal products kills exactly their coordinate axes.  Diagonal
    # classes are independent iff their surviving axes are all distinct.
    tested = successes = 0
    for left in combinations(range(8), 4):
        for right in permutations(range(8), 4):
            killed = set()
            diagonals = []
            for i in range(4):
                for j in range(4):
                    axis = TABLE[left[i], right[j]][1]
                    if i == j:
                        diagonals.append(axis)
                    else:
                        killed.add(axis)
            successes += len(set(diagonals) - killed) == 4
            tested += 1
    require(tested == 117600 and successes == 0, "coordinate four-column search")
    print(f"PASS: {tested} coordinate four-column matchings; {successes} restrictions.")


def graph_checks():
    # Use annihilators of actual row images to compute their intersection.
    images = [[product(x, a) + product(a, x) for a in H] for x in H]
    total = [v for row in images for v in row]
    require(dimension(total, 8) == 7, "first graph total span")
    require(all(v[0] == v[4] for v in total), "first graph hyperplane")
    equations = [v for row in images for v in nullspace(row, 8)]
    common = nullspace(equations, 8)
    require(len(common) == 1 and dimension(common + [O[0][:4] + O[0][:4]], 8) == 1,
            "common row intersection must be the scalar diagonal")
    for row in images:
        require(dimension(row, 8) == 4, "first graph row dimension")

    transformed = []
    for x in H:
        row = []
        for a in H:
            first = product(x, a)
            second = conjugate(product(conjugate(a), x))
            out = scale(Fraction(1, 2), plus(first, second))
            out += scale(Fraction(1, 2), plus(first, scale(-1, second)))
            target = scale(x[0], a) + product((0,) + x[1:], a)
            require(out == target, "second graph change of output coordinates")
            row.append(out)
        transformed.append(row)
    for row in transformed[1:]:
        require(dimension(row, 8) == 4 and all(v[:4] == ZERO for v in row),
                "imaginary row image is not 0+H")

    # Extra exact checks on the graph-coordinate reduction with nontrivial
    # unit quaternions and positive scale, for both orientations.
    p = (Fraction(3, 5), Fraction(4, 5), 0, 0)
    q = (0, Fraction(5, 13), Fraction(12, 13), 0)
    c = Fraction(7, 3)
    for reverse in (False, True):
        for x in H:
            for a in H:
                f = product(product(p, conjugate(a) if reverse else a), q)
                raw_first = product(x, a)
                raw_second = product(scale(c, f), x)
                actual = product(q, raw_first)
                actual += scale(1 / c, product(conjugate(p), raw_second))
                new_x = product(q, x)
                expected = product(new_x, a)
                expected += product(conjugate(a) if reverse else a, new_x)
                require(actual == expected, "graph normalization coordinates")
    print("PASS: graph span 7, common row intersection 1; imaginary images 0+H;")
    print("      all bilinear coefficients of both output changes and graph reductions.")


def main():
    algebra_checks()
    lower_bound_checks()
    small_case_checks()
    coordinate_search()
    graph_checks()
    print("ALL INDEPENDENT EXACT CHECKS PASSED.")
    print("The upper bound over arbitrary real subspaces still requires the reviewed proof;")
    print("the finite searches alone do not establish Q_R(O) <= 3.")


if __name__ == "__main__":
    main()
