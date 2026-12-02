"""Exact finite checks for PROOF.md (no external dependencies)."""
from fractions import Fraction
from itertools import combinations, permutations


def basis(n):
    return [tuple(int(i == j) for j in range(n)) for i in range(n)]


def add(a, b):
    return tuple(x + y for x, y in zip(a, b, strict=True))


def neg(a):
    return tuple(-x for x in a)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b, strict=True))


def conj(a):
    return (a[0], *neg(a[1:]))


def mul(a, b):
    s, x, y, z = a
    t, u, v, w = b
    return (s*t-x*u-y*v-z*w, s*u+x*t+y*w-z*v,
            s*v+y*t+z*u-x*w, s*w+z*t+x*v-y*u)


def octmul(left, right):
    x, z = left[:4], left[4:]
    a, b = right[:4], right[4:]
    return add(mul(x, a), neg(mul(conj(b), z))) + add(mul(b, x), mul(z, conj(a)))


def rank(rows):
    pivots = {}
    for row in rows:
        v = list(map(Fraction, row))
        for i in range(len(v)):
            if v[i]:
                if i not in pivots:
                    pivots[i] = [t / v[i] for t in v]
                    break
                c = v[i]
                v = [a - c*b for a, b in zip(v, pivots[i], strict=True)]
    return len(pivots)


E = basis(8)
H = basis(4)
Z = (0,)*4


def multiplication_identities():
    for a in H:
        for b in H:
            assert conj(mul(a, b)) == mul(conj(b), conj(a))
            assert mul(a, b)[0] == mul(b, a)[0]
            for c in H:
                assert mul(mul(a, b), c) == mul(a, mul(b, c))
    table = [[octmul(a, b) for b in E] for a in E]
    # L represented by columns, then by rows. Check both polarizations.
    for matrices in (table, [list(zip(*cols)) for cols in table]):
        for i, A in enumerate(matrices):
            for j, B in enumerate(matrices):
                for k in range(8):
                    for l in range(8):
                        assert dot(A[k], B[l]) + dot(B[k], A[l]) == 2*(i == j)*(k == l)
    return table


def lower_bound():
    one, i, j, k = H
    inputs = (one+Z, neg(j)+neg(i), Z+one)
    expected = [[one+Z, neg(j)+neg(i), Z+one],
                [i+Z, neg(k)+one, Z+i],
                [j+Z, one+neg(k), Z+j]]
    for r, x in enumerate(E[:3]):
        for s, y in enumerate(inputs):
            v = octmul(x, y)
            assert v == expected[r][s]
            decoded = (v[0]+v[7], -v[3], v[6])
            assert decoded == tuple(int(r == s == t) for t in range(3))
    # Search the family x_1 y_2 + x_2 y_3 + x_3 y_1 = 0.
    # The diagonal must add three dimensions modulo the off-diagonal span.
    found = 0
    for u in E:
        for w in E:
            v = neg(add(octmul(E[1], w), octmul(E[2], u)))
            ys = u, v, w
            off = [octmul(E[r], ys[s]) for r in range(3) for s in range(3) if r != s]
            diag = [octmul(x, y) for x, y in zip(E[:3], ys, strict=True)]
            ok = rank(off+diag) - rank(off) == 3
            if u == inputs[0] and w == inputs[2]:
                assert v == inputs[1] and ok
            found += ok
    print(f'Three-product witness verified; {found}/{len(E)**2} structured candidates work.')


def coordinate_fours(table):
    # Each product is a signed unit column. An arbitrary decoder exists iff
    # the four diagonal axes are distinct and none occurs off the diagonal.
    axes = []
    for row in table:
        assert all(dot(v, v) == 1 for v in row)
        axes.append([next(j for j, t in enumerate(v) if t) for v in row])
    tested = 0
    for xs in combinations(range(8), 4):  # simultaneous reordering is immaterial
        for ys in permutations(range(8), 4):
            tested += 1
            diag = {axes[x][y] for x, y in zip(xs, ys, strict=True)}
            if len(diag) == 4:
                assert any(axes[x][y] in diag for r, x in enumerate(xs)
                           for s, y in enumerate(ys) if r != s)
    print(f'No coordinate four-product restriction in {tested} matchings.')


def graph_cases():
    # Standard row basis, orientation-preserving graph. Parameterize each
    # row image by first output v; stack the differences from row zero.
    eqs, products = [], []
    for x in H:
        for a in H:
            u, v = mul(x, a), mul(a, x)
            products.append(u+v)
            assert u[0] == v[0]
        diff = [add(mul(mul(conj(x), v), x), neg(v)) for v in H]
        eqs.extend(zip(*diff))
    assert rank(products) == 7 and 4-rank(eqs) == 1
    # Orientation-reversing graph: after conjugating second output the two
    # outputs on a pure imaginary row are negatives of each other.
    for x in H[1:]:
        images = []
        for a in H:
            u, v = mul(x, a), conj(mul(conj(a), x))
            assert add(u, v) == Z
            images.append(u)  # (u-v)/2
        assert rank(images) == 4
    print('Quaternion graph dimensions and imaginary row images verified.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled.')
    table = multiplication_identities()
    print('Quaternion identities and polarized octonion norm identities verified.')
    lower_bound()
    coordinate_fours(table)
    graph_cases()
