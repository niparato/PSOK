"""Exact finite checks for PROOF.md; no simulated data or floating point."""
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, product
from math import ceil, comb

HALF = Q(1, 2)


def constants():
    # Sum x^(r-1) and sum r*x^(r-1), r>=1.
    def series(x):
        return 1 / (1-x), 1 / (1-x)**2
    a, b = series(HALF)
    assert 2 * HALF * (b + 6*a) == 16
    assert HALF*a/64 == Q(1, 64)
    assert 2*4*a == 16 and 2*b == 8 and 16+8 == 24
    assert Q(24, 1536) == Q(1, 64) and 1536+16 == 1552
    assert Q(2, 64) == Q(1, 32)
    assert series(Q(1, 4))[0] == Q(4, 3)
    assert Q(1, 4)*series(Q(1, 4))[0] == Q(1, 3)
    a, b = series(Q(1, 8))
    assert (a+b)/8 == Q(15, 49) and Q(4, 3)+Q(15, 49) < 3
    assert 1552*3*4*2 == 37248 and 37248+1 <= 40000
    assert 4+1+Q(8, 3) <= 8 and 8*3 == 24
    for h in range(1, 1025):
        L = (2*h-1).bit_length()
        assert (1 << (L-1)) < 2*h <= (1 << L)
        assert Q(2*h**3, (2*h)**4) <= Q(1, h)
        if h >= 2:
            assert 2**L <= h**3
    for k in range(1, 9):
        g = Q(1, 2**k)
        assert Q(1, 2**(4*k)) == g**4
        for d in (g, 3*g/2):
            assert g <= d < 2*g and 4**k < 4/d**2
        assert sum(j*4**j for j in range(1, k+1)) <= k*4**k*Q(4, 3)
    for n in range(2, 257):
        cap = 1 << (n-1).bit_length()
        assert cap < 2*n and 2*(n-1) >= n
        assert sum((cap >> h)*(h+6) for h in range(1, cap.bit_length())) <= 16*n


@cache
def upper(n, p, lo):
    """Binomial upper tail by exact count of weighted outcome words."""
    a, b = p.numerator, p.denominator
    return Q(sum(comb(n, s)*a**s*(b-a)**(n-s) for s in range(lo, n+1)), b**n)


