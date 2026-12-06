"""Exact checks for PROOF.md. Run from the project directory with Python 3.12."""
from fractions import Fraction as F
from itertools import permutations, product


def stationary(P):
    """Solve n-1 stationarity equations and normalization by elimination."""
    n = len(P)
    S = range(n)
    a = [[P[i][j] - (i == j) for i in S] + [F(0)] for j in range(n-1)]
    a.append([F(1)] * (n+1))
    for j in S:
        k = next(k for k in range(j, n) if a[k][j])
        a[j], a[k] = a[k], a[j]
        a[j] = [v/a[j][j] for v in a[j]]
        for i in S:
            if i != j:
                a[i] = [v-a[i][j]*w for v, w in zip(a[i], a[j])]
    d = tuple(row[-1] for row in a)
    assert sum(d) == 1 and min(d) > 0
    assert all(sum(d[i]*P[i][j] for i in S) == d[j] for j in S)
    return d


def ratios(P):
    assert all(sum(row) == 1 and min(row) >= 0 for row in P)
    E = {(i, j) for i, row in enumerate(P) for j, p in enumerate(row) if p}
    assert E == {(j, i) for i, j in E}
    return {(i, j): P[i][j]/P[j][i] for i, j in E}


def cycle_bound(n, rho):
    D = F(1)
    for k in range(1, n+1):
        for path in permutations(range(n), k):
            if path[0] != min(path):  # cyclic shifts have the same product
                continue
            z = F(1)
            for e in zip(path, path[1:] + path[:1]):
                z *= rho.get(e, 0)
            D = max(D, z)
    return D


def witness():
    def eighths(rows):
        return tuple(tuple(F(v, 8) for v in row) for row in rows)
    B = eighths([(2, 4, 2), (2, 2, 4), (4, 2, 2)])
    P = eighths([(4, 2, 2), (1, 3, 4), (4, 2, 2)])
    S = range(3)
    E = set(product(S, repeat=2))
    rho, br = ratios(P), ratios(B)
    assert rho.keys() == br.keys() == E and rho == br
    for i in S:
        assert rho[i, i] == 1 and rho[i, (i+1) % 3] == 2
        assert rho[i, (i-1) % 3] == F(1, 2)
    assert cycle_bound(3, br) == cycle_bound(3, rho) == 8
    assert all(sum(col) == 1 for col in zip(*B))
    d = stationary(B)
    assert d == (F(1, 3),)*3
    c = max(br[e]/rho[e] for e in E)  # E includes both directions
    x = (9, 8, 8)
    assert sum(v*v for v in x) == 209
    assert sum(x[i]*P[i][j]*x[j] for i, j in E) == F(419, 2)
    gamma = F(418, 419)
    assert 0 < gamma < 2/(1+c) == c == 1
    pi = {(i, j): d[i]*P[i][j] for i, j in E}
    assert sum(pi.values()) == 1
    assert all(sum(pi[i, j]*B[i][k]*P[k][l] for i, j in E) == pi[k, l]
               for k, l in E)
    A = sum(pi[i, j]*x[i]*(gamma*x[j]-x[i]) for i, j in E)
    b = sum(pi[i, j]*x[i] for i, j in E)
    assert A == 0 and b == F(25, 3)
    print(f'Three-state witness: c={c}, gamma={gamma}, A={A}, b={b}; no projected root.')


def grid(n):
    S = range(n)
    rows = [tuple(F(v, 4) for v in row) for row in product(range(1, 5), repeat=n)
            if sum(row) == 4]
    kernels = [(P, ratios(P)) for P in product(rows, repeat=n)]
    features = [x for x in product(range(-1, 3), repeat=n) if any(x)]
    for B, br in kernels:
        d = stationary(B)
        D = cycle_bound(n, br)
        flow = {(i, j): d[i]*B[i][j]/(d[j]*B[j][i]) for i, j in br}
        assert 1 <= max(flow.values()) <= D
        if n <= 2 or D == 1:
            assert all(v == 1 for v in flow.values())
        norms = [sum(d[i]*x[i]**2 for i in S) for x in features]
        for P, rho in kernels:
            L = D*max(br[e]/rho[e] for e in br)
            assert all(1/L <= flow[e]*rho[e]/br[e] <= L for e in br)
            M = {(i, j): d[i]*P[i][j] for i, j in br}
            for x, norm in zip(features, norms):
                form = sum(v*x[i]*x[j] for (i, j), v in M.items())
                # The proof actually bounds the absolute value by the same s.
                assert 4*L*form**2 <= (1+L)**2*norm**2
    print(f'n={n}: all {len(kernels)**2} ordered positive quarter-grid kernel pairs, '
          f'{len(features)} nonzero features per pair passed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable exact checks')
    witness()
    for size in (1, 2, 3):
        grid(size)
