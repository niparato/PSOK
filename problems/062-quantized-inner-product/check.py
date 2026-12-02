"""Exact finite checks for the Gaussian rectangle converse in PROOF.md."""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product
from math import comb, prod


def arithmetic():
    # Coefficients of the scaled prior and of its derivative squared / prior.
    c = F(15, 16)
    def integral(poly):
        return sum(2 * F(a, j + 1) for j, a in enumerate(poly) if j % 2 == 0)
    assert integral([c, 0, -2*c, 0, c]) == 1
    # Derivative = -4cu(1-u^2); cancel the square with the prior.
    assert integral([0, 0, 16*c]) == 10
    assert prod(range(1, 8, 2)) == 105
    assert 1 + 3 / F(3, 4)**2 <= 7
    for i in range(-32, 33):
        rho = F(i, 64)
        v, w = 1 + rho, 1 - rho
        z = rho**2
        var_b = (v*v + w*w)/2
        var_l = (1/v**2 + 1/w**2)/2
        cov = (v**2 / v**2 + w**2 / w**2)/2
        assert var_b == 1 + z and cov == 1
        assert var_l == (1 + z)/(1-z)**2
        assert var_b + var_l - 2*cov == z + (3*z-z*z)/(1-z)**2 <= 7*z
    for w in range(2, 35):
        for r in range(1, w):
            # Scale all binomial probabilities by w^w.
            a = [comb(w,j)*r**j*(w-r)**(w-j) for j in range(w+1)]
            assert a[r] == max(a) and sum(a) == w**w
            assert a[r] <= w**w <= (w+1)*a[r]
    for w in range(36):
        for r in range(w+1):
            effective = [F(2**k * comb(w,k), comb(w-r,k-r)) for k in range(r,w+1)]
            assert effective == [F(2**k * comb(w,r), comb(k,r)) for k in range(r,w+1)]
            assert effective[min(2*r,w)-r] == min(effective)
            if r:
                assert sum(comb(w,j) for j in range(r+1))*r**r*w**(w-r) <= (w+r)**w
    assert 2*16**16 < 2**16 * 15**15


def run_tree(tree, get, w, r):
    """Heap-ordered binary tree; return distinct padded reads and raw transcript."""
    node = 0
    cache = {}
    bits = []
    for _ in range(r):
        a = tree[node]
        if a not in cache:
            cache[a] = get(a)
        bit = cache[a]
        bits.append(bit)
        node = 2*node + 1 + bit
    for a in range(w):
        if len(cache) == r:
            break
        if a not in cache:
            cache[a] = get(a)
    return tuple(sorted(cache.items())), tuple(bits)


