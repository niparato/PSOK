"""Exact checks for the public trigger in PROOF.md. Player indices here are 0,1,2."""
from fractions import Fraction as F
from itertools import product

K = 4
states = [(a, b, K-a-b) for a in range(K+1) for b in range(K-a+1)]
inside = [s for s in states if min(s) > 0]


def opponents(s, i):
    return [j for j in range(3) if j != i and s[j]]


def target(s, flag, i):
    js = opponents(s, i)
    if len(js) == 1:
        return js[0]
    if i == 2:
        return max(js, key=lambda j: (s[j], -j))
    return 1-i if flag else 2


def outcomes(s, flag, i, j, trigger=True):
    p = F(1, 2) if 2 not in (i, j) else F(1 if i == 2 else 2, 3)
    for step, prob in [(1, p), (-1, 1-p)]:
        t = list(s)
        t[i] += step
        t[j] -= step
        r = min(t) > 0 and (flag or (trigger and {i, j} == {0, 1}))
        yield (tuple(t), r), prob


def sign(s, n):
    return int(s[n] == K) - int(s[n] == 0)


def next_payment(s, r, n, best):
    """Expected signed payment next round; n may maximize if best=True."""
    active = [i for i in range(3) if s[i]]
    assert 0 < s[n] < K
    total = F(0)
    for i in active:
        js = opponents(s, i) if best and i == n else [target(s, r, i)]
        total += max(sum(p*sign(t, n) for (t, _), p in outcomes(s, r, i, j)) for j in js)
    return total / len(active)


def second(s, n, j, trigger, best):
    return sum(p*next_payment(t, r, n, best)
               for (t, r), p in outcomes(s, False, n, j, trigger))


def local_checks():
    assert len(inside) == 3
    for s in inside:
        for n in (0, 1):
            other = 1-n
            if s[n] == 1:
                vals = [sum(p*sign(t, n) for (t, _), p in outcomes(s, False, n, j))
                        for j in (2, other)]
                assert vals == [-F(1, 3), -F(1, 2)] and vals[0]-vals[1] == F(1, 6)
            else:
                assert s[n] == 2 and s[2] == s[other] == 1
                for j, win, win_next, loss_bound in [(2, F(2, 3), F(1, 2), F(2, 9)),
                                                     (other, F(1, 2), F(2, 3), F(5, 18))]:
                    for (t, r), p in outcomes(s, False, n, j):
                        assert sign(t, n) == 0
                        v = next_payment(t, r, n, j == other)
                        if t[n] == 3:
                            assert p == win and v == win_next
                        elif j == other:
                            assert r and -v >= loss_bound
                        else:
                            assert not r and -v <= loss_bound
                assert second(s, n, 2, True, False) >= F(7, 27)
                assert second(s, n, other, True, True) <= F(7, 36)
    # Any P3 action in the clean phase gives the same increment law for P3.
    for s in states:
        if 0 < s[2] < K:
            for i in range(3):
                if s[i]:
                    for j in (opponents(s, i) if i == 2 else [target(s, False, i)]):
                        assert sum(p for (t, _), p in outcomes(s, False, i, j)
                                   if t[2] == s[2]+1) == F(1, 3)
    s = (2, 1, 1)
    assert second(s, 0, 2, False, False) == F(7, 27)
    assert second(s, 0, 1, False, False) == F(5, 18)
    assert F(7, 27)-F(7, 36) == F(7, 108)
    assert F(5, 18)-F(7, 27) == F(1, 54)
    assert F(7, 108)/2 == F(7, 216) < F(1, 6)/2
    assert F(1, 54)/2 == F(1, 108) < F(7, 216)
    t = (1, 2, 1)
    assert dict(outcomes(s, False, 1, 0))[t, True] > 0
    assert dict(outcomes(t, True, 0, 1))[s, True] > 0
    assert target(s, True, 0) != target(s, False, 0)
    # At every triggered interior with own capital 1, retaliation is not credible.
    for s in inside:
        for n in (0, 1):
            if s[n] == 1:
                prescribed = sum(p*sign(t, n) for (t, _), p in outcomes(s, True, n, 1-n))
                switch = sum(p*sign(t, n) for (t, _), p in outcomes(s, True, n, 2))
                assert switch - prescribed == F(1, 6)


def values(n, gamma, policy):
    keys = [(s, r) for s in states if 0 < s[n] < K
            for r in ([False, True] if min(s) else [False])]
    idx = {k: i for i, k in enumerate(keys)}
    m = len(keys)
    mat = [[F(i == j) for j in range(m+1)] for i in range(m)]
    for row, (s, r) in zip(mat, keys):
        active = [i for i in range(3) if s[i]]
        for i in active:
            j = policy.get((s, r), target(s, r, i)) if i == n else target(s, r, i)
            for (t, u), p in outcomes(s, r, i, j):
                w = gamma*p/len(active)
                if sign(t, n):
                    row[-1] += w*sign(t, n)
                else:
                    row[idx[t, u]] -= w
    for i in range(m):
        pivot = next(j for j in range(i, m) if mat[j][i])
        mat[i], mat[pivot] = mat[pivot], mat[i]
        mat[i] = [x/mat[i][i] for x in mat[i]]
        for j in range(m):
            if j != i and mat[j][i]:
                mat[j] = [x-mat[j][i]*y for x, y in zip(mat[j], mat[i])]
    return [mat[idx[s, False]][-1] for s in inside]


