"""Exact certificate for the seven switches in PROOF.md (no dependencies)."""
from fractions import Fraction as F
from itertools import product

A = ((-4, -7, 2), (2, -4, -7), (-7, 2, -4),
     (-1, F(-11, 2), F(-97, 64)))
B = ((2, -7, -4), (-4, 2, -7), (-7, -4, 2),
     (-1, F(-5, 2), F(-11, 2)))
cycle = ((0, 0), (3, 0), (1, 0), (1, 1), (2, 1), (2, 2), (0, 2))
v = (0, -6, -3, F(-9, 4), -2, -5, -2)
durations = (F(3, 4), F(1, 2), F(7, 4), 4, 8, 16, 32)


def velocity(p):
    i, j = p
    return tuple(a[j] for a in A) + B[i]


def step(w, u, t):
    return tuple(x + y*t for x, y in zip(w, u))


def maxima(w):
    return {(i, j) for i, j in product(range(4), range(3))
            if w[i] == max(w[:4]) and w[4+j] == max(w[4:])}


def candidates(w, p):
    u = velocity(p)
    for group, old in ((range(4), p[0]), (range(4, 7), 4+p[1])):
        for new in group:
            if u[new] > u[old]:
                yield F(w[old]-w[new], u[new]-u[old])


def arc(w, p, q):
    u = velocity(p)
    if p[0] != q[0]:
        assert p[1] == q[1]
        a, b = p[0], q[0]
    else:
        a, b = 4+p[1], 4+q[1]
    assert u[b] > u[a]
    return step(w, u, F(w[a]-w[b], u[b]-u[a]))


edges = list(zip(cycle, cycle[1:]+cycle[:1]))


def lap(w):
    for p, q in edges:
        w = arc(w, p, q)
    return w


def margins(w):
    """Linear forms defining validity of one lap on the incoming tie plane."""
    for k, (p, q) in enumerate(edges):
        u = velocity(p)
        a, b = (p[0], q[0]) if p[0] != q[0] else (4+p[1], 4+q[1])
        t = F(w[a]-w[b], u[b]-u[a])
        yield t
        end = step(w, u, t)
        for z, other in ((w, cycle[k-1]), (end, q)):
            for j in range(4):
                if j not in (p[0], other[0]):
                    yield z[p[0]] - z[j]
            for j in range(3):
                if j not in (p[1], other[1]):
                    yield z[4+p[1]] - z[4+j]
        w = end


def check():
    if not __debug__:
        raise RuntimeError('run without -O: verification uses assertions')
    w = v
    assert len(set(cycle)) == len(cycle) and cycle[:3] == ((0, 0), (3, 0), (1, 0))
    table = ['-3 -9/2 -33/4 -3 -1/2 -41/4 -5',
             '-5 -7/2 -47/4 -7/2 -1 -23/2 -31/4',
             '-12 0 -24 -21/4 -8 -8 -20',
             '-40 -16 -16 -109/4 -24 0 -48',
             '-96 -48 0 -285/4 -80 -32 -32',
             '-64 -160 -64 -191/2 -192 -96 0',
             '0 -384 -192 -144 -128 -320 -128']
    for k, ((p, q), t) in enumerate(zip(edges, durations, strict=True)):
        assert maxima(w) == {cycle[k-1], p}
        assert min(candidates(w, p)) == t > 0
        assert maxima(step(w, velocity(p), F(t, 2))) == {p}
        end = arc(w, p, q)
        assert end == step(w, velocity(p), t) and maxima(end) == {p, q}
        assert end == tuple(map(F, table[k].split()))
        assert sum(w[:3]) <= -9 and sum(velocity(p)[:3]) == -9
        assert cycle[k-1] != q
        print('segment', p, 'duration', t)
        w = end
    assert w == tuple(64*x for x in v)
    # Compute det(k I - M) at eight arguments by exact elimination.
    cols = [lap(tuple(int(i == j) for i in range(7))) for j in range(7)]
    for k in range(8):
        m = [[F(k*(i == j) - cols[j][i]) for j in range(7)] for i in range(7)]
        d = 1
        for j in range(7):
            pivot = next((i for i in range(j, 7) if m[i][j]), None)
            if pivot is None:
                d = 0
                break
            if pivot != j:
                d = -d
                m[j], m[pivot] = m[pivot], m[j]
            d *= m[j][j]
            for i in range(j+1, 7):
                f = m[i][j]/m[j][j]
                m[i] = [a-f*b for a, b in zip(m[i], m[j])]
        assert d == k*(k-1)**3*(k-64)*(k*k-F(9*k, 64)+F(1, 64))
        assert d == (0, 0, F(-7409, 16), F(-50325, 4), F(-400545, 4),
                     -459020, F(-24479625, 16), F(-16558101, 4))[k]
    assert (1+F(1,64))**3*(1+F(9,64**2)+F(1,64**3))-1 < F(1,2)
    assert F(1,2)-F(12,64) > F(1,4)
    base = tuple(margins(v))
    assert min(base) > 0
    # All corners of a six-dimensional section box; signs for tied columns agree.
    count = 0
    for signs in product((-1, 1), repeat=6):
        x = tuple(z+F(s,4096) for z, s in zip(v, signs+(signs[4],)))
        assert all(2*a > b for a,b in zip(margins(x), base, strict=True))
        for _ in range(6):
            nxt = tuple(F(z,64) for z in lap(x))
            d = tuple(t-s for t,s in zip(nxt,x))
            assert all(64*abs(a) < b for a,b in zip(margins(d), base, strict=True))
            x = nxt
        count += 1
    assert count == 64
    print('Verified all next-switch candidates, return factor 64, characteristic polynomial,')
    print('and stability inequalities at all 64 section-box corners. PASS')


if __name__ == '__main__':
    check()
