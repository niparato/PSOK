"""Exact finite checks for PROOF.md. Run with Python 3.12."""
from fractions import Fraction as Q
from itertools import product
from math import factorial, prod


def constants():
    a = Q(3, 7)
    assert 1/a == Q(7, 3) < 3 and a <= 1-a
    for k in range(2, 5):
        assert Q(k-2, k-1) <= Q(2, 3) and Q(k-1, k) <= Q(3, 4)
        assert Q(k, k-1) <= 2
    assert max(a + Q(2, 3)*a*a, 2*a*a, a + Q(3, 4)*a*a) <= 1-a
    for alpha, K, scale, coeffs in [(a, 5, 343, (22, 62, 16)),
                                     (Q(23, 50), 10, 125000, (1550, 25670, 2916))]:
        d = (1-alpha)*K-1
        assert d > 0 and 1-alpha > 0 and min(coeffs) > 0
        # Expand f(K+u) by degree, not just a test at several ranks.
        coeff = ((1-2*alpha)*(alpha*K+d*d)-alpha**2*(K-1),
                 (1-2*alpha)*(alpha+2*(1-alpha)*d)-alpha**2,
                 (1-2*alpha)*(1-alpha)**2)
        assert tuple(c*scale for c in coeff) == coeffs
    z = Q(1, 3)
    assert z/(1-z) == Q(1, 2)
    e_lo = sum(Q(1, 2)**j / factorial(j) for j in range(4))
    assert e_lo == Q(79, 48)
    assert (2*z + (1-z)/e_lo)/(2+z) == (2+2/e_lo)/7 == Q(254, 553) < Q(23, 50)


A = Q(23, 50)


def exp_bounds(t):
    # Positive series through degree 16; geometric majorant from next term.
    n = 16
    assert 0 <= t < n+2
    lo = sum(t**j / factorial(j) for j in range(n+1))
    return lo, lo + t**(n+1)/factorial(n+1)/(1-t/(n+2))


def sharp_constants():
    l, u = Q(4729,10000), Q(473,1000)
    assert 4*exp_bounds(l)[1] < 5+3*l and 5+3*u < 4*exp_bounds(u)[0]
    assert Q(21785,10000) < 3/(2-1/exp_bounds(u)[1])
    assert 3/(2-1/exp_bounds(l)[0]) < Q(21795,10000)
    for d in range(1,9):
        m = A*d
        lo, _ = exp_bounds(m)
        excess = m-d + sum((d-j)*m**j/factorial(j) for j in range(d))/lo
        assert excess < (2 if d <= 2 else 1)*(1-2*A)
    assert exp_bounds(A)[1] < Q(8,5) and Q(4,5)**9/2 < 1-2*A
    t = Q(19,20)
    lo, hi = exp_bounds(t)
    assert 2-(2+t)/lo > 4*A-1 and 1-(1+t+t*t/2)/hi < 1-2*A
    # Rational identities at the optimizing lambda, using e^-lambda=4/(5+3 lambda).
    # Clearing denominators gives polynomials of degree at most three.
    for t in map(Q,range(4)):
        v = 4/(5+3*t)
        alpha = (2*t+v)/(2+3*t)
        assert 2-3*alpha == v and 1-2*alpha == 1-(1+t)*v


def partitions(n, prefix=(0,)):
    if len(prefix) == n:
        yield prefix
    else:
        for b in range(max(prefix)+2):
            yield from partitions(n, prefix+(b,))


def systems(n):
    for blocks in partitions(n):
        for k in range(1, n+1):
            # Larger local ranks than block size have no additional effect.
            for caps in product(*(range(1, 1+min(k, blocks.count(b)))
                                  for b in range(max(blocks)+1))):
                yield blocks, caps, k


def prefix_rows(blocks, caps, k):
    m = len(blocks)-1
    B = blocks[-1]
    for mask in range(1 << m):
        counts = [0]*len(caps)
        counts_all = counts.copy()
        extmask = 0
        for j, b in enumerate(blocks[:-1]):
            if mask >> j & 1:
                counts_all[b] += 1
                if sum(counts) < k and counts[b] < caps[b]:
                    counts[b] += 1
                    if b != B:
                        extmask |= 1 << j
        local_only = [min(s, r) for s, r in zip(counts_all, caps)]
        T = sum(counts)
        L = counts[B]
        O = T-L
        D = sum(local_only)-local_only[B]
        fail = int(T == k or L == caps[B])
        assert T == min(k, sum(local_only))
        assert fail == (sum(local_only) >= k or counts_all[B] >= caps[B])
        assert fail*k*caps[B] <= k*L+caps[B]*O*(T == k)
        if caps[B] == 1:
            assert min(D, k-1) <= O <= D and fail == (L == 1)+(O == k)
        d = k-caps[B]
        assert min(D,d) <= O <= D and caps[B]*fail <= L+max(0,O-d)
        if caps[B] == 1 and k in (2,3):
            X = sum((int(s>0) if c==1 else s) for b,(s,c) in enumerate(zip(counts_all,caps)) if b!=B)
            assert min(X,k-1)+(O==k) == O and (O!=k or X>=k)
        yield T, L, O, D, fail, extmask


