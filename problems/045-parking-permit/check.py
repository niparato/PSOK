"""Finite PPP checks. All days are zero-based; probabilities are rational bounds."""
from fractions import Fraction as Q
from functools import cache
from itertools import product

if not __debug__:
    raise RuntimeError('Assertions must be enabled')

GRID = 10**18


def down(x):
    return Q(x * GRID // 1, GRID)


def up(x):
    return -down(-x)


@cache
def exp_bounds(x):
    assert isinstance(x, Q) and x >= 0
    term = total = Q(1)
    n = 0
    while True:
        n += 1
        term *= x / n
        total += term
        if x <= Q(n + 2, 2):
            # Beyond the first omitted term the successive ratios are <= 1/2.
            tail = 2 * term * x / (n + 1)
            if tail <= Q(1, GRID):
                return down(total), up(total + tail)


@cache
def s_bounds(h):
    if h == 1:
        return Q(1), Q(1)
    l, u = s_bounds(h-1)
    return (down(l + l / (exp_bounds(u)[1]-1)),
            up(u + u / (exp_bounds(l)[0]-1)))


@cache
def cdf(h, z, B):
    l, u = s_bounds(h)
    v, w = exp_bounds(Q(z, B))
    return (min(Q(1), down((v-1)/(exp_bounds(u)[1]-1))),
            min(Q(1), up((w-1)/(exp_bounds(l)[0]-1))))


def groups(days, dur):
    runs = []
    for t in days:
        if not runs or t-runs[-1][-1] >= dur:
            runs.append([])
        runs[-1].append(t)
    return [tuple(g) for g in runs]


def promised(days, D):
    return all(g[-1]-g[0] < d for d in D[1:] for g in groups(days, d))


def brute_opt(days, D, C):
    # Branch over every purchase that could cover the first outstanding rain,
    # including starts before rain. Remove exactly the days it would cover.
    @cache
    def cover(left):
        if not left:
            return 0
        t = left[0]
        return min(c + cover(tuple(v for v in left if v >= s+d))
                   for d, c in zip(D, C) for s in range(max(0, t-d+1), t+1))
    answer = cover(days)
    cover.cache_clear()
    return answer


def check_upper():
    tested = 0
    for ds, cs in [((1, 3, 8), (2, 4, 7)), ((2, 4, 8), (2, 3, 5))]:
        for levels in (1, 2, 3):
            D, C = ds[:levels], cs[:levels]

            @cache
            def group_test(g, k):
                if k == 0:
                    buys = []
                    for t in g:
                        if not buys or t >= buys[-1][0] + D[0]:
                            buys.append((t, 0))
                    return len(buys)*C[0], {tuple(buys): (Q(1), Q(1))}
                opt, child_paths = forest(g, k-1)
                B = C[k]
                out = {}
                for path, (l, u) in child_paths.items():
                    z = 0
                    prev = (Q(0), Q(0))
                    for i, (t, kind) in enumerate(path):
                        z += C[kind]
                        cur = cdf(k, z, B)
                        add(out, path[:i]+((t, k),),
                            l*max(0, cur[0]-prev[1]), u*(cur[1]-prev[0]))
                        prev = cur
                    add(out, path, l*(1-prev[1]), u*(1-prev[0]))
                return min(opt, B), out

            def add(paths, path, l, u):
                assert 0 <= l <= u
                if u:
                    a, b = paths.get(path, (0, 0))
                    paths[path] = (a+l, b+u)

            def forest(days, k):
                opt = 0
                paths = {(): (Q(1), Q(1))}
                for g in groups(days, D[k]):
                    value, part = group_test(g, k)
                    opt += value
                    paths = {a+b: (l*v, u*w) for a, (l,u) in paths.items()
                             for b, (v,w) in part.items()}
                return opt, paths

            for bits in product((0, 1), repeat=9):
                days = tuple(i for i, rain in enumerate(bits) if rain)
                if not promised(days, D):
                    continue
                opt, paths = forest(days, levels-1)
                assert opt == brute_opt(days, D, C)
                assert sum(l for l, _ in paths.values()) <= 1 <= sum(u for _, u in paths.values())
                mean_hi = 0
                for path, (_, prob_hi) in paths.items():
                    assert all(any(s <= t < s+D[k] for s,k in path) for t in days)
                    mean_hi += prob_hi * sum(C[k] for _,k in path)
                assert mean_hi <= opt * s_bounds(levels)[0]
                tested += 1
            group_test.cache_clear()
    print('Threshold paths, coverage, OPT and ratio checked on', tested, 'promised menu/input pairs.')


def optimal_online(dist, D, C):
    # Trie of rain-bit histories, with unnormalized prefix probabilities.
    # At revealed rain with no cover, choose one type, before seeing the suffix.
    # A purchase made earlier than necessary can be delayed to first use.
    horizon = D[-1]
    mass = {1: Q(1)}
    for days, p in dist.items():
        node = 1
        for t in range(horizon):
            node = 2*node + (t in days)
            mass[node] = mass.get(node, 0)+p

    @cache
    def val(node, left):
        t = node.bit_length()-1
        if t == horizon:
            return 0
        cost = 0
        dry, wet = 2*node, 2*node+1
        rem = max(left-1, 0)
        if dry in mass:
            cost += val(dry, rem)
        if wet in mass:
            cost += (val(wet, rem) if left else
                     min(mass[wet]*c + val(wet, d-1) for d, c in zip(D, C)))
        return cost
    answer = val(1, 0)
    val.cache_clear()
    return answer


def check_lower():
    D, C = (1,), (Q(1),)
    dist = {(0,): Q(1)}
    a = b = Q(1)
    for h in range(1, 4):
        assert sum(dist.values()) == 1 and all(p > 0 for p in dist.values())
        assert all(promised(days, D) and days[0] == 0 and days[-1] < D[-1] for days in dist)
        offline = sum(p * brute_opt(days, D, C) for days,p in dist.items())
        online = optimal_online(dist, D, C)
        assert 0 < a <= online and 0 < offline <= b <= C[-1]
        print(f'Height {h}, {len(dist)} hard inputs: {a} <= E[best online] = {online}; E[OPT] = {offline} <= {b}.')
        if h == 3:
            break
        m = 2
        M, B = m*m, m*b
        assert m > max(1, a/b, C[-1]/b)
        q = 1-a/B
        v = Q(0)
        for j in range(1, M+1):
            v = min(B, a+q*v)
            assert v == B*(1-q**j)
        mix = {}
        cap = 0
        for n in range(1, M+1):
            pn = q**(n-1)*(1-q if n < M else 1)
            cap += pn*min(n*b, B)
            for draws in product(dist.items(), repeat=n):
                days = tuple(2*i*D[-1]+t for i,(g,_) in enumerate(draws) for t in g)
                p = pn
                for _, prob in draws:
                    p *= prob
                assert days not in mix
                mix[days] = p
        assert cap == b*(1-q**m)/(1-q)
        a, b = v-C[-1], cap
        assert B > C[-1] and B/(2*M*D[-1]) < C[-1]/D[-1]
        D, C, dist = D+(2*M*D[-1],), C+(B,), mix


def game_value(horizon, D, C):
    # First bit is wet. Each subtree policy supplies a vector indexed by
    # suffix weather in binary order. Distinct policies with identical costs
    # on every continuation are interchangeable.
    @cache
    def policies(n, left):
        if not n:
            return {(0,)}
        dry = policies(n-1, max(0, left-1))
        wet = dry if left else at_rain(n)
        return {a+b for a in dry for b in wet}

    def at_rain(n):
        return {tuple(c+x for x in v) for d,c in zip(D,C)
                for v in policies(n-1, d-1)}

    cols = sorted(at_rain(horizon))
    strings = [(0,) + tuple(i for i,b in enumerate(bits, 1) if b)
               for bits in product((0,1), repeat=horizon-1)]
    opt = [brute_opt(g,D,C) for g in strings]
    assert all(v[i] >= o for v in cols for i,o in enumerate(opt))
    # Packing LP: max sum weights, weighted costs <= OPT in every row.
    # Slack basis; Bland pivots. At termination the RHS is a primal
    # certificate and the reduced costs of slacks give a dual certificate.
    n, m = len(cols), len(opt)
    rows = [[Q(v[i]) for v in cols] + [Q(i==j) for j in range(m)] + [Q(opt[i])]
            for i in range(m)]
    obj = [Q(-1)]*n + [Q(0)]*(m+1)
    basis = list(range(n,n+m))
    while (j := next((k for k,x in enumerate(obj[:-1]) if x < 0), None)) is not None:
        _,_,i = min((r[-1]/r[j],basis[i],i) for i,r in enumerate(rows) if r[j]>0)
        p = [x/rows[i][j] for x in rows[i]]
        for r in rows+[obj]:
            if r[j]:
                r[:] = [a-r[j]*b for a,b in zip(r,p)]
        rows[i],basis[i] = p,j
    w = dict(zip(basis,(r[-1] for r in rows)))
    y = obj[n:-1]
    assert all(x>=0 for x in w.values()) and all(x>=0 for x in y)
    assert all(sum(w.get(j,0)*cols[j][i] for j in w if j<n)<=opt[i] for i in range(m))
    assert all(sum(a*b for a,b in zip(y,v))>=1 for v in cols)
    assert sum(x for j,x in w.items() if j<n)==sum(a*b for a,b in zip(y,opt))==obj[-1]
    return 1/obj[-1]


def search_small():
    for H in (3,4):
        for b in range(2,H):
            for a in range(1,b):
                for C in ((2,3),(1,2),(2,5)):
                    r = game_value(H,(a,b),C)
                    print('Exact weather game:', H,(a,b),C,r)
                    assert r <= s_bounds(2)[0]
    r = game_value(4,(1,2,3),(2,3,4))
    print('Exact weather game:', 4,(1,2,3),(2,3,4),r)
    assert r == Q(14,11) < s_bounds(3)[0]


# Outward intervals in units of 1/GRID, stored as integer pairs.
def add_i(a,b):
    return a[0]+b[0], a[1]+b[1]


def neg_i(a):
    return -a[1], -a[0]


def mul_i(a,b):
    vals = [x*y for x in a for y in b]
    return min(vals)//GRID, -(-max(vals)//GRID)


def div_i(a,n):
    assert n > 0
    return a[0]//n, -(-a[1]//n)


def sum_i(seq):
    a,b = 0,0
    for l,u in seq:
        a += l
        b += u
    return a,b


def check_profile(D,C,horizon):
    from math import factorial
    K = len(D)
    zero, one = (0,0), (GRID,GRID)
    S = [zero]+[tuple(int(x*GRID) for x in s_bounds(i)) for i in range(1,K+1)]
    gain = [add_i(S[i+1],neg_i(S[i])) for i in range(K)]
    # For the day's vector x of new purchases, x' is affine with Jacobian A.
    A = [[div_i(S[i] if j==i else neg_i(gain[i]) if j>i else zero,C[i])
          for j in range(K)] for i in range(K)]
    norm = max(sum(max(abs(l),abs(u)) for l,u in row) for row in A)
    cap = GRID**2//max(1,norm)

    def purchase(past,t):
        # At offset D[i-1], today's types i,...,K (one-based) are alive.
        profile = [sum_i(row[k] for s,row in enumerate(past) for k,d in enumerate(D)
                         if s+d>t+offset) for offset in (0,)+D]
        x = [zero]*K
        while True:
            h = [add_i(p,sum_i(x[i:])) for i,p in enumerate(profile)]
            assert h[0][0] <= GRID
            if h[0][1] >= GRID-10**7:
                # The remaining mass at the exact stopping point is 1-H(t).
                return [(max(0,l),u+GRID-h[0][0]) for l,u in x]
            step = min(cap, (GRID-h[0][1])*C[0]*GRID//S[K][1])
            assert step > 0
            # This whole step is before or at the stopping point since
            # H'(t) <= S_K/C_1. Integrate the affine system by Taylor series.
            R = [mul_i(s,add_i(one,neg_i(p))) for s,p in zip(S,h)]
            v = [div_i(add_i(R[i+1],neg_i(R[i])),C[i]) for i in range(K)]
            dt = (step,step)
            term = [mul_i(dt,a) for a in v]
            delta = term[:]
            degree = 16
            for n in range(2,degree+1):
                term = [div_i(mul_i(dt,sum_i(mul_i(row[j],term[j]) for j in range(i,K))),n)
                        for i,row in enumerate(A)]
                delta = [add_i(a,b) for a,b in zip(delta,term)]
            # x^(n+1)=A^n x'; step*||A|| <= 1, ||x'|| <= S_K/C_1.
            den = GRID*C[0]*factorial(degree+1)
            err = -(-(step*S[K][1])//den)
            x = [(max(a,l+a-err),b+u+err) for (a,b),(l,u) in zip(x,delta)]

    count = 0
    def tree(past, days, costs):
        nonlocal count
        t = len(past)
        if t == horizon:
            total = sum(costs)
            opt = brute_opt(days,D,C)
            assert total <= opt*S[K][0]
            count += 1
            return
        tree(past+[[zero]*K],days,costs+[0])
        buys = purchase(past,t)
        rows = past+[buys]
        cov = sum_i(row[k] for s,row in enumerate(rows) for k,d in enumerate(D) if s+d>t)
        assert cov[0] <= GRID <= cov[1] and all(0<=l<=u for l,u in buys)
        charges = costs+[sum(c*u for c,(_,u) in zip(C,buys))]
        for c,d in zip(C,D):
            assert sum(charges[-d:]) <= c*S[K][0]
        tree(rows,days+(t,),charges)
    tree([],(),[])
    print('Profile flow: all',count,'weather strings checked for',D,C)


if __name__ == '__main__':
    search_small()
    check_upper()
    check_lower()
    check_profile((1,3),(2,3),7)
    check_profile((2,3,5),(2,3,4),8)
    check_profile((1,2,4,6),(2,3,4,5),8)
    print('All exact checks passed.')
