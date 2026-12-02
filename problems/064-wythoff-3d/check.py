"""Exact checks for PROOF.md; run with py -3.12 tools/check.py."""
from bisect import bisect_left, bisect_right
from fractions import Fraction as Q
from itertools import permutations


PREFIX = [(0, 0, 0), (1, 2, 3), (4, 7, 10), (5, 9, 13), (6, 11, 16),
          (8, 15, 22), (12, 21, 30), (14, 25, 36), (17, 29, 41),
          (18, 31, 44), (19, 34, 49), (20, 37, 53), (23, 42, 61),
          (24, 45, 65)]
MISSED = (27, 50, 73)
SPURIOUS = (26, 51, 74)


def require(test, message):
    if not test:
        raise AssertionError(message)


def legal(source, dest):
    x, y, z = (a-b for a, b in zip(source, dest))
    return x+y+z > 0 and x*y*z*(x-y)*(y-z)*(z-x) == 0


def game():
    found, targets = [], []
    for s in range(152):
        layer = []
        for a in range(s//3 + 1):
            for b in range(a, (s-a)//2 + 1):
                p = (a, b, s-a-b)
                if not any(legal(p, t) for t in targets):
                    layer.append(p)
        found.extend(layer)
        for p in layer:
            targets.extend(sorted(set(permutations(p))))
    require(found == PREFIX + [MISSED], 'wrong direct game prefix')
    require(sum(MISSED) == 150 and sum(SPURIOUS) == 151 and
            legal(SPURIOUS, MISSED), 'missing winning move')
    print('Direct move rule, all total sizes 0..151: 15 sorted P-positions;',
          'winning move', SPURIOUS, '->', MISSED)


def layers(limit):
    # Exact compression of the signed move test: match a coordinate or an
    # absolute pair difference; only strictly smaller totals can be targets.
    F, D = set(), set()
    found = []
    for total in range(limit+1):
        layer = []
        for a in range(total//3+1):
            if a in F:
                continue
            for b in range(a, (total-a)//2+1):
                c = total-a-b
                if (b not in F and c not in F and b-a not in D and
                        c-b not in D and c-a not in D):
                    layer.append((a,b,c))
        for a,b,c in layer:
            F.update((a,b,c))
            D.update((b-a,c-b,c-a))
        found.extend(layer)
    return found


def mex_rows(size, direct=None, limit=None):
    F, D = {0}, {0}
    a = h = 1
    hits = 0
    bs, cs, longs = [], [], []
    hs, Js = [], [0]
    min_a, min_h, min_c = 0, 0, 0
    prev_b_minus_s = -1
    three_M = 0  # maximum of |3J_i-i| for the reference frequency 1/3
    prev = (0, 0, 0, 0, 0)  # a, h, k, b, c
    overhang = 0
    prefix = [(0,0,0)]
    for n in range(1, size+1):
        while a in F:
            a += 1
        while h in D:
            h += 1
        t = a+h
        k = 0 if t not in F else 1+int(h+1 in D)
        if k:
            j = bisect_left(cs,t)
            require(j < len(cs) and cs[j] == t, ('hit was not a third pile', n))
        # Section 2: scan for the least eligible coordinate. Values with
        # difference < h are excluded by the definition of mex(D).
        b = t
        while b in F or b-a in D:
            b += 1
        c = b+h
        while c in F or c-b in D:
            c += 1
        require((b,c) == (t+k,t+k+h), ('mex', n))
        shift = int(direct is not None and k == 2 and a+1 not in F)
        u = a+shift
        q = 0 if shift else k
        if shift:
            b,c = t+1,t+1+h
        require((u,b,c) == (a+shift,u+h+q,u+2*h+q), ('formula',n))
        require(h not in D and h+q not in D and c-u not in D and
                all(v not in F for v in (u,b,c)), ('compatible',n))
        if direct is not None and u+b+c <= limit:
            prefix.append((u,b,c))
        if n < len(PREFIX):
            require((u,b,c) == PREFIX[n], ('prefix', n))
        if direct is None and n == len(PREFIX):
            require((a,b,c) == SPURIOUS, 'row 14')
        pa, ph, pk, pb, pc = prev
        last_shift = overhang
        if last_shift:
            require(a == pa and not shift, ('outstanding first pile',n))
        if n > 1:
            require(a >= pa+1-last_shift and h >= ph+(2 if last_shift else pk+1)
                    and t >= pb+2-last_shift and c >= pc+3 and c-u >= longs[-1]+2, ('separation', n))
        require(n <= h <= 3*n-2 and n-last_shift <= a <= 3*n-2, ('growth', n))
        require(h == n + hits + bisect_left(longs, h), ('gap count', n))
        require(a == n - overhang + bisect_left(bs,a) + bisect_left(cs,a), ('pile count', n))
        hits += int(q > 0)
        overhang = shift
        require(hits <= bisect_right(cs,t), ('hits bound', n))
        require(b-shift >= prev_b_minus_s+2, ('translated second pile spacing', n))
        prev_b_minus_s = b-shift
        require(a-6*n <= min_a+16 and h-4*n <= min_h+1 and c-14*n <= min_c+20,
                ('interval growth bound', n))
        min_a, min_h, min_c = min(min_a,a-6*n), min(min_h,h-4*n), min(min_c,c-14*n)
        require(14*(n-hits) >= h-20 and 351*h <= 840*n+916, ('uniform upper strip', n))
        three_M = max(three_M, abs(3*hits-n))
        six_D = 11*three_M+75
        require(abs(6*h-11*n) <= six_D and abs(6*a-11*n) <= 6*43+10*six_D,
                ('finite error transfer, p=1/3', n))
        require(abs(2*h-3*n) <= 3*hits+7*(3*n).bit_length(), ('zero-frequency bound', n))
        hs.append(h)
        Js.append(hits)
        F.update((u,b,c))
        D.update((b-u,c-b,c-u))
        longs.append(c-u)
        bs.append(b)
        cs.append(c)
        prev = a, h, k, b, c
    # Every threshold up to the last gap mex: no future row has a difference <= t.
    i = half = num_long = 0
    for t in range(1,h+1):
        if i < size and hs[i] == t:
            i += 1
        if half < size and hs[half] <= t//2:
            half += 1
        if num_long < size and longs[num_long] == t:
            num_long += 1
        missing_short = int(i > 0 and longs[i-1]-hs[i-1] > t)
        err = i + half + Js[i] - t
        require(err == missing_short + half-num_long and 0 <= half-num_long <= 1,
                ('dyadic partition count', t))
        require(3*i <= 2*t+7*t.bit_length() and 60*i >= 24*t+15*(i-Js[i])-44,
                ('dyadic alternating bounds', t))
    if direct is not None:
        require(u+b+c > limit and prefix == direct, 'minimum-total recurrence vs exhaustive game')
        print(f'Corrected game recurrence agrees with all layers through {limit}.')
    name = 'Section 2' if direct is None else 'Signed game'
    print(f'{name}: {size} positive rows; separation, both exact counts and hit bound OK.')


def main():
    game()
    direct = layers(900)
    require([p for p in direct if sum(p)<=151] == PREFIX+[MISSED], 'compressed move test')
    require(direct[len(PREFIX):len(PREFIX)+2] == [MISSED,(26,51,76)], 'first reversal')
    require([p for p in direct if sum(p)>700][:2] == [(124,235,346),(125,237,349)],
            'new exhaustive totals')
    mex_rows(10000, direct, 900)
    mex_rows(500050)
    m, d = Q(3), Q(3, 2)
    require((m/(m+d))**2 + (m/(m+2*d))**2 == Q(25,36) < 1, 'contraction')
    require((m+d)/(m+2*d) == Q(3,4) and d+Q(3,4) == Q(9,4), 'slope bound')
    require(1 < d < Q(9,4) < 4, 'strict improvement')
    lo = 1/(1-Q(1,6))
    M = Q(53,25)
    require(lo == Q(6,5) and sum(1/(M+j*lo) for j in range(3)) == Q(494175,497087) < 1
            and M*M < 2*d*d, 'one-column squeeze')
    # Coefficients of (u-3/2)(u-3/4) = u^2 - (9/4)(u-1/2).
    require(d+Q(3,4) == d*d and d*Q(3,4) == d*d/2, 'product bound')
    cap = Q(429,200)
    p = cap-d
    x = cap*(2*p-1)/(1-p)
    require(2 < cap < Q(9,4) and sum(1/(x+j*cap) for j in range(3))-1 ==
            -Q(11578,1604889), 'implicit ceiling')
    require(Q(11,10)*Q(1,2)/(1-Q(1,4)) == Q(11,15) and Q(5,2)*Q(11,15) == Q(11,6),
            'alternating residual')
    scale = 1+Q(5,8*14)
    require(Q(5,2)/scale == Q(280,117) and (Q(5*20,8*14)+Q(11,6))/scale == Q(916,351),
            'uniform gap ceiling')
    alpha = d+Q(1,3)
    require(Q(1,2)+Q(2,7)+Q(1,5) == Q(69,70) < 1 and
            sum(1/(j*alpha) for j in (1,2,3)) == 1 and alpha == Q(11,6), 'reference ray')
    g = Q(5,7)
    R = 1/(1+g)+1/(1+2*g)
    require(R == Q(203,204) < 1 and g*(1+R) < d, 'direction threshold')
    A,B = (m/(m+d))**2,(m/(m+2*d))**2
    require((A+2*B)/(1-A-B) == Q(34,11) and (Q(34,11)+2)*3/16 == Q(21,22),
            'oscillation loss')
    # Both sides are polynomials of degree <=5: six exact evaluations certify equality.
    for t in range(6):
        e = 2*t-3
        a,b = 2-2*t*e,2-t*e
        require(2*a*b-e*(2*a+2*b+a*b) == -2*(8*t**5-44*t**4+54*t**3+39*t**2-60*t-22),
                'cleared slope equation')
    print('Dyadic counts, uniform strip, and rational constants checked; all checks passed.')


if __name__ == '__main__':
    main()