def prefixes():
    trials = 0
    for n in range(1, 6):
        m = n-1
        # Probabilities 0, 1/3, 1 independently in each position.
        W = 3**m
        laws = []
        for nums in product((0, 1, 3), repeat=m):
            weights = [prod(p if mask >> j & 1 else 3-p for j, p in enumerate(nums))
                       for mask in range(1 << m)]
            assert sum(weights) == W
            laws.append([(j, w) for j, w in enumerate(weights) if w])
        for blocks, caps, k in systems(n):
            rows = list(prefix_rows(blocks, caps, k))
            r = caps[blocks[-1]]
            for law in laws:
                mut = loc = ext = gext = eD = extfull = fail = 0
                hist = [0]*(k+1)
                d = k-r
                marg = [0]*m
                deficits = [0]*(d+1)
                for idx, w in law:
                    T, L, O, D, b, extmask = rows[idx]
                    for j in range(m):
                        if extmask >> j & 1:
                            marg[j] += w
                    for s in range(1,d+1):
                        deficits[s] += w*max(0,s-O)
                    hist[T] += w
                    mut += T*w
                    loc += L*w
                    ext += O*w
                    gext += O*w*(T == k)
                    eD += O*w*(D >= k)
                    extfull += w*(O == k)
                    fail += w*b
                tail = weighted_tail = 0
                for h in range(k, 0, -1):
                    tail += hist[h]
                    weighted_tail += h*hist[h]
                    assert weighted_tail*W <= mut*(tail+hist[h-1])
                var_scaled = W*sum(t*t*w for t, w in enumerate(hist))-mut**2
                assert var_scaled <= W*mut
                Pnum = hist[k]+hist[k-1]
                assert gext*W <= ext*Pnum
                assert fail*r*k*W <= loc*k*W + ext*r*Pnum
                dnum = (k-1)*W-mut
                if dnum > 0:
                    assert Pnum*(mut*W+dnum*dnum) <= mut*W*W
                if r == 1 and k >= 2:
                    assert k*extfull <= eD and eD*W*(k-1) <= ext*ext
                    assert (fail-loc)*W*k*(k-1) <= ext*ext
                # Independent Bernoulli comparison with the *accepted* external marginals.
                oracle = list(range(d+1))
                den = 1
                for w in marg:
                    if w:
                        oracle = [0]+[(W-w)*oracle[s]+w*oracle[s-1] for s in range(1,d+1)]
                        den *= W
                assert all(z*den <= u*W for z,u in zip(deficits,oracle))
                trials += 1
    return trials


def counterexample_search():
    # Every ordering of each small system; independent binary-valued laws.
    # Stop testing policies for a candidate once a sufficient witness is found.
    count = 0
    for n,k in [(3,2), (4,2), (5,3), (6,3)]:
        masks = range(1 << n)
        for blocks,caps,rank in systems(n):
            if rank != k or 2 not in caps or sum(caps) <= k:
                continue
            if k == 3 and not any(c == 2 and blocks.count(b) > 2 for b,c in enumerate(caps)):
                continue
            if n == 6 and not any(c == 1 and blocks.count(b) > 1 for b,c in enumerate(caps)):
                continue
            ok = {s for s in masks if s.bit_count() <= k and all(
                sum(s >> j & 1 for j in range(n) if blocks[j] == b) <= c
                for b,c in enumerate(caps))}
            greedy = []
            for flags in masks:
                s = 0
                for j in range(n):
                    if flags >> j & 1 and s | (1 << j) in ok:
                        s |= 1 << j
                greedy.append(s)
            for laws in product(((1,3),(3,2),(9,1)), repeat=n):
                # Pair (positive value, numerator of success probability over 4).
                scores = [sum(v for j,(v,p) in enumerate(laws) if s >> j & 1) for s in masks]
                weights = [prod(p if s >> j & 1 else 4-p for j,(v,p) in enumerate(laws)) for s in masks]
                opt = sum(w*max(scores[t] for t in ok if t & s == t) for s,w in enumerate(weights))
                for enabled in reversed(masks):
                    gain = sum(w*scores[greedy[enabled & s]] for s,w in enumerate(weights))
                    if 50*gain >= 23*opt:
                        break
                else:
                    raise AssertionError(('inspect candidate', blocks,caps,k,laws))
                count += 1
    return count


