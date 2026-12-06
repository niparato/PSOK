"""Independent exact audit of PROOF.md, using paper.txt (2), (7)--(23), (50).

No solver-checker imports. Stationary probabilities are computed by summing
rooted directed spanning trees, not by solving stationarity equations. The
quadratic bound is checked for ALL real features by rational PSD tests.
"""
from fractions import Fraction
from itertools import combinations, product
from math import isqrt

F = Fraction


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def mm(a, b):
    return tuple(tuple(sum(x * y for x, y in zip(row, col))
                       for col in zip(*b)) for row in a)


def power(a, exponent):
    out = tuple(tuple(F(i == j) for j in range(len(a)))
                for i in range(len(a)))
    for _ in range(exponent):
        out = mm(out, a)
    return out


def determinant(a):
    a = [list(row) for row in a]
    result = F(1)
    for col in range(len(a)):
        pivot = next((r for r in range(col, len(a)) if a[r][col]), None)
        if pivot is None:
            return F(0)
        if pivot != col:
            a[col], a[pivot] = a[pivot], a[col]
            result = -result
        value = a[col][col]
        result *= value
        for r in range(col + 1, len(a)):
            multiplier = a[r][col] / value
            for k in range(col + 1, len(a)):
                a[r][k] -= multiplier * a[col][k]
    return result


def psd(a):
    # A real symmetric matrix is PSD iff every principal minor is nonnegative.
    n = len(a)
    require(all(a[i][j] == a[j][i] for i in range(n) for j in range(n)),
            'PSD input must be symmetric')
    return all(determinant([[a[i][j] for j in subset] for i in subset]) >= 0
               for size in range(1, n + 1)
               for subset in combinations(range(n), size))


def stationary_by_trees(p):
    n = len(p)
    masses = []
    for root in range(n):
        others = [i for i in range(n) if i != root]
        mass = F(0)
        choices = [[j for j in range(n) if j != i and p[i][j]] for i in others]
        for targets in product(*choices):
            successor = dict(zip(others, targets))
            weight = F(1)
            for start in others:
                seen = set()
                vertex = start
                while vertex != root and vertex not in seen:
                    seen.add(vertex)
                    vertex = successor[vertex]
                if vertex != root:
                    break
                weight *= p[start][successor[start]]
            else:
                mass += weight
        masses.append(mass)
    total = sum(masses)
    require(total > 0, 'no spanning tree')
    d = tuple(v / total for v in masses)
    require(min(d) > 0 and sum(d) == 1, 'stationary positivity/normalization')
    require(all(sum(d[i] * p[i][j] for i in range(n)) == d[j]
                for j in range(n)), 'stationary identity')
    return d


def validate_kernel(p):
    n = len(p)
    require(all(len(row) == n and min(row) >= 0 and sum(row) == 1 for row in p),
            'row-stochastic kernel')
    edges = {(i, j) for i in range(n) for j in range(n) if p[i][j] > 0}
    require(all((j, i) in edges for i, j in edges), 'reverse edge absent')
    reached = {0}
    while True:
        expanded = reached | {j for i, j in edges if i in reached}
        if expanded == reached:
            break
        reached = expanded
    require(len(reached) == n, 'kernel is reducible')
    # Exact primitivity test. The finite irreducible aperiodic bound is
    # (n-1)^2+1; this also handles sparse supports, not only positive kernels.
    q = power(p, max(1, (n - 1) ** 2 + 1))
    require(all(v > 0 for row in q for v in row), 'kernel is periodic')
    return edges


def cycle_products(p):
    # Enumerate rooted simple paths by DFS; repetitions of a cycle are harmless.
    n = len(p)
    values = [F(1)]
    for start in range(n):
        def visit(path, value):
            last = path[-1]
            if p[last][start]:
                values.append(value * p[last][start] / p[start][last])
            for nxt in range(n):
                if nxt not in path and p[last][nxt]:
                    visit(path + [nxt], value * p[last][nxt] / p[nxt][last])
        visit([start], F(1))
    return values


def form(p, d, x):
    return sum(d[i] * x[i] * p[i][j] * x[j]
               for i in range(len(p)) for j in range(len(p)))


