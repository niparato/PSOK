"""Exact certificate and exhaustive small-table checks for PROOF.md."""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt

D = 512
S = 1 << 20


def ceildiv(a, b):
    return -(-a // b)


@lru_cache(None)
def g(x, z):
    # Upper bound on S * G(x^2,z^2), including the right limit at z=0.
    if x == 0:
        return 0
    r = isqrt((x*x + z*z)*S*S)
    m = x*x*S*S
    return ceildiv(m, r + z*S) + ceildiv(m, r + x*S)


def upper(x, y, yl, z):
    # x,y upper endpoints, yl,z lower endpoints (in grid units).
    a, b = g(x, z), g(y, z)
    p, q = (1, 2) if x >= yl else (x*x, 2*yl*yl)
    return a + ceildiv(p*max(b-a, 0), q)


@lru_cache(None)
def v(x, z):
    # Lower bound on S * K for inverse-square-root coordinates.
    if not z:
        return 0
    r = isqrt((x*x + z*z)*S*S) + 1
    return (2*z*z*S*S) // (S*(x+z) + r)


def lower(x, y, yl, z):
    # x >= y are upper endpoints in inverse-root coordinates.
    a, b = v(x, z), v(y, z)
    return a + (yl*yl*(b-a)) // (2*x*x)


def certificate():
    if D*(D+1)//2 != 131328:
        raise AssertionError('cell count')
    for j in range(D):
        for i in range(j+1):
            h = (upper(i+1, j+1, j, D) + upper(i+1, D, D, j)
                 + upper(j+1, D, D, i))
            if 6*h > 5*S*(i+j+D):
                raise AssertionError((i, j, h))
            h = (lower(j+1, i+1, i, D) + lower(D, i+1, i, j)
                 + lower(D, j+1, j, i))
            if 20*h < 11*S*(i+j+2+D):
                raise AssertionError(('lower', i, j, h))
    print(f'Both fractional-moment drifts: all {D*(D+1)//2} triangle cells certified.')
    g.cache_clear()
    v.cache_clear()


def bags(n):
    # Counts of ordered pairs producing each next run bag and each chosen
    # length. Compare actual tables, weighted by all possible hash histories,
    # to size-and-uniform-successor transitions conditional on the bag.
    states = {0: 1}
    for k in range(n, 1, -1):
        next_states = Counter()
        actual = Counter()
        mass = Counter()
        for mask, weight in states.items():
            ends = [j for j in range(n) if not mask >> j & 1]
            lens = {e: (e - ends[i-1]) % n or n for i, e in enumerate(ends)}
            bag = tuple(sorted(lens.values()))
            mass[bag] += weight
            targets = []
            for h in range(n):
                d = 0
                while mask >> ((h+d) % n) & 1:
                    d += 1
                targets.append((d, (h+d) % n))
            for d, e in targets:
                for f, t in targets:
                    a = e if d <= f else t
                    b = ends[(ends.index(a)+1) % k]
                    rem = [lens[i] for i in ends if i not in (a,b)]
                    out = tuple(sorted(rem + [lens[a]+lens[b]]))
                    actual[bag,lens[a],out] += weight
                    next_states[mask | (1 << a)] += weight
        expected = Counter()
        for bag, weight in mass.items():
            for i,s in enumerate(bag):
                for j,t in enumerate(bag):
                    # Counts over offsets after averaging over order of hashes.
                    p = Q(min(s,t), 2*max(s,t))
                    if s == t:
                        p = Q(1,2)
                    elif s < t:
                        p = 1-p
                    for a, prob in ((i,p),(j,1-p)):
                        for b in range(k):
                            if b == a:
                                continue
                            out = tuple(sorted([val for h,val in enumerate(bag)
                                                if h not in (a,b)] + [bag[a]+bag[b]]))
                            expected[bag,bag[a],out] += weight*s*t*prob/(k-1)
        if expected != actual or sum(next_states.values()) != n**(2*(n-k+1)):
            raise AssertionError((n,k))
        states = next_states


def ordered_checks(n):
    # Use None for a free slot and unwrapped hash order relative to a run.
    empty = (None,) * n

    def scan(tab, h, ordered):
        j = h
        while tab[j] is not None:
            if ordered and (j-tab[j]) % n < (j-h) % n:
                break
            j = (j+1) % n
        return (j-h) % n

    states = {empty}
    for _ in range(n-1):
        new = set()
        for tab in states:
            d = [scan(tab,h,False) for h in range(n)]
            v = [scan(tab,h,True) for h in range(n)]
            w = sum((j-h) % n for j,h in enumerate(tab) if h is not None)
            if sum(v) < w:
                raise AssertionError(('displacement/scan',tab))
            for h in range(n):
                for t in range(n):
                    a = h if d[h] <= d[t] else t
                    end = (a+d[a]) % n
                    pos = (a+v[a]) % n
                    out = list(tab)
                    j = end
                    while j != pos:
                        out[j] = out[(j-1) % n]
                        j = (j-1) % n
                    out[pos] = a
                    if sum((j-b) % n for j,b in enumerate(out) if b is not None) != w+d[a]:
                        raise AssertionError(('displacement/merge',tab,h,t))
                    for q in range(n):
                        if scan(out,q,True) > v[q] + ((q+d[q]) % n == end):
                            raise AssertionError((tab,h,t,q))
                    new.add(tuple(out))
        states = new


def constants():
    alpha = Q(5,6)
    beta = 2*alpha
    lam = Q(11,20)
    if not (2*lam == Q(11,10) and 2*lam-1 == Q(1,10)
            and 8**2 == 64 and Q(2,8) == Q(1,4)
            and Q(1,4)+Q(1,8) == Q(3,8) and 1-2*Q(3,8) == Q(1,4)
            and 64*8*4 == 2048 and 2**11 <= 4**10 and 4*2048 == 8192
            and 4*8192 == 32768 and 1+2 == 3 and 4-3 == 1 and beta-1 == Q(2,3) and 2*(4+6+4) == 28
            and 4*(2+2) == 16 and 2*Q(3,2)*2 == 6 <= 4*beta
            and 2*2*(4+2) == 24 and 24/(beta-1) == 36
            and 8*4 == 32 and 2+2 == 4):
        raise AssertionError('scalar bounds')


if __name__ == '__main__':
    constants()
    certificate()
    for n in range(2,10):
        bags(n)
    print('Tables n=2 through 9: all nonterminal merger laws matched exact history counts.')
    for n in range(2,6):
        ordered_checks(n)
    print('Ordered tables n=2 through 5: scan and displacement checks passed for all reachable pre-merger states.')