def winner_boundary(s, n):
    """Undiscounted winner-only payoff on a boundary, from the ruin formula."""
    if s[n] in (0, K):
        return F(s[n] == K)
    j, = opponents(s, n)
    p = F(1, 2) if 2 not in (n, j) else F(1 if n == 2 else 2, 3)
    q = (1-p)/p
    return F(s[n], K) if q == 1 else (1-q**s[n])/(1-q**K)


def winner_checks():
    # Columns are P1, P2, P3. These are certificates, not fitted tolerances.
    w = {
        (1, 1, 2): (F(28, 69), F(136, 345), F(1, 5)),
        (1, 2, 1): (F(194, 621), F(1928, 3105), F(1, 15)),
        (2, 1, 1): (F(1936, 3105), F(962, 3105), F(1, 15)),
    }
    u = {
        (1, 1, 2): (F(1746, 4205), F(248, 615), F(1, 5)),
        (1, 2, 1): (F(4018, 12615), F(8153, 12915), F(1, 15)),
        (2, 1, 1): (F(2667, 4205), F(818, 2583), F(1, 15)),
    }
    gaps = {
        (False, False): [('146/9315', '26/1863'), ('67/3105', '61/6210'),
                         ('77/6210', '71/3105')],
        (True, False): [('146/9315', '26/1863'), ('409/25230', '3797/594090'),
                        ('16267/1740870', '457/25830')],
        (True, True): [('96/4205', '808/38745'), ('409/25230', '27/2870'),
                       ('21/1682', '457/25830')],
    }
    assert set(w) == set(u) == set(inside)
    assert all(sum(v) == 1 for v in w.values())
    assert all(0 <= x <= 1 for table in (w, u) for v in table.values() for x in v)

    def value(s, r, n, trigger):
        return (u if r and trigger else w)[s][n] if min(s) else winner_boundary(s, n)

    def action(s, r, i, j, n, trigger):
        return sum(p*value(t, v, n, trigger)
                   for (t, v), p in outcomes(s, r, i, j, trigger))

    # Verify the boundary formula and the uniform absorption constants.
    assert F(1, 9)**6 == F(1, 531441)
    for s in states:
        for i in range(3):
            if 0 < s[i] < K:
                for j in opponents(s, i):
                    os = list(outcomes(s, False, i, j))
                    assert sum(p for _, p in os) == 1
                    assert all(p >= F(1, 3) for _, p in os)
                    assert next(p for (t, _), p in os if t[i] == s[i]-1)/3 >= F(1, 9)
        if min(s) == 0:
            for n in range(3):
                if 0 < s[n] < K:
                    j, = opponents(s, n)
                    assert winner_boundary(s, n) == sum(
                        p*winner_boundary(t, n) for (t, _), p in outcomes(s, False, n, j))

    # Bellman certificates for all unilateral randomized/history-dependent choices:
    # harmonic under the selected optimal action, superharmonic under either action.
    count = 0
    for trigger in (False, True):
        for r in ([False, True] if trigger else [False]):
            for s in inside:
                for n in range(3):
                    own = {j: action(s, r, n, j, n, trigger) for j in opponents(s, n)}
                    prescribed = target(s, r, n)
                    optimal = 2 if r and n != 2 else prescribed
                    fixed = sum(action(s, r, i, target(s, r, i), n, trigger)
                                for i in range(3) if i != n)
                    v = value(s, r, n, trigger)
                    assert (fixed + own[optimal])/3 == v
                    if n != 2:
                        gap = F(gaps[trigger, r][inside.index(s)][n])
                        assert own[2] - own[1-n] == gap > 0
                    else:
                        assert own[0] == own[1]
                    for q in own.values():
                        assert (fixed + q)/3 <= v
                        count += 1
                    if not r:  # Actual profile payoff equals the upper bound at clean starts.
                        assert (fixed + own[prescribed])/3 == w[s][n]
    s = (2, 1, 1)
    assert winner_boundary((3, 1, 0), 0) == F(3, 4)
    assert winner_boundary((3, 0, 1), 0) == F(14, 15)
    assert action(s, False, 0, 2, 0, False) == F(263, 414)
    assert action(s, False, 0, 1, 0, False) == F(1934, 3105)
    gain = action(s, False, 0, 1, 0, False) - action(s, False, 0, 2, 0, False)
    assert gain == -F(77, 6210)
    assert gain/3 == -F(77, 18630)
    print(f'Winner-only game: {count} exact Bellman action inequalities verified; '
          'trigger and no-trigger profiles are NE at every clean start.')


def main():
    if not __debug__:
        raise RuntimeError('Checks require Python assertions to be enabled.')
    local_checks()
    winner_checks()
    # Independently evaluate every pure unilateral policy on the augmented states.
    g = F(1, 216)
    assert 0 < g < F(1, 108)
    keys = list(product(inside, [False, True]))
    count = 0
    for n in range(3):
        base = values(n, g, {})
        for js in product(*(opponents(s, n) for s, _ in keys)):
            v = values(n, g, dict(zip(keys, js)))
            assert all(x <= y for x, y in zip(v, base))
            count += 1
    print('Verified all local comparisons, discount bounds, no-trigger deviation and history witness.')
    print(f'K={K}, gamma={g}: {count} pure unilateral policies checked at all interior starts.')


if __name__ == '__main__':
    main()
