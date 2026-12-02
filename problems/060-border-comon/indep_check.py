"""Independent exact review checks, derived from tensor entries and secant limits.
No solver modules, numerical libraries, random choices, or floating point arithmetic.
Finite searches are exhaustive ONLY in the explicitly described mask families.
Passing this program is not a machine proof of the assertions about arbitrary limits.
"""
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import reduce
from itertools import combinations, combinations_with_replacement as multis, permutations, product
from math import comb, factorial, gcd, lcm, prod


def insist(ok, label):
    if not ok:
        raise AssertionError(label)


def rank(matrix):
    """Rational rank by primitive integer row elimination (no division rounding)."""
    rows = []
    for row in matrix:
        den = lcm(*(x.denominator if isinstance(x, F) else 1 for x in row))
        v = [int(x * den) for x in row]
        if any(v):
            rows.append(v)
    if not rows:
        return 0
    r = 0
    for c in range(len(rows[0])):
        pivot = next((i for i in range(r, len(rows)) if rows[i][c]), None)
        if pivot is None:
            continue
        rows[r], rows[pivot] = rows[pivot], rows[r]
        a = rows[r][c]
        for i in range(r + 1, len(rows)):
            b = rows[i][c]
            if b:
                g = gcd(a, b)
                u, v = a // g, b // g
                rows[i] = [u*x-v*y for x, y in zip(rows[i], rows[r])]
                h = reduce(gcd, rows[i], 0)
                if h > 1:
                    rows[i] = [x//h for x in rows[i]]
        r += 1
        if r == len(rows):
            break
    return r


def rref(rows, width):
    a = [list(map(F, row)) for row in rows]
    piv = []
    for j in range(width):
        i = next((i for i in range(len(piv), len(a)) if a[i][j]), None)
        if i is None:
            continue
        k = len(piv)
        a[k], a[i] = a[i], a[k]
        z = a[k][j]
        a[k] = [v/z for v in a[k]]
        for i in range(len(a)):
            if i != k and a[i][j]:
                z = a[i][j]
                a[i] = [x-z*y for x, y in zip(a[i], a[k])]
        piv.append(j)
    return a, piv


def solve(a, b):
    n = len(a)
    rr, piv = rref([list(row)+[v] for row, v in zip(a, b)], n)
    insist(len(piv) == n, 'singular linear system')
    return [rr[i][-1] for i in range(n)]


def mm(a, b):
    return [[sum(x*y for x, y in zip(row, col)) for col in zip(*b)] for row in a]


def tr(a):
    return list(map(list, zip(*a)))


def add(a, b, scale=1):
    return [[x+scale*y for x, y in zip(r, s)] for r, s in zip(a, b)]


def tensor(support, n):
    # Reconstruct EVERY ordered entry, not just its diagonal polynomial.
    return [[[int(tuple(sorted((i,j,k))) in support) for k in range(n)]
             for j in range(n)] for i in range(n)]


def concise(t):
    return rank([[v for row in sl for v in row] for sl in t]) == len(t)


def exterior(t, p, residue=None):
    """Direct matrix of (a wedge -) tensor contraction in the middle slot.
    Residue grouping merely permutes rows/columns, and is checked entrywise.
    """
    n = len(t)
    left = [(i,j) for i in multis(range(n), p) if len(set(i)) == p for j in range(n)]
    right = [(i,k) for i in combinations(range(n), p+1) for k in range(n)]
    ri = {key: i for i, key in enumerate(right)}
    blocks = defaultdict(lambda: [[], []])
    if residue is None:
        blocks[0] = [list(range(len(right))), list(range(len(left)))]
    else:
        for r, (i,k) in enumerate(right):
            blocks[(sum(i)+k) % n][0].append(r)
        for c, (i,j) in enumerate(left):
            blocks[(sum(i)+residue-j) % n][1].append(c)
    entries = defaultdict(dict)
    for c, (indices,j) in enumerate(left):
        for a in range(n):
            if a in indices:
                continue
            target = tuple(sorted((a,)+indices))
            sign = (-1)**sum(i<a for i in indices)
            for k, value in enumerate(t[a][j]):
                if value:
                    r = ri[target,k]
                    if residue is not None:
                        insist((sum(target)+k-sum(indices)-residue+j) % n == 0,
                               'invalid residue block')
                    entries[r][c] = sign*value
    return sum(rank([[entries[r].get(c,0) for c in cc] for r in rr])
               for rr, cc in blocks.values())


def skew(a, b, c):
    # Construct from epsilon_{ijk}; works for rectangular slice matrices too.
    mats = (a,b,c)
    out = []
    for i in range(3):
        for r in range(len(a)):
            row = []
            for j in range(3):
                if i == j:
                    row.extend([0]*len(a[0]))
                else:
                    k = 3-i-j
                    sign = 1 if (i,j,k) in ((0,1,2),(1,2,0),(2,0,1)) else -1
                    row.extend(sign*x for x in mats[k][r])
            out.append(row)
    return out


def weights(table, keep, n):
    """Find a supporting rational weight, or prove none by vertex enumeration.
    Quotient out the equality space and then lineality. The remaining feasible
    polyhedron, if nonempty, is pointed, so has a vertex with q active facets.
    """
    rows = [list(Counter(m)[i] for i in range(n)) for m in keep]
    a, piv = rref(rows, n)
    free = [j for j in range(n) if j not in piv]
    null = []
    for j in free:
        v = [F(int(i==j)) for i in range(n)]
        for r, k in enumerate(piv):
            v[k] = -a[r][j]
        null.append(v)
    omitted = [m for m in table if m not in keep]
    if not omitted:
        return [F(0)]*n
    normals = [[sum(v[i] for i in m) for v in null] for m in omitted]
    if not null:
        return None
    _, columns = rref(normals, len(null))
    q = len(columns)
    if not q:
        return None
    reduced = [[r[c] for c in columns] for r in normals]
    for active in combinations(range(len(omitted)), q):
        square = [reduced[i] for i in active]
        if rank(square) != q:
            continue
        x = solve(square, [1]*q)
        if all(sum(u*v for u,v in zip(row,x)) >= 1 for row in reduced):
            w = [sum(x[k]*null[c][i] for k,c in enumerate(columns)) for i in range(n)]
            insist(all(sum(w[i] for i in m) == 0 for m in keep), 'weight equality')
            insist(all(sum(w[i] for i in m) >= 1 for m in omitted), 'weight inequality')
            return w
    return None


def isomorphic(support, templates, n):
    # Degree signatures prune the bijections, then compare full unordered tensors.
    sig = lambda s, i: tuple(sum(m.count(i)==k for m in s) for k in (1,2,3))
    src = [sig(support,i) for i in range(n)]
    for template in templates:
        dst = [sig(template,i) for i in range(n)]
        if sorted(src) != sorted(dst):
            continue
        for p in permutations(range(n)):
            if all(src[i] == dst[p[i]] for i in range(n)):
                if {tuple(sorted(p[i] for i in m)) for m in support} == template:
                    return True
    return False


def cyclic_search(n):
    residues = range(n) if n == 6 else (0,)
    totals = [0,0]+[0]*(2 if n==6 else 3)
    certificates = [0,0]
    pair_templates = []
    if n == 6:
        for bits in product((0,1), repeat=3):
            pair_templates.append({(2*i,2*i,2*i+1) for i in range(3)} |
                                  {(2*i+1,)*3 for i in range(3) if bits[i]})
    else:
        pair_templates = [set(x) for x in (
            ((0,0,0),(1,1,2),(3,3,4),(5,5,6)),
            ((0,0,0),(1,1,2),(1,3,3),(4,4,5),(4,6,6)),
            ((0,0,0),(1,1,2),(1,3,3),(1,4,5),(4,4,6)))]
    for b in residues:
        table = [m for m in multis(range(n),3) if sum(m)%n == b]
        for mask in range(1 << len(table)):
            keep = {m for i,m in enumerate(table) if mask & (1<<i)}
            totals[0] += 1
            t = tensor(keep,n)
            if not concise(t):
                continue
            totals[1] += 1
            for p in range(1,len(totals)-1):
                if exterior(t,p,b) > n*comb(n-1,p):
                    break
                totals[p+1] += 1
            else:
                w = weights(table,keep,n)
                if w is not None:
                    # Exact character orthogonality: coefficients in the group
                    # algebra of Z/n sum to n at identity and vanish otherwise.
                    for m in multis(range(n),3):
                        e = (sum(m)-b)%n
                        multiplicities = Counter((h*e)%n for h in range(n))
                        if e == 0:
                            insist(multiplicities == {0:n}, 'identity character')
                            power = sum(w[i] for i in m)
                            insist(power == 0 if m in keep else power >= 1,
                                   'Fourier limit on table')
                        else:
                            # Uniform on a nontrivial subgroup: sum of all its
                            # roots is zero, including composite n=6.
                            order = n//gcd(e,n)
                            insist(order>1 and set(multiplicities.values()) == {n//order},
                                   'nontrivial character cancellation')
                    certificates[0] += 1
                else:
                    insist(isomorphic(keep,pair_templates,n), 'uncertified cyclic survivor')
                    certificates[1] += 1
    expected = [4096,2520,188,188] if n==6 else [4096,2790,87,87,87]
    insist(totals == expected, f'cyclic {n} counts: {totals}')
    insist(certificates == ([168,20] if n==6 else [76,11]), 'cyclic certificates count')
    print(f'cyclic n={n}: counts={totals}; Fourier/block certificates={certificates}', flush=True)


def core_search(k):
    n = 5+k
    base = {(0,0,k+2),(0,1,k+3),(1,1,k+4)}
    if k == 2:
        table = [m for m in multis(range(4),3) if sum(i>=2 for i in m)>=2]
    else:
        base |= {(0,i,i) for i in range(2,5)}
        table = [(1,i,j) for i,j in multis(range(2,5),2)]+[(i,)*3 for i in range(2,5)]+[(2,3,4)]
    counts = [0,0,0]
    spans = Counter()
    for mask in range(1<<len(table)):
        support = base | {m for j,m in enumerate(table) if mask & (1<<j)}
        t = tensor(support,n)
        if not concise(t):
            continue
        counts[0] += 1
        residual = [[row[2:2+k] for row in sl[2:2+k]] for sl in t]
        if k == 2:
            span = rank([[v for row in a for v in row] for a in residual])
            spans[span] += 1
            # All 27 triples in precisely the stated chart, even for good masks.
            ranks = [rank(skew(*(add(t[i],t[3],v) for i,v in enumerate(values))))
                     for values in product((-1,0,1),repeat=3)]
            bad = max(ranks)>2*n
            insist(bad == (span==3), 'seven-variable criterion disagreement')
        else:
            insist(residual[0] == [[int(i==j) for j in range(k)] for i in range(k)], 'identity pivot')
            pair = next(((i,j) for i,j in combinations(range(1,5),2)
                         if mm(residual[i],residual[j]) != mm(residual[j],residual[i])),None)
            bad = pair is not None
            if bad:
                i,j = pair
                insist(any(rank(skew(t[0],add(t[i],t[1],v),t[j])) > 2*n
                           for v in (-1,0,1)), 'missing eight-variable exterior witness')
            else:
                # Full exact certificate of the real spectral argument: real
                # symmetric matrices, identity pivot, pairwise commutation and
                # every marked/ordinary symmetry, with no approximate eigenvectors.
                insist(all(a==tr(a) for a in residual), 'symmetric slices')
                for a,b,c in product(range(k),repeat=3):
                    insist(residual[2+c][a][b] == residual[2+a][c][b], 'marked compatibility')
        counts[2 if bad else 1] += 1
    insist(counts == ([1002,333,669] if k==2 else [1024,144,880]), f'core counts {counts}')
    if k==2:
        insist(spans == {1:12,2:321,3:669}, 'transverse span counts')
    print(f'binary-core k={k}: concise/certified/excluded={counts}; spans={dict(spans)}', flush=True)


# Sparse ordinary polynomials: monomials are SORTED lists of variable indices.
def clean(p):
    return {m:c for m,c in p.items() if c}


def pmul(p,q):
    r = defaultdict(F)
    for a,x in p.items():
        for b,y in q.items():
            r[tuple(sorted(a+b))] += x*y
    return clean(r)


def padd(p,q,c=1):
    r = defaultdict(F,p)
    for m,v in q.items():
        r[m] += c*v
    return clean(r)


def power(v,d):
    p = {():F(1)}
    linear = {(i,):F(c) for i,c in enumerate(v) if c}
    for _ in range(d):
        p = pmul(p,linear)
    return p


def derivative(p,i):
    r = {}
    for m,c in p.items():
        if i in m:
            j = m.index(i)
            r[m[:j]+m[j+1:]] = c*m.count(i)
    return clean(r)


def pdim(ps):
    keys = sorted(set().union(*(p.keys() for p in ps)))
    return rank([[p.get(m,0) for m in keys] for p in ps])


def jet_product(jets, limit):
    out = [F(1)]+[F(0)]*limit
    for poly in jets:
        out = [sum(out[i-j]*poly[j] for j in range(min(i,len(poly)-1)+1))
               for i in range(limit+1)]
    return out


def algebra_and_binary(d):
    # Recompute every monic relation tested in the claimed finite ranges.
    count = 0
    for n in (d+2,d+3):
        for rel in product((-1,0,1),repeat=n):
            # Powers are reduced by the defining monic polynomial, independently
            # of any asserted Hankel formula.
            vectors = [[int(i==j) for i in range(n)] for j in range(n)]
            for e in range(n,2*n):
                vectors.append([sum(rel[j]*vectors[e-n+j][i] for j in range(n)) for i in range(n)])
            firsts = (d+1,) if n==d+2 else (d+1,d+2)
            for first in firsts:
                for tail in ((-1,0,1) if first<n-1 else (0,)):
                    theta = [int(i==first)+tail*int(i>first) for i in range(n)]
                    moments = [sum(a*b for a,b in zip(v,theta)) for v in vectors]
                    for row in range(d):
                        insist([moments[row+e] for e in range(first-row,first-d,-1)]
                               == [1]+[0]*(d-row-1), 'first detected power minor')
            count += 1
    # Slow-growth example A=<1,u,...,u^(d+1),v>, u^(d+2)=c^(d+2), uv=cv, v²=jv.
    ell = d+2
    for c,j in product((-1,0,1),repeat=2):
        def basis_product(a,b):
            if a==b==ell:
                return j,ell
            if ell in (a,b):
                return c**(b if a==ell else a),ell
            degree = a+b
            return c**(degree-degree%ell),degree%ell
        for a,b,e in product(range(ell+1),repeat=3):
            x,i = basis_product(a,b); y,k = basis_product(i,e)
            u,h = basis_product(b,e); v,l = basis_product(a,h)
            insist(x*y==u*v and (not x*y or k==l), 'ideal algebra associativity')
        space = {0}
        for degree in range(1,d+2):
            space = {i for a in space for b in (0,1,ell) for z,i in [basis_product(a,b)] if z}
            insist(space == set(range(degree+1))|{ell}, 'slow growth')
    # Entire basis of the binary-affine space, not just one aggregate polynomial.
    vand = [[comb(d-1,i)*j**i for j in range(d)] for i in range(d)]
    insist(rank(vand)==d, 'binary spanning')
    w = [(-1)**j*comb(d+1,j) for j in range(d+2)]
    cancellation = {}
    for j in range(d+2):
        cancellation = padd(cancellation,power([1,j],d),w[j])
    insist(not cancellation, 'binary power cancellation')
    for i in range(d):
        coefficients = solve(vand,[int(i==k) for k in range(d)])
        p = {}
        for j,a in enumerate(coefficients):
            p = padd(p,power([1,j],d-1),a)
        insist(p == {(0,)*(d-1-i)+(1,)*i:F(1)}, 'binary coefficient decomposition')
        # Multiplying by any core or transverse variable is exactly the first
        # coefficient of a perturbed power, with all higher parameter degrees positive.
        for v in range(d+5):
            target = tuple(sorted((0,)*(d-1-i)+(1,)*i+(v,)))
            got = {}
            for j,a in enumerate(coefficients):
                got = padd(got,pmul(power([1,j],d-1),{(v,):F(1)}),a)
            insist(got=={target:F(1)}, 'all affine monomial first variations')
    # Twice integrate all small ternary powers and differentiate back.
    for a,b,e in product((-1,0,1),repeat=3):
        q = power([a,b,e],d-2)
        h = {}
        for mon,c in q.items():
            t = mon.count(2)
            h[tuple(sorted(mon+(2,2)))] = c/F((t+1)*(t+2))
        insist(derivative(derivative(h,2),2)==q, 'integrated rank-one Hessian')
        form = dict(h)
        for i in range(d):
            form[(0,)*(d-1-i)+(1,)*i+(3+i,)] = F(1)
        di = [derivative(form,i) for i in range(d+3)]
        sec = [derivative(p,j) for p in di for j in range(d+3)]
        want = d+2+int(any((a,b,e)))
        insist(pdim(di)==want and pdim(sec)==want, 'integrated flattening/derivative counts')
    print(f'd={d}: {count} monic relations; binary jets, ideal algebras, integrated Hessians passed', flush=True)


def conic_and_budgets():
    for d in range(3,13):
        for layer in (4,5):
            n = d+layer
            insist([r for r in range(2,n+1) if 2*r+d-2<=n]==[2,3], 'pole rank cuts')
        candidates = [(l,b) for l in range(1,d+6) for b in range(5,l+1)
                      if l>=3+b+d-3 and (d==3 or l>=2*b+d-4)]
        insist(candidates==([(8,5)] if d==3 else []), 'exceptional nonbinary quotient')
    ls = [[1,j,j*j] for j in range(8)]
    squares = [power(v,2) for v in ls]
    insist(pdim(squares)==5, 'conic quadratic span')
    insist(pdim([pmul(p,{(i,):F(1)}) for p in squares for i in range(3)])==10,
           'conic core cubic span')
    cancellation = {}
    for j,l in enumerate(ls):
        cancellation = padd(cancellation,power(l,3),(-1)**j*comb(7,j))
        insist(derivative(derivative(squares[j],0),2)==derivative(derivative(squares[j],1),1),
               'conic differential relation')
    insist(not cancellation, 'eight-cube conic cancellation')
    theta = [(-1)**j*comb(7,j) for j in range(8)]
    pairing = [[sum(theta[j]*j**(a+b) for j in range(8)) for b in range(3,8)] for a in range(5)]
    insist(rank(pairing)==5, 'conic complement pairing')
    for diagonal in ((1,0,0),(1,-1,0)):
        for m in multis(range(3),2):
            g = {m:F(1)}
            apply = lambda p,diag: sum(diag[i]*derivative(derivative(p,i),i).get((),0) for i in range(3))
            g = padd(g,{(0,0):F(1)},-apply(g,diagonal)/2)
            insist(apply(g,diagonal)==0, 'singular conic kernel')
            for scale in (2,3,5):
                diag = [F(x)+F(1,scale) for x in diagonal]
                fixed = padd(g,{(0,0):F(1)},-apply(g,diag)/(2*diag[0]))
                insist(apply(fixed,diag)==0 and all(diag), 'deformed conic kernel')
    for k in range(1,11):
        for m in range(1,12):
            allowed = [a for a in range(1,k+1)
                       if all(a+min(j,k-a)+min(m-j,k-a)<=k for j in range(m+1))]
            if m>=k:
                insist(allowed==[k], 'kernel flag invertible-pivot budget')
            if (k,m)==(3,2):
                insist(allowed==[1,3], 'quartic exceptional rank-one pivot')
    print('pole budgets, exceptional conic, conic deformation, kernel-flag dimension cuts passed', flush=True)


def marked_tests(d):
    m = d-2
    for s in range(1,d):
        t = d-s
        a = [[int(i+j==z) for j in range(t+1)] for i in range(s) for z in range(d)]
        insist(rank(a)==t+1, 'binary block rank budget')
    # Quotient radical and all first detected moments on truncated algebras.
    n = d+4
    for length in range(d+2,n+1):
        for b in range(d+1,length):
            for tail in product((-1,0,1),repeat=length-b-1):
                theta = [0]*b+[1]+list(tail)
                entry = lambda i,j: theta[i+j] if i+j<length else 0
                pairing = [[entry(i,j) if max(i,j)<length else 0 for j in range(n)] for i in range(n)]
                last = max(i for i,v in enumerate(theta) if v)
                insist(rank(pairing)==last+1, 'Frobenius quotient dimension')
                insist(rank([[entry(i,j) for j in range(b-d+1,b+1)] for i in range(d)])==d,
                       'quotient pole complement')
    # Diagonal and tangent Hessians. Tensor entries are rebuilt from parameter
    # polynomials, then every separating flattening and integrability checked.
    for h,c in product((-1,0,1), (1,-2)):
        l, v = (1,-2,h,0), (2,3,-1,h)
        for mode in ('diagonal','tangent'):
            def value(a,b,ordinary):
                if mode=='diagonal':
                    return 0 if a!=b else (c*prod(l[i] for i in ordinary) if a==0
                                             else prod((2,1,0,h)[i] for i in ordinary))
                if a==b==1:
                    return 0
                if a!=b:
                    return c*prod(l[i] for i in ordinary)
                return c*sum(v[x]*prod(l[y] for j,y in enumerate(ordinary) if j!=i)
                             for i,x in enumerate(ordinary))
            seen = {}
            for ordinary in multis(range(4),m):
                for a,b in product(range(2),repeat=2):
                    val = value(a,b,ordinary)
                    key = tuple(sorted(ordinary+(2+a,2+b)))
                    insist(seen.setdefault(key,val)==val, 'Hessian integrability')
                    if mode=='tangent':
                        jets = [[l[x],v[x]] if x!=3 else [0,h,-1] for x in ordinary]
                        eprod = [0]*(a+b)+[1]
                        coeff = jet_product(jets+[eprod],1)[1]*c
                        insist(coeff==val, 'tangent Hessian first coefficient')
            # Lift all polarized entries to actual ordinary coefficients and
            # differentiate: this checks the factorial normalization of J.
            poly = {mon:F(val*factorial(d),prod(factorial(mon.count(i)) for i in range(4)))
                    for mon,val in seen.items() if val}
            for a,b in product(range(2),repeat=2):
                actual = derivative(derivative(poly,2+a),2+b)
                for ordinary in multis(range(4),m):
                    coefficient = F(factorial(m),prod(factorial(ordinary.count(i)) for i in range(4)))
                    insist(actual.get(ordinary,0)==d*(d-1)*coefficient*value(a,b,ordinary),
                           'Hessian right-inverse coefficient')
            pivot = [[value(a,b,(0,)*m) for b in range(2)] for a in range(2)]
            determinant = pivot[0][0]*pivot[1][1]-pivot[0][1]*pivot[1][0]
            insist(determinant != 0, 'marked invertible baseline')
            inverse = [[F(pivot[1][1],determinant), F(-pivot[0][1],determinant)],
                       [F(-pivot[1][0],determinant), F(pivot[0][0],determinant)]]
            for ordinary in multis(range(4),m):
                reconstructed = pivot
                for x in ordinary:
                    sl = [[value(a,b,(x,)+(0,)*(m-1)) for b in range(2)] for a in range(2)]
                    reconstructed = mm(mm(sl,inverse),reconstructed)
                insist(reconstructed == [[value(a,b,ordinary) for b in range(2)] for a in range(2)],
                       'all marked pivot products')
            for split in range(m+1):
                rows = [[value(a,b,q+r) for b in range(2) for r in multis(range(4),m-split)]
                        for a in range(2) for q in multis(range(4),split)]
                insist(rank(rows)==2, 'marked rank-two flattening')
    # Split monogenic algebras using exact interpolation; expand each ordered
    # coefficient as a Laurent monomial and compare its constant term.
    for k in range(2,6):
        nodes = list(range(1,k+1))
        vand = [[a**i for a in nodes] for i in range(k)]
        lam = solve(vand,[int(i==k-1) for i in range(k)])
        for bpower in (None,0,1,2):
            for i,j in multis(range(k),2):
                for ordinary in multis(range(k+2),m):
                    inputs = (i+2,j+2)+ordinary
                    transverse = sum(x>=2 for x in ordinary)
                    degree = sum(x if x<2 else x-2 for x in inputs)
                    bdeg = 1 if bpower is None else bpower
                    exponent = degree+bdeg*transverse-(k-1)
                    coefficient = sum(w*a**(degree+(bpower or 0)*transverse) for a,w in zip(nodes,lam))
                    target = int(degree+(bpower or 0)*transverse==k-1 and not (bpower is None and transverse))
                    insist(exponent>=0 or coefficient==0, 'monogenic Laurent pole cancellation')
                    insist((coefficient if exponent==0 else 0)==target, 'monogenic marked limit')
    print(f'd={d}: marked budgets, radicals, all Hessian entries/flattenings and cyclic splitting passed', flush=True)


def flags_and_three_slices():
    binary_x = [[1,0],[0,1],[0,0]]
    binary_y = [[0,0],[1,0],[0,1]]
    insist(rank(skew(binary_x,binary_y,[[0,0]]*3))==5, 'cubic exterior binary block')
    insist(rank(skew([[1,0],[0,0]],[[0,1],[1,0]],[[0,0],[0,1]]))==6,
           'three independent symmetric two-by-two slices')
    # Polarize polynomial matrix examples using coefficients, not derivatives
    # of sampled matrices. Multiplication by m! is a harmless common scale.
    for m in range(2,7):
        for kind in ('linear','curve','plane','invertible'):
            if kind=='curve' and m<4:
                continue
            def entry(i,j,q):
                if kind=='linear':
                    mon = (i,j)+(0,)*(m-2)
                elif kind=='curve':
                    mon = (1,)*(i+j)+(0,)*(m-i-j)
                elif kind=='plane':
                    if (i==0)==(j==0):
                        return 0
                    mon = (max(i,j)-1,)+(0,)*(m-1)
                else:
                    if i!=j:
                        return 0
                    mon = (0,)*m
                return prod(factorial(q.count(a)) for a in range(3)) if sorted(q)==sorted(mon) else 0
            rr = []
            for j in range(m+1):
                rr.append(rank([[entry(a,b,q+(0,)*(m-j)) for b in range(3) for q in multis(range(3),j)]
                                for a in range(3)]))
            expected = {'linear':[1]+[3]*m, 'curve':[1,2]+[3]*(m-1),
                        'plane':[2]+[3]*m, 'invertible':[3]*(m+1)}[kind]
            insist(rr==expected, 'polarized kernel flag')
            for j in range(m+1):
                mat = [[entry(a,b,q+r) for b in range(3) for r in multis(range(3),m-j)]
                       for a in range(3) for q in multis(range(3),j)]
                insist(rank(mat)>=rr[j]+rr[m-j]-rr[0], 'two off-diagonal rank bound')
    B = [[0,1,0],[1,0,0],[0,0,1]]
    C = [[0,1,0],[0,0,0],[0,0,1]]
    N = [[0,1,0],[0,0,0],[0,0,0]]
    v = [[0],[1],[1]]
    insist(mm(B,C)==mm(tr(C),B) and add(C,mm(C,C),-1)==N, 'cyclic enlargement self-adjointness')
    insist(rank(tr([list(x[0] for x in col) for col in (v,mm(C,v),mm(C,mm(C,v)))]))==3,
           'enlarged cyclic orbit')
    # Determinant by the permutation definition, including every pencil coefficient.
    det = lambda a: sum((-1)**sum(p[i]>p[j] for i in range(3) for j in range(i+1,3))*
                        prod(a[i][p[i]] for i in range(3)) for p in permutations(range(3)))
    for a,b,c,e,f,g in product((-1,0,1),repeat=6):
        mat = [[a,b,c],[b,e,f],[c,f,g]]
        for t in (-1,1,2):
            pencil = add([[0,1,0],[1,0,0],[0,0,0]],mat,t)
            insist(det(pencil)==-g*t+2*(c*f-b*g)*t*t+det(mat)*t**3, 'singular pencil determinant')
    for qt,st in product((-1,0,1),repeat=2):
        q, s, p = [1,-2,qt,0,0], [2,3,st,0,0], [-3,1,2,0,0]
        for i,j in multis(range(3),2):
            for x in range(5):
                # Construct all three compatible pairs as polynomial jets.
                pairs = [([[1],[0,1],[0]], [[z] for z in q[:3]]+[[0,qt],[0]]),
                         ([[1],[0],[0,1]], [[z] for z in s[:3]]+[[0],[0,st]]),
                         ([[1],[0],[0]], [[-u-v,w] for u,v,w in zip(q,s,p)])]
                coeffs = [sum(jet_product([e[i],e[j],l[x]],3)[a] for e,l in pairs) for a in range(4)]
                target = ((p[:3]+[qt,st])[x] if i==j==0 else q[x] if (i,j)==(0,1)
                          else s[x] if (i,j)==(0,2) else 0)
                insist(coeffs[0]==0 and coeffs[1]==target, 'singular three-cube jet')
    # Pair/triple block degenerations used by the non-Fourier survivors.
    # variable 3 is the parameter: substitute A +/- t C + t² B explicitly.
    for sign in (-1,1):
        linear = {(0,):F(1),(2,3):F(sign),(1,3,3):F(1)}
        cube = pmul(pmul(linear,linear),linear)
        if sign==-1:
            combined = cube
        else:
            combined = padd(combined,cube)
    combined = padd(combined,power([1],3),-2)
    low = {tuple(i for i in mon if i!=3):c/2 for mon,c in combined.items() if mon.count(3)==2}
    insist(low=={(0,0,1):3,(0,2,2):3} and all(mon.count(3)>=2 for mon in combined), 'triple block cube limit')
    insist(padd(power([1,1],3),power([-1,1],3)) == {(0,0,1):6,(1,1,1):2}, 'binary block exact sum')
    difference = padd(pmul(pmul({(0,):F(1),(1,2):F(1)},
                               {(0,):F(1),(1,2):F(1)}),
                          {(0,):F(1),(1,2):F(1)}), power([1],3), -1)
    insist(all(mon.count(2)>=1 for mon in difference) and
           {tuple(i for i in mon if i!=2):c for mon,c in difference.items() if mon.count(2)==1}
           == {(0,0,1):3}, 'binary first-difference limit')
    print('polarized kernel flags, cyclic enlargement, singular pencils and all three-cube jets passed', flush=True)


def quartics():
    for k in range(1,8):
        for b in range(k+1):
            u = [[int(i==j and i<b) for j in range(k)] for i in range(k)]
            v = [[(i+1)*(j+1) if i<b and j<b else i+j+1 if i<b or i==j else 0
                  for j in range(k)] for i in range(k)]
            insist(rank([r+s for r,s in zip(u,v)])==k, 'quartic pair full row rank')
            insist(mm(u,tr(v))==mm(v,tr(u)), 'quartic isotropic pair')
            gram = mm(u+v,tr(u+v))
            insist(rank(gram)==k, 'quartic Gram rank')
            for t in (1,2):
                ut = add(u,v,t)
                insist(rank(ut)==k and mm(ut,tr(v))==mm(v,tr(ut)), 'quartic invertible perturbation')
        # Reconstruct a quartic whose transverse Hessian is the Gram pencil,
        # and inspect each Laurent coefficient of the k explicit powers.
        u = [[1+int(i==j) for j in range(k)] for i in range(k)]
        v = [[j*x for j,x in enumerate(row)] for row in u]
        moments = (mm(u,tr(u)),mm(u,tr(v)),mm(v,tr(v)))
        for i,j in multis(range(k),2):
            for a,b in multis(range(k+2),2):
                exponent = int(a>=2)+int(b>=2)
                val = sum(u[i][p]*u[j][p]*([1,p]+[row[p] for row in u])[a]*
                          ([1,p]+[row[p] for row in u])[b] for p in range(k))
                target = 0 if exponent else moments[a+b][i][j]
                insist((val if exponent==0 else 0)==target, 'quartic k-power marked limit')
    print('quartic block rank/factor perturbations and all k-power lift coefficients, k=1..7, passed', flush=True)


def main():
    print('Independent exact audit; finite families are not all complex tensors.', flush=True)
    cyclic_search(6)
    cyclic_search(7)
    core_search(2)
    core_search(3)
    conic_and_budgets()
    for d in range(3,7):
        algebra_and_binary(d)
        marked_tests(d)
    flags_and_three_slices()
    quartics()
    print('PASS: every independently recomputed finite claim survived. General proof reviewed separately.', flush=True)


if __name__ == '__main__':
    main()