def protocols(d, w, r):
    # The input is continuous; the encoder and address rules use sign orthants.
    signs = list(product((-1, 1), repeat=d))
    n = len(signs)
    trees = list(product(range(w), repeat=(1 << r)-1))
    words = list(product((0, 1), repeat=w))
    M = comb(w, r)*2**r
    assert d in (1, 2)
    budget = d*(1 - F(1, M)**(2//d))

    @lru_cache(None)
    def score_terms(xs, ys):
        # Divide the conditional source Gaussian mean by sqrt(2/pi).
        m = [F(sum(signs[x][i] for x in xs), len(xs)) for i in range(d)]
        a = sum(t*t for t in m)
        b = sum(2*m[i]*m[j]*F(sum(signs[y][i]*signs[y][j] for y in ys), len(ys))
                for i in range(d) for j in range(i))
        p = F(len(xs)*len(ys), n*n)
        return p*a, p*b

    @lru_cache(None)
    def label(word, tree):
        lab, bits = run_tree(tree, word.__getitem__, w, r)
        assert len(lab) == r
        assert run_tree(tree, dict(lab).__getitem__, w, r) == (lab, bits)
        return lab

    count = 0
    for enc in product(words, repeat=n):
        for reader in product(trees, repeat=n):
            parts = {}
            for x, word in enumerate(enc):
                for y, tree in enumerate(reader):
                    parts.setdefault(label(word, tree), []).append((x, y))
            assert len(parts) <= M
            a = b = F(0)
            for pairs in parts.values():
                xs, ys = (tuple(sorted(set(vals))) for vals in zip(*pairs))
                assert sorted(pairs) == list(product(xs, ys))
                da, db = score_terms(xs, ys)
                a += da
                b += db
            # At independence the observed score is E[X|label] . Y. Given its
            # sign, a standard normal has mean +/-sqrt(2/pi) and second moment
            # one, by integrating the half-normal density. Thus J = k*a+k^2*b
            # for k=2/pi. Use pi>3 (inscribed regular hexagon) for a rational
            # upper certificate; the tested inequality is not a rounded one.
            assert F(2, 3)*a + F(4, 9)*max(b, 0) <= budget
            count += 1
    assert count == (2**w)**n * len(trees)**n
    return count


def finite_search():
    # Exact best uniform-input MSE on an actual subset of the unit ball.
    X = [(0,0), (1,0), (-1,0), (0,1), (0,-1)]
    queries = [(a*s,b*t) for a,b in [(3,4),(4,3)] for s,t in product((-1,1),repeat=2)]
    all_x = (1 << len(X))-1
    masks = range(0, all_x+1, 2)  # normalize the bit at x=0 to zero
    assert all(a*a+b*b == 25 for a,b in queries)
    assert all(a*a+b*b <= 1 for a,b in X)
    for w,r in [(2,1),(3,1),(3,2)]:
        trees = list(product(range(w), repeat=2**r-1))
        # For fixed encoded record, enumerate every per-query tree, actually
        # probing each source's cells. Pool only equal returned transcripts.
        vals = [[a*x+b*y for x,y in X] for a,b in queries]
        def costs(v):
            out = []
            for m in range(all_x+1):
                leaf = [n for i,n in enumerate(v) if (m>>i)&1]
                # 60 is divisible by every nonempty leaf size.
                out.append(60*sum(n*n for n in leaf) -
                           (60//len(leaf))*sum(leaf)**2 if leaf else 0)
            return out
        cost = [costs(v) for v in vals]
        best = None
        for enc in combinations_with_replacement(masks,w):
            leaves = set()
            for tree in trees:
                groups = {}
                for i in range(len(X)):
                    node = 0
                    for _ in range(r):
                        addr = tree[node]
                        node = 2*node+1+((enc[addr]>>i)&1)
                    groups[node] = groups.get(node,0) | (1<<i)
                leaves.add(tuple(sorted(groups.values())))
            loss = sum(min(sum(c[m] for m in g) for g in leaves) for c in cost)
            best = loss if best is None else min(best,loss)
        risk = F(best,60*25*len(X)*len(queries))
        assert risk == {(2,1):F(11,150),(3,1):F(11,150),(3,2):F(1,250)}[w,r]
        print('finite unit-ball search w,r =', (w,r), ': minimum average MSE',risk)


def four_cell_search():
    # Subtree DP on actual source subsets, rather than enumerating 4^7 trees.
    X = [(0,0),(1,0),(-1,0),(0,1),(0,-1)]
    Q = [(a*s,b*t) for a,b in [(3,4),(4,3)] for s,t in product((-1,1),repeat=2)]
    assert all(x*x+y*y <= 1 for x,y in X) and all(a*a+b*b == 25 for a,b in Q)
    costs = []
    for a,b in Q:
        c = []
        for m in range(32):
            h = [a*x+b*y for i,(x,y) in enumerate(X) if m>>i&1]
            c.append(60*sum(v*v for v in h)-(60//len(h))*sum(h)**2 if h else 0)
        costs.append(c)
    best = [None]*3
    for enc in combinations_with_replacement(range(0,32,2),4):
        losses = [0]*3
        for c in costs:
            layer = c
            for t in range(3):
                layer = [min(layer[m&p]+layer[m&~p] for p in enc) for m in range(32)]
                losses[t] += layer[31]
        best = [v if u is None else min(u,v) for u,v in zip(best,losses)]
    risks = [F(v,60*25*len(X)*len(Q)) for v in best]
    assert risks == [F(11,150),F(1,250),0]
    print('Four cells, depths 1 through 3:', *risks)


def supersets():
    # Whole-word source alphabet and whole-tree query alphabet. Any encoder
    # and reader are separate preimages of this channel.
    w,r = 4,2
    words = list(product((0,1),repeat=w))
    trees = list(product(range(w),repeat=(1<<r)-1))
    for k in range(r,w+1):
        for word in words:
            for tree in trees:
                actual,bits = run_tree(tree,word.__getitem__,w,r)
                good = 0
                for K in combinations(range(w),k):
                    included = all(a in K for a,_ in actual)
                    for vals in product((0,1),repeat=k):
                        supplied = dict(zip(K,vals))
                        source_ok = all(word[a]==v for a,v in supplied.items())
                        try:
                            lab,answers = run_tree(tree,supplied.__getitem__,w,r)
                        except KeyError:
                            query_ok = False
                        else:
                            query_ok = True
                        assert (source_ok and query_ok) == (source_ok and included)
                        if source_ok and query_ok:
                            assert lab == actual and answers == bits
                            good += 1
                assert good == comb(w-r,k-r)


def fresh_packets():
    # Gaussian orthant means in units of sqrt(2/pi). Exhaust all binary
    # functions of two independent signs and also a two-bit packet.
    signs = list(product((-1,1),repeat=2))
    fs = list(product((0,1),repeat=4))
    for f in fs + [(0,1,2,3)]:
        means = {}
        for v in set(f):
            cell = [x for x,t in zip(signs,f) if t==v]
            means[v] = tuple(F(sum(a),len(cell)) for a in zip(*cell))
        # Matrix of normalized conditional means, dividing by packet cost.
        b = 1 if f in fs else 2
        q = [[sum(means[t][i]*means[t][j] for t in f)/(4*b) for j in range(2)] for i in range(2)]
        assert max(q[i][i] for i in range(2)) <= 1
        assert (1-q[0][0])*(1-q[1][1]) >= q[0][1]**2
        # Trace after multiplication by 2/pi is <= 1 < 2log2.
        assert q[0][0]+q[1][1] <= 1
        for v in [(1,2,-3,4),(3,-1,1,2)]:
            # A first bit of two signs selects coordinate 2 or 3 for the
            # second read; the two-bit first packet uses its parity to branch.
            leaves = {}
            for i,x in enumerate(signs):
                t = f[i]
                j = t%2
                for y in signs:
                    leaves.setdefault((t,y[j]),[]).append(sum(z*g for z,g in zip(x+y,v)))
            actual = sum(F(sum(ns)**2,len(ns)*16) for ns in leaves.values())
            predicted = sum(b*v[i]*v[j]*q[i][j] for i,j in product(range(2),repeat=2))
            predicted += F(sum(v[2+t%2]**2 for t in f),4)
            assert actual == predicted


def overlap_checks():
    # Two overlapping one-dimensional blocks, G = [[1,c],[c,1]].
    # Check both coefficient matrices (constant and a terms) of the
    # independent-noise decomposition, including equality of the top bound.
    for c in [F(0), F(3,5), F(-4,5), F(5,13)]:
        v = 1-abs(c)
        K = (1+abs(c))/v
        g = ((1,c),(c,1))
        gi = ((1/(1-c*c),-c/(1-c*c)),(-c/(1-c*c),1/(1-c*c)))
        for i,j in product(range(2), repeat=2):
            assert sum(gi[i][k]*g[k][j] for k in range(2)) == int(i==j)
        for a in [F(0),F(1,2),F(2,3),F(1)]:
            # I - v G^-1 + a v G^-1
            diag = 1-(1-a)*v*gi[0][0]
            off = -(1-a)*v*gi[0][1]
            assert diag+abs(off) == 1-(1-a)/K
            assert diag-abs(off) == a
    # Moment-product chord inequality with rational eigenvalue fractions
    # lambda_j/kappa = j/8, after raising to the 8th power.
    for j in range(9):
        for h in range(1,8):
            f = F(h,8)  # 2*kappa*t
            assert (1-f*F(j,8))**8 >= (1-f)**j


def refinement_checks():
    # x^4(1-x)^4=(1+x^2)Q(x)-4; integrating Q and the remainder proves pi<22/7.
    poly = [0]*4+[1,-4,6,-4,1]
    quo = [0]*7
    for k in range(6,-1,-1):
        quo[k] = poly[k+2]
        poly[k] -= quo[k]
        poly[k+2] = 0
    assert poly == [-4]+[0]*8 and sum(F(v,k+1) for k,v in enumerate(quo)) == F(22,7)
    a0 = F(7,11)
    assert 2*a0-1-F(2,3)*a0**2 == F(1,363) > 0
    # Integral of 2t(p-2Dt) to p/(2D), divided by p^3/D^2.
    assert F(1,4)-F(4,3*8) == F(1,12)

    assert 1-F(256,257) == F(1,257) < F(1,16)**2
    assert F(1,2) < F(5,7)**2 and (F(5,7)+F(1,16))**2 < a0

    # Represent symmetric 2 by 2 matrices by (diagonal,off,diagonal).
    def psd(m):
        x,y,z = m
        return min(x,z)>=0 and x*z>=y*y
    def dominates(c,m):
        return psd(tuple(x-y for x,y in zip(c,m)))
    signs = list(product((-1,1),repeat=2))
    def mat(labels):
        res = [F(0)]*3
        for t in set(labels):
            xs = [x for x,h in zip(signs,labels) if t==h]
            i,j = map(sum,zip(*xs))
            for k,v in enumerate([i*i,i*j,j*j]):
                res[k] += F(v,4*len(xs))
        return res  # Gaussian matrices divided by a=2/pi
    for f,g in product(product(range(2),repeat=4),repeat=2):
        u,v,w = B = mat(list(zip(f,g)))
        for refine in [(),(0,),(1,),(0,1)]:
            lab = [(h,k if h in refine else None) for h,k in zip(f,g)]
            M = mat(lab)
            q = min(1+(h in refine) for h in f)
            length = 1+F(sum(h in refine for h in f),4)
            E = tuple(x/length for x in M)
            assert dominates((1,0,1),E) and dominates(B,M)
            # Harmonic envelope at eta=1/3: B[(1-eta)B+eta*q*I]^-1
            eta = F(1,3)
            i,j,k = (1-eta)*u+eta*q,(1-eta)*v,(1-eta)*w+eta*q
            det = i*k-j*j
            C = ((u*k-v*j)/det,(v*i-u*j)/det,(w*i-v*j)/det)
            assert C[1] == (v*k-w*j)/det and dominates(C,E)
            assert dominates((1/(1-eta),0,1/(1-eta)),C)
            assert C[0]+C[2] <= (u+w)/(eta*q)

    # A first predicate on block A chooses B or C (same coordinates,
    # different bits). The reply there decides whether to revisit A and
    # refine, before a possible second read in B or C. Compare actual
    # posterior score with the two simulated single-group trees.
    for f in product((0,1),repeat=4):
        def path(i,j):
            h = f[i]
            b = signs[j][h]
            t = signs[i][0] if b==1 else 0
            s = signs[j][1-h] if t==-1 else 0
            return h,b,t,s
        def explained(samples):
            groups = {}
            for key,val in samples:
                groups.setdefault(key,[]).append(val)
            return sum(F(sum(v)**2,len(v)*len(samples)) for v in groups.values())
        va = [3*x-2*y for x,y in signs]
        vb = [x+4*y for x,y in signs]
        actual = explained([(path(i,j),va[i]+vb[j]) for i,j in product(range(4),repeat=2)])
        local = sum(explained([(path(i,j),va[i]) for i in range(4)]) for j in range(4))/4
        local += sum(explained([(path(i,j),vb[j]) for j in range(4)]) for i in range(4))/4
        assert actual == local


def contraction_checks():
    # A contraction in a rotated rational eigenbasis. Decompose the score
    # with this coefficient matrix under one common adaptive observation.
    rot = ((F(3,5),F(-4,5)),(F(4,5),F(3,5)))
    def conj(a,b):
        return tuple(tuple(a*rot[i][0]*rot[j][0]+b*rot[i][1]*rot[j][1]
                           for j in range(2)) for i in range(2))
    cube = list(product((-1,1),repeat=2))
    def means(M):
        sums = {}
        for u,v in product(cube,repeat=2):
            first = u[int(v[0]==1)]
            record = (v,first,u[0]*u[1] if first==1 else u[int(v[1]==1)])
            count,total = sums.get(record,(0,0))
            score = sum(u[i]*M[i][j]*v[j] for i,j in product(range(2),repeat=2))
            sums[record] = count+1,total+score
        return {r:(F(n,16),s/n) for r,(n,s) in sums.items()}
    orth = {}
    for a,b in cube:
        Q = conj(a,b)
        for i,j in product(range(2),repeat=2):
            assert sum(Q[k][i]*Q[k][j] for k in range(2)) == int(i==j)
        orth[a,b] = means(Q)
    for c,d in [(F(2,3),F(1,4)),(F(1),F(0)),(F(-1,2),F(-1,3))]:
        weights = {(a,b):(1+a*c)*(1+b*d)/4 for a,b in cube}
        assert min(weights.values()) >= 0 and sum(weights.values()) == 1
        for record,(p,m) in means(conj(c,d)).items():
            assert all(n[record][0]==p for n in orth.values())
            assert m == sum(weights[t]*orth[t][record][1] for t in cube)
            assert m*m <= sum(weights[t]*orth[t][record][1]**2 for t in cube)


if __name__ == '__main__':
    contraction_checks()
    refinement_checks()
    print('Variable-length efficiency, common envelopes and interleaved refinements: OK')
    four_cell_search()
    finite_search()
    arithmetic()
    supersets()
    fresh_packets()
    overlap_checks()
    print('Pilot-batch Gram decomposition and quadratic-moment bounds: OK')
    print('Superset replay and effective counts, adaptive fresh-packet variances: OK')
    print('Prior, Gaussian moments, score algebra, binomial bounds and rate comparison: OK')
    for case in [(2, 2, 0), (2, 2, 1), (1, 3, 2)]:
        print('d,w,r =', case, ':', protocols(*case), 'encoder/reader pairs passed replay, rectangle and information checks')