@cache
def left_advances(h, k, p):
    n = (h+6)*4**k
    return upper(n, p, (n+1)//2)  # left wins a tie


def brackets():
    cases = cycles = ties = 0
    for n in (2, 3, 4):
        cap = 1 << (n-1).bit_length()
        for w in range(n):
            others = [j for j in range(n) if j != w]
            edges = list(combinations(others, 2))
            for wg in product((Q(1, 4), Q(3, 8)), repeat=len(others)):
                p = {}
                for j, d in zip(others, wg):
                    p[w, j], p[j, w] = HALF+d, HALF-d
                for vals in product((Q(1, 8), Q(1, 4), HALF, Q(3, 4), Q(7, 8)), repeat=len(edges)):
                    for (u, v), x in zip(edges, vals):
                        p[u, v], p[v, u] = x, 1-x
                    assert all(p[w, j] > HALF for j in others)
                    ties += HALF in vals
                    cycles += len(others) == 3 and all(any(p[i, j] > HALF for j in others if i != j) for i in others)
                    dist = [{i: Q(1)} if i < n else {} for i in range(cap)]
                    for h in range(1, cap.bit_length()):
                        nxt = []
                        for x, y in zip(dist[::2], dist[1::2]):
                            if not x or not y:
                                nxt.append(x or y)
                                continue
                            z = {}
                            for i, pi in x.items():
                                for j, pj in y.items():
                                    a = left_advances(h, 2, p[i, j])
                                    z[i] = z.get(i, 0)+pi*pj*a
                                    z[j] = z.get(j, 0)+pi*pj*(1-a)
                            nxt.append(z)
                        dist = nxt
                    assert sum(dist[0].values()) == 1 and 1-dist[0][w] <= Q(1, 64)
                    cases += 1
    assert cycles and ties
    return cases


@cache
def batch_pass(k, r, p):
    g = Q(1, 2**k)
    m = 2*(4*k+r)*4**k
    return upper(m, p, ceil(m*(HALF+g/2)))


def screens():
    for k in (1, 2, 3):
        g = Q(1, 2**k)
        for r in (1, 2, 3):
            eps = Q(1, 2**(4*k+r))
            for p in (HALF, HALF-g/2):
                assert batch_pass(k, r, p) <= eps
            if g < HALF:
                assert 1-batch_pass(k, r, HALF+g) <= eps
        assert sum(Q(1, 2**(4*k+r)) for r in range(1, 4)) + g**4/8 == g**4


def cert(n, s, L):
    return 2*s > n and (2*s-n)**2 >= 8*n*L


@cache
def hits(p, H):
    """Unconditional first certificate masses, with exact boundary checks."""
    L = (2*H-1).bit_length()
    a, b = p.numerator, p.denominator
    alive = {0: 1}
    out = []
    for n in range(1, H+1):
        nxt = {}
        hit = 0
        for old, weight in alive.items():
            for s, v in ((old, weight*(b-a)), (old+1, weight*a)):
                # Compare squared deviations to the prefix radius exactly.
                good = (s*b-n*a)**2 < 2*L*n*b*b
                if cert(n, s, L):
                    assert not good or p > HALF
                    hit += v
                else:
                    assert not good or p <= HALF or n*(2*a-b)**2 < 32*L*b*b
                    nxt[s] = nxt.get(s, 0)+v
        assert sum(nxt.values()) + hit == sum(alive.values())*b
        out.append(Q(hit, b**n))
        alive = nxt
    assert sum(out) + Q(sum(alive.values()), b**H) == 1
    if p < HALF:
        assert sum(out) <= Q(1, H)
    return out


def two_arm_runs():
    # At these horizons the phase-1 screen budget and verification cap
    # cannot expire. Sum the complete policy tree, grouping by batch count
    # and (during verification) by cumulative wins at first passage.
    cases = 0
    nonzero_wrong = False
    for H in (1, 27, 28, 68, 146, 192, 256):
        L = (2*H-1).bit_length()
        assert H <= 32*L and H <= 1536*2*4
        for p01 in (Q(1, 16), Q(1, 4), Q(3, 4), Q(15, 16)):
            w = int(p01 < HALF)
            d = abs(p01-HALF)
            lc = left_advances(1, 1, p01)
            explore = Q(min(28, H))
            selfwin = selfwrong = Q(0)
            for c, cp in ((0, lc), (1, 1-lc)):
                p = p01 if c == 0 else 1-p01
                t, r, mass = 28, 1, cp
                while t < H:
                    m = 8*(4+r)
                    explore += mass*min(m, H-t)
                    t += m
                    if t >= H:
                        break
                    qual = batch_pass(1, r, p)
                    remaining = H-t
                    play = sum(v*(remaining-n) for n, v in enumerate(hits(p, H)[:remaining], 1))
                    self_rounds = mass*qual*play
                    explore += mass*qual*remaining-self_rounds
                    if c == w:
                        selfwin += self_rounds
                    else:
                        selfwrong += self_rounds
                    mass *= 1-qual
                    r += 1
            assert explore+selfwin+selfwrong == H and selfwrong <= 1
            regret = explore*d/2+selfwrong*d
            assert regret == (H-selfwin+selfwrong)*d/2
            # Use lower bounds 1 and floor(log2 H) on the displayed logs.
            assert regret <= 40000*2/d**2 + 24*(H.bit_length()-1)/d
            nonzero_wrong |= selfwrong > 0
            cases += 1
    assert nonzero_wrong
    return cases


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O: assertions are the exact checks.')
    constants()
    count = brackets()
    screens()
    # Also exercise a horizon beyond the forced correct-certification count.
    p, H = Q(15, 16), 512
    limit = ceil(8*(2*H-1).bit_length()/(p-HALF)**2)
    assert limit < H and 1-sum(hits(p, H)[:limit]) <= Q(1, H)
    runs = two_arm_runs()
    print(f'PASS: constants and series; {count} exact bracket distributions; '
          f'one-sided screen tails; verification prefix checks; {runs} exact full horizon runs.')
