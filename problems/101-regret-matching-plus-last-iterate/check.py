"""Exact small-instance tests for PROOF.md (no external packages)."""
from fractions import Fraction as Q
from itertools import product

if not __debug__:
    raise RuntimeError('assertions must be enabled')


def sub(x, y):
    return tuple(a-b for a, b in zip(x, y, strict=True))


def axpy(w, eta, f):
    return tuple(a-eta*b for a, b in zip(w, f, strict=True))


def dot(x, y):
    return sum(a*b for a, b in zip(x, y, strict=True))


def clamp(x, lo, hi):
    return max(lo, min(hi, x))


def prob(x):
    return x, 1-x


def strat(w):
    return prob(w[0]/sum(w[:2])) + prob(w[2]/sum(w[2:]))


def project_block(v):
    # Project first on the orthant. If infeasible, the mass constraint binds.
    pos = tuple(max(Q(0), i) for i in v)
    if sum(pos) < 1:
        pos = prob(clamp((1+v[0]-v[1])/2, Q(0), Q(1)))
    # Verify the projection inequality on the two simplex vertices and
    # the recession rays: their convex hull plus orthant is the whole block.
    n = sub(v, pos)
    assert min(pos) >= 0 and sum(pos) >= 1 and max(n) <= 0
    assert max(n) <= dot(n, pos)
    return pos


def project(v):
    return project_block(v[:2]) + project_block(v[2:])


def costs(A, s):
    x, x1, y, y1 = s
    a, b, c, d = A
    return (a*y+b*y1, c*y+d*y1), (a*x+c*x1, b*x+d*x1)


def gap(A, s):
    row, col = costs(A, s)
    return max(col)-min(row)


def operator(A, w):
    s = strat(w)
    row, col = costs(A, s)
    v = dot(s[:2], row)
    assert v == dot(s[2:], col)
    return (row[0]-v, row[1]-v, v-col[0], v-col[1])


def cuts(at0, at1):
    out = [Q(0), Q(1)]
    if at0*at1 < 0:
        out.append(Q(at0, at0-at1))
    return out


def geometry(A):
    a, b, c, d = A
    # Coordinates are probabilities of the first action. Active regions
    # are rectangles split by a tie between the columns / between the rows.
    vertices = list(product(cuts(c-d, a-b), cuts(b-d, a-c)))
    gaps = [gap(A, prob(x)+prob(y)) for x, y in vertices]
    assert min(gaps) == 0
    good = [v for v, g in zip(vertices, gaps) if g == 0]
    bounds = [(min(coords), max(coords)) for coords in zip(*good)]
    for x, y in product(*bounds):
        assert gap(A, prob(x)+prob(y)) == 0
    return bounds, min((g for g in gaps if g > 0), default=None)


def exercise(A):
    bounds, delta = geometry(A)
    D = 2
    B = 4*D
    M = max(1, *map(abs, A))
    L = 8*D**2*M
    eta = Q(1, 8*B*L)
    assert L**2 >= 6*(D**2*M)**2
    assert L**2 >= 36*D**3*M**2 and (8*eta*L)**2*B <= 1
    if delta is not None:
        K = 32*B**2/(delta**2*eta**2) + Q(B, 2)
        q = 1-1/(4*K)
        assert K >= 2 and 0 < q < 1

    def nearest(s):
        return prob(clamp(s[0], *bounds[0])) + prob(clamp(s[2], *bounds[1]))

    def norm2(v, r=1, s=1):
        return dot(v[:2], v[:2])/r + dot(v[2:], v[2:])/s

    grid = (Q(0), Q(1, 2), Q(1))
    steps = 0
    for x, y, predictive in product(grid, grid, [False, True]):
        w = u = prob(x)+prob(y)
        start_eq = nearest(w)
        for t in range(3):
            fu = operator(A, u)
            fw = operator(A, w)
            h = project(axpy(w, eta, fu))
            fh = operator(A, h)
            wp = project(axpy(w, eta, fh))
            up = h if predictive else wp
            sw, sh = strat(w), strat(h)
            gw, gh = gap(A, sw), gap(A, sh)
            for v, v1, f, f1 in [(h, u, fh, fu), (w, u, fw, fu),
                                  (w, h, fw, fh)]:
                assert norm2(sub(f, f1)) <= L**2*norm2(sub(v, v1))
                assert norm2(sub(strat(v), strat(v1))) <= 4*D*norm2(sub(v, v1))
            assert (gw-gh)**2 <= L**2*norm2(sub(w, h))
            assert all(-f <= (hi-wi)/eta for f, hi, wi in zip(fu, h, w))
            assert gw == -min(fw[:2])-min(fw[2:])
            assert norm2(sub(w, start_eq)) + norm2(sub(w, u))/2 <= 4
            assert norm2(w) <= 16
            R, S = sum(w[:2]), sum(w[2:])
            assert 1 <= R <= B and 1 <= S <= B
            eq = nearest(sw)
            dist2 = norm2(sub(sw, eq))
            assert gap(A, eq) == 0
            if delta is None:
                assert gw == gh == dist2 == 0 and w == h == wp
            else:
                assert dist2*delta**2 <= 4*gw**2  # (2)
                assert gw**2 <= 4*L**2*B*q**t      # (1)
                assert gh**2 <= 36*L**2*B*q**t
                assert 2*(norm2(sub(w, h))+norm2(sub(h, wp))) <= 32*B*q**t
            matched = tuple(R*i for i in eq[:2])+tuple(S*i for i in eq[2:])
            trial = norm2(sub(w, matched), R, S) + norm2(sub(w, u), R, S)/2
            assert norm2(sub(w, matched), R, S) <= B*dist2
            for r, s, star in [(1, 1, start_eq), (B, 1, eq), (1, B, eq),
                               (R, S, eq)]:
                p = tuple(r*i for i in star[:2])+tuple(s*i for i in star[2:])
                v = sub(h, p)
                minty = dot(fh[:2], v[:2])/r + dot(fh[2:], v[2:])/s
                row_star, col_star = costs(A, star)
                assert minty == dot(sh[:2], row_star)-dot(sh[2:], col_star)
                assert minty >= 0                       # (3)
                a2, b2, c2 = (norm2(d, r, s) for d in
                              (sub(h, w), sub(wp, h), sub(w, u)))
                before = norm2(sub(w, p), r, s)+c2/2
                after = norm2(sub(wp, p), r, s)+norm2(sub(wp, up), r, s)/2
                assert after+(a2+b2+c2)/4 <= before     # (4)
                assert gw**2*eta**2 <= 8*B*(a2+c2)     # (5)
                assert gw**2 <= L**2*B*before and gh**2 <= 9*L**2*B*before
                if delta is not None:
                    assert trial <= 4*B*gw**2/delta**2+B*c2/2
                    assert trial <= K*(a2+c2)
            w, u = wp, up
            steps += 1
    return steps


def main():
    # Exact scalar certificates for the uniform descent and output constants.
    tau = Q(1, 8)
    assert min(1-tau, 1-2*tau-Q(1, 2), Q(1, 2)-tau) == Q(1, 4)
    assert (1+2)**2*4 == 36 and 4*8 == 32 and 32*2**2 == 128
    games = [*product((-1, 0, 1), repeat=4), (3, 0, -2, 2)]
    steps = sum(exercise(A) for A in games)
    print(f'OK: {len(games)} games, both methods, 9 starts, 3 steps: '
          f'{steps} exact updates; geometry, projections, descent and rates passed.')


if __name__ == '__main__':
    main()