def audit_pair(p, behavior, feature_grid=False):
    edges = validate_kernel(p)
    require(edges == validate_kernel(behavior), 'paper (8): support mismatch')
    n = len(p)
    d = stationary_by_trees(behavior)
    D = max(cycle_products(behavior))
    c = max([F(1)] + [(behavior[i][j] / behavior[j][i]) /
                     (p[i][j] / p[j][i]) for i, j in edges])
    L = c * D
    for i, j in edges:
        flow_ratio = d[i] * behavior[i][j] / (d[j] * behavior[j][i])
        require(1 / D <= flow_ratio <= D, 'stationary-flow cycle bound')
        mass_ratio = d[i] * p[i][j] / (d[j] * p[j][i])
        require(1 / L <= mass_ratio <= L, 'target opposed-mass bound')
        require((mass_ratio + 1) ** 2 * L <= (L + 1) ** 2 * mass_ratio,
                'edge symmetrization bound')
    if n <= 2:
        require(D == 1, 'one/two-state minimality')
    if D == 1:
        require(all(d[i] * behavior[i][j] == d[j] * behavior[j][i]
                    for i, j in edges), 'D=1 detailed balance')
        require(4 * c >= 4, 'corrected bound improves paper bound')
    h = tuple(tuple((d[i] * p[i][j] + d[j] * p[j][i]) / 2
                    for j in range(n)) for i in range(n))
    s_squared = (L + 1) ** 2 / (4 * L)
    # H symmetric: H Q^-1 H <= s^2 Q is equivalent to all eigenvalues
    # of Q^-1/2 H Q^-1/2 lying in [-s,s]. No square root is evaluated.
    certificate = tuple(tuple((s_squared * d[i] if i == j else 0) -
                              sum(h[i][k] * h[k][j] / d[k] for k in range(n))
                              for j in range(n)) for i in range(n))
    require(psd(certificate), 'all-real-feature quadratic bound')
    # Also check strict negativity at a rational discount just below the bound.
    scale = 10000
    root_below = F(isqrt((L.numerator * scale ** 2) // L.denominator), scale)
    gamma = 2 * root_below / (L + 1) * F(9999, 10000)
    require(0 < gamma < 1 and gamma ** 2 < 4 * L / (L + 1) ** 2,
            'strict sufficient discount')
    negative_drift = tuple(tuple((d[i] if i == j else 0) - gamma * h[i][j]
                                for j in range(n)) for i in range(n))
    require(all(determinant([row[:k] for row in negative_drift[:k]]) > 0
                for k in range(1, n + 1)), 'strict negative TD mean form')
    if feature_grid:
        for x in product((-1, 0, 1, 2), repeat=n):
            if not any(x):
                continue
            norm = sum(d[i] * x[i] ** 2 for i in range(n))
            require(4 * L * form(p, d, x) ** 2 <= (L + 1) ** 2 * norm ** 2,
                    'integer feature grid')
    return d, c, D


def witness():
    behavior = tuple(tuple(F(v, 8) for v in row)
                     for row in ((2, 4, 2), (2, 2, 4), (4, 2, 2)))
    p = tuple(tuple(F(v, 8) for v in row)
              for row in ((4, 2, 2), (1, 3, 4), (4, 2, 2)))
    d, c, D = audit_pair(p, behavior, True)
    slowed = [list(row) for row in behavior]
    for i, j in ((0, 1), (1, 0)):
        slowed[i][j] /= 2
        slowed[i][i] += behavior[i][j] / 2
    require(tuple(map(tuple, slowed)) == p, 'only first edge slowed, mass put on diagonals')
    require(d == (F(1, 3),) * 3 and c == 1 and D == 8, 'witness constants')
    for kernel in (p, behavior):
        for i in range(3):
            require(kernel[i][(i + 1) % 3] / kernel[(i + 1) % 3][i] == 2,
                    'clockwise ratio')
        law = stationary_by_trees(kernel)
        require(any(law[i] * kernel[i][j] != law[j] * kernel[j][i]
                    for i in range(3) for j in range(3)), 'nonreversibility')
    require(all(sum(behavior[i][j] for i in range(3)) == 1 for j in range(3)),
            'behavior column sums')
    x = (9, 8, 8)
    reward = (1, 1, 1)
    gamma = F(418, 419)
    require(sum(v * v for v in x) == 209 and form(p, (F(1),) * 3, x) == F(419, 2),
            'unweighted witness products')
    require(0 < gamma < 2 / (1 + c) == 1, 'violates proposed unchanged guarantee')
    states = list(product(range(3), repeat=2))
    transition = tuple(tuple(behavior[i][k] * p[k][l] for k, l in states)
                       for i, j in states)
    require(all(min(row) > 0 and sum(row) == 1 for row in transition),
            'strictly positive pair chain')
    pi = tuple(d[i] * p[i][j] for i, j in states)
    require(sum(pi) == 1 and mm((pi,), transition)[0] == pi, 'pair stationary law')
    gs = tuple(x[i] * (gamma * x[j] - x[i]) for i, j in states)
    hs = tuple(x[i] * reward[i] for i, j in states)
    A = sum(pi[k] * gs[k] for k in range(9))
    b = sum(pi[k] * hs[k] for k in range(9))
    require(A == 0 and b == F(25, 3), 'TD affine means')
    # The projected residual is (A*w+b)*x/(x^T Q x), so it is
    # independent of w here. Check its strictly positive norm squared.
    norm = sum(d[i] * x[i] ** 2 for i in range(3))
    require(b ** 2 / norm == F(625, 627), 'no zero-PBE parameter')
    eta = 3 * min(v for row in behavior for v in row) / 2
    require(eta == F(3, 8), 'witness minorization constant')
    residual = tuple(tuple((v - eta / 3) / (1 - eta) for v in row)
                     for row in behavior)
    require(all(min(row) >= 0 and sum(row) == 1 for row in residual),
            'minorization residual is stochastic')
    for i, j in combinations(range(3), 2):
        require(sum(abs(behavior[i][k] - behavior[j][k]) for k in range(3)) <=
                2 * (1 - eta), 'minorization row contraction')
    for t in range(1, 5):
        bt = power(behavior, t)
        kt = power(transition, t)
        require(all(kt[a][z] == bt[i][k] * p[k][l]
                    for a, (i, j) in enumerate(states)
                    for z, (k, l) in enumerate(states)), 'pair kernel power formula')
    # Finite check of the summation-by-parts identity used in line 32.
    for sequence in (gs, hs, gs + hs):
        partial = [sum(sequence[:k]) for k in range(len(sequence) + 1)]
        N = len(sequence)
        require(sum(F(v, k + 1) for k, v in enumerate(sequence)) ==
                partial[N] / F(N) + sum(partial[k] / F(k * (k + 1))
                                       for k in range(1, N)), 'Abel identity')
    print(f'Witness: c={c}, D={D}, gamma={gamma}, A={A}, b={b}; PBE^2=625/627.')
    print('Pair chain: positivity, stationary law, powers 1..4 and Abel identities passed.')


def compositions(total, count):
    if count == 1:
        if total >= 1:
            yield (total,)
        return
    for first in range(1, total - count + 2):
        for tail in compositions(total - first, count - 1):
            yield (first,) + tail


def positive_grid():
    for n, expected in ((1, 1), (2, 81), (3, 729)):
        rows = [tuple(F(v, 4) for v in row) for row in compositions(4, n)]
        kernels = list(product(rows, repeat=n))
        count = 0
        for p in kernels:
            for behavior in kernels:
                audit_pair(p, behavior, True)
                count += 1
        require(count == expected, 'quarter-grid enumeration count')
        print(f'Positive quarter grid n={n}: {count} ordered pairs, '
              f'{4 ** n - 1} integer features per pair and all-real-feature PSD checks passed.')


def sparse_cases():
    # Additional support tests absent from the solver grid: a path, an unlooped
    # odd cycle, a triangle with a bridge, and a square with one loop.
    graphs = ((3, ((0, 1), (1, 2)), (0,)),
              (3, ((0, 1), (1, 2), (2, 0)), ()),
              (4, ((0, 1), (1, 2), (2, 0), (2, 3)), (3,)),
              (4, ((0, 1), (1, 2), (2, 3), (3, 0)), (0,)))
    count = 0
    for n, undirected, loops in graphs:
        edges = {(i, j) for i, j in undirected} | {(j, i) for i, j in undirected}
        edges |= {(i, i) for i in loops}
        kernels = []
        for seed in range(3):
            weights = [[(1 + ((i + 2) * (j + 3) + seed * (i + 1)) % 5)
                        if (i, j) in edges else 0 for j in range(n)] for i in range(n)]
            kernels.append(tuple(tuple(F(v, sum(row)) for v in row) for row in weights))
        for p in kernels:
            for behavior in kernels:
                audit_pair(p, behavior, True)
                count += 1
    print(f'Sparse supports: {count} ordered pairs on 3/4 states passed (including no loops).')


if __name__ == '__main__':
    witness()
    positive_grid()
    sparse_cases()
    print('PASS: every independent finite check survived; asymptotic arguments require the written review.')