def small_tail_tests():
    for nums in product(range(5),repeat=4):
        if sum(nums) >= 4:
            continue
        ps = [Q(x,4) for x in nums]
        def distribution(ps):
            h = [Q(1)]
            for p in ps:
                h = [v*(1-p)+u*p for v,u in zip(h+[0],[0]+h)]
            return h
        old = distribution(ps)
        for j,p in enumerate(ps):
            rest = ps[:j]+ps[j+1:]
            h = distribution(rest)
            new = distribution(rest+[p/2,p/2])
            delta = sum(new[3:])-sum(old[3:])
            assert delta == (p/2)**2*(h[1]-h[2]) >= 0


def hard_instances():
    # Include thresholds that accept zero. Enumerate both prophet and online from scratch.
    z, b, eps = Q(1,3), Q(1,2), Q(1,4)
    for n in range(1,5):
        vals = []
        for raw in product((0,1), repeat=n+1):
            vs = [i*z for i in raw[:-1]]+[Q(1),raw[-1]/eps]
            w = b**n*(eps if raw[-1] else 1-eps)
            vals.append((vs,w))
        def ok(s):
            return s.bit_count() <= 2 and (s >> n).bit_count() <= 1
        feasible = [s for s in range(1<<(n+2)) if ok(s)]
        opt = sum(w*max(sum(v for j,v in enumerate(vs) if s >> j & 1) for s in feasible) for vs,w in vals)
        assert opt == 2-eps+z*(1-(1-b)**n)
        formula = [2*z+(1-2*z)*(1-b)**m+(1-z)*m*b*(1-b)**(m-1) for m in range(n+1)]
        best = Q(0)
        for modes in product(range(3),repeat=n+2):
            gain = Q(0)
            for vs,w in vals:
                s = 0
                for j,(v,mode) in enumerate(zip(vs,modes)):
                    if (mode==2 or (mode==1 and v)) and ok(s | (1<<j)):
                        s |= 1<<j
                        gain += w*v
            best = max(best,gain)
        assert best == max(formula)


def prophet_test(blocks, caps, k, values, alpha):
    """Enumerate feasible subsets for the prophet, then threshold outcomes online."""
    n = len(blocks)
    feasible = [mask for mask in range(1 << n) if mask.bit_count() <= k and
                all(sum(mask >> j & 1 for j, b in enumerate(blocks) if b == c) <= cap
                    for c, cap in enumerate(caps))]
    feasible_set = set(feasible)
    x = [Q(0)]*n
    opt = Q(0)
    for outcome in product(*values):
        w = prod(p for v, p in outcome)
        scores = [0]
        for v, _ in outcome:
            scores += [s+v for s in scores]
        win = max(feasible, key=scores.__getitem__)
        opt += scores[win]*w
        for j in range(n):
            if win >> j & 1:
                x[j] += w
    # Distribution over actual accepted masks, propagated by value/threshold decisions.
    law = {0: Q(1)}
    reward = Q(0)
    for j, dist in enumerate(values):
        flag = 1 << j
        F = sum((p for mask, p in law.items() if (mask|flag) in feasible_set), Q(0))
        assert F >= alpha
        q = alpha*x[j]/F
        assert 0 <= q <= 1
        left = q
        fire = value = Q(0)
        for v, p in sorted(dist, reverse=True):
            take = min(left, p)
            fire += take
            value += take*v
            left -= take
        assert left == 0 and F*fire == alpha*x[j]
        reward += F*value
        after = {}
        for mask, p in law.items():
            step = p*fire if (mask|flag) in feasible_set else Q(0)
            if p-step:
                after[mask] = p-step
            if step:
                after[mask|flag] = step
        assert sum(after.values()) == 1
        law = after
    assert reward >= alpha*opt


def rewards():
    cases = 0
    catalog = (((0, Q(2, 3)), (5, Q(1, 3))), ((2, Q(1)),),
               ((1, Q(1, 4)), (3, Q(3, 4))), ((0, Q(4, 5)), (9, Q(1, 5))))
    for blocks, caps, k in systems(4):
        for t in range(len(catalog)):
            values = [catalog[(j+t) % len(catalog)] for j in range(len(blocks))]
            prophet_test(blocks, caps, k, values, Q(3, 7))
            # Above alpha* at cap two: a stronger test just for these finite inputs.
            prophet_test(blocks, caps, k, values, A)
            cases += 2
    blocks = (0,)*3+tuple(range(1, 10))
    values = [catalog[j % len(catalog)] for j in range(len(blocks))]
    prophet_test(blocks, (2,)+(1,)*9, 10, values, Q(23, 50))
    return cases+1


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('checks require assertions')
    candidates = counterexample_search()
    assert candidates == 50220
    print(f'Exact counterexample-search instances certified: {candidates}')
    constants()
    sharp_constants()
    small_tail_tests()
    hard_instances()
    print('Exact constant certificates passed.')
    laws, comparisons = prefixes(), rewards()
    assert (laws, comparisons) == (67354, 1049)
    print(f'Prefix laws checked: {laws}')
    print(f'Prophet/threshold comparisons checked: {comparisons}')
    print('All checks passed: sharp general ratio and 50/23 for k >= 3.')
