"""Exact checks for the one-positive size bounds and counterexample search."""
from collections import Counter
from itertools import combinations, product
from math import factorial, prod
from fractions import Fraction
from profiles import profile_checks


def gap_checks(k):
    totals = {}
    for bits in product((0, 1), repeat=k - 1):
        s = frozenset({0, k} | {j for j, bit in enumerate(bits, 1) if bit})
        totals[s] = sum(prod(min(t for t in s if t >= j) for j in range(a + 1, k + 1))
                        for a in s)
    for s, total in totals.items():
        for r in set(range(1, k)) - s:
            assert total >= totals[s | {r}]
    return totals[frozenset(range(k + 1))]


def clauses(n, k):
    for vs in combinations(range(1, n + 1), k):
        for signs in product((1, -1), repeat=k):
            yield tuple(x * s for x, s in zip(vs, signs))


def false_rows(c, n):
    return sum(1 << row for row in range(1 << n)
               if all((row >> (abs(lit) - 1)) & 1 == int(lit < 0) for lit in c))


def small_minimum(n, k):
    # Include/exclude each possible clause, rejecting just a repeated positive
    # variable. 'covered' is the union of the falsifying rows of chosen clauses.
    entries = [(sum(1 << (x - 1) for x in c if x > 0), false_rows(c, n))
               for c in clauses(n, k)]
    full = (1 << (1 << n)) - 1
    best = None
    tested = 0

    def visit(i, used, covered, size):
        nonlocal best, tested
        if i == len(entries):
            tested += 1
            if covered == full and (best is None or size < best):
                best = size
            return
        pos, rows = entries[i]
        visit(i + 1, used, covered, size)
        if not used & pos:
            visit(i + 1, used | pos, covered | rows, size + 1)

    visit(0, 0, 0, 0)
    return tested, best


def witness(k, ids):
    if k == 0:
        return [()]
    xs = tuple(next(ids) for _ in range(k))
    return [xs] + [c + (-x,) for x in xs for c in witness(k - 1, ids)]


def sat(f):
    # Exhaust both restrictions of a variable unless a satisfying branch is found.
    if not f:
        return True
    c = min(f, key=len)
    if not c:
        return False
    for lit in (c[0], -c[0]):
        reduced = [tuple(x for x in d if x != -lit) for d in f if lit not in d]
        if sat(reduced):
            return True
    return False


def check_witness(k, sizes):
    f = witness(k, iter(range(1, sizes[k])))
    assert len(f) == len({frozenset(c) for c in f}) == sizes[k]
    assert all(len(c) == len({abs(x) for x in c}) == k for c in f)
    occ = Counter(x for c in f for x in c)
    vs = {abs(x) for x in occ}
    assert len(f) - len(vs) == 1
    if vs:
        assert max(occ[x] for x in vs) == 1
        assert max(occ[-x] for x in vs) == sizes[k - 1]
    assert not sat(f)
    for i in range(len(f)):
        assert sat(f[:i] + f[i + 1:])


def sink_check(k):
    # Each strict ancestor has type (negative count b, positive count k-b).
    # Clip each multiplicity to k (only the first k factors are extracted).
    # The remaining sink product and all omitted charges are underestimated.
    target = sum(factorial(k)//factorial(a) for a in range(k))
    c = sum(Fraction(1,factorial(i)) for i in range(k-2))
    discount = 1-c/k
    assert 2 <= c < 3 and Fraction(1,2) <= discount < 1
    def visit(b, pool, prefix, cost):
        if cost >= target or discount*prefix*prod(pool) >= target:
            return  # subsequent entries only increase the full sink product
        if b == k:
            assert cost + discount*prefix*prod(pool) >= target
            return
        for n in range(2 if not b else 0,k+1):
            entries = sorted(pool+[k-b]*n)
            if entries:  # otherwise this signature cannot supply k ancestors
                visit(b+1,entries[1:],prefix*entries[0],cost+(n*prefix if b else 0))
    visit(0,[],1,0)


def mixed_width_three():
    # Min product on the first b ancestors. At position i (zero based),
    # indegree <= i. Greedily use the smallest eligible positive count.
    def lower(b, pool):
        pool = pool[:]
        w = 1
        for i in range(b):
            eligible = [item for item in pool if item[0] <= i]
            if not eligible:
                return None
            item = min(eligible,key=lambda t:t[1])
            pool.remove(item)
            w *= item[1]
        return w

    def visit(b, pool, cost):
        if cost >= 32:
            return
        w = lower(b,pool)
        if b in (3,4) and w is not None:
            assert cost + (5-b)*w >= 32
        if b==4:
            return
        types = [(b,l-b) for l in (3,4) if l>b]
        choices = range(5) if w is not None else (0,)
        for counts in product(choices,repeat=len(types)):
            extra = [t for t,n in zip(types,counts) for _ in range(n)]
            visit(b+1,pool+extra,cost+(w or 0)*sum(5-i-a for i,a in extra))
    visit(0,[],0)


def split_leaves(k, g):
    ids = iter(range(1,10000))
    f = witness(k,ids)
    for x in f[0]:
        leaves = [c for c in f if -x in c and max(c)<0][:g]
        assert len(leaves)==g
        for c in leaves:
            z = next(ids)
            body = tuple(v for v in c if v!=-x)
            f.remove(c)
            f.extend([body+(z,),body+(-z,)])
    return f


def root_search(n):
    # Fix a necessary root by symmetry. Saturate with all negative clauses;
    # a satisfying row for the superset witnesses every subcase at every cap.
    cs = list(clauses(n,4))
    used = set(range(1,5))
    rows = false_rows((1,2,3,4),n)
    options = []
    for c in cs:
        pos = {x for x in c if x>0}
        if not pos:
            rows |= false_rows(c,n)
        elif used.isdisjoint(pos):
            options.append((sum(1<<x for x in pos),false_rows(c,n)))
    def visit(start, taken, covered):
        assert covered != (1<<(1<<n))-1
        return 1 + sum(visit(j+1,taken|p,covered|mask)
                       for j,(p,mask) in enumerate(options[start:],start) if not p&taken)
    return visit(0,0,rows)


def price_three(b=0, pool=(), prefix=1):
    # Minimum remaining cost, widths 3,4 and prices 3,1. At most four
    # factors of each type can be needed for the first four extractions.
    vals = []
    if b>=3:
        vals.append((3 if b==3 else 1)*prefix*prod(pool))
    if b<4:
        for s,l in product(range(5 if b<3 else 1),range(5)):
            u=sorted([*pool]+[3-b]*s+[4-b]*l)
            if u:
                vals.append((3*s+l)*prefix+price_three(b+1,u[1:],prefix*u[0]))
    return min(vals)


def tuple_checks():
    G = [4,5,6,8,8,10,13]
    L = [1]
    for k in range(1,61):
        L.append(1+k*L[-1])
        if k<4:
            continue
        g = G[k-4] if k<=10 else 2*k-6
        t = L[k-1]
        c = Fraction(L[k-2]-1,factorial(k-2))
        assert g<=factorial(k-1) and g<=2*k-2 and 2*L[k-2]+k<=t
        if k>=5:
            assert t-g >= 2**k
        for M in range(2,g):
            if c*M>=g:
                continue
            for s in range(k-1):
                if factorial(s)>M:
                    break
                u = L[s] if M==factorial(s) else M
                assert (k*u-g)*factorial(k-1)>=factorial(s+1)*t
        for e in range(1,g+1):
            if c*e<g:
                assert 2*(t+g-k*e)+(e+1)*2*L[k-2]<=4*t
    assert [1+4*(16+g) for g in (3,4)]==[77,81]
    assert 2+4*(16+4)==82 and 1+4*(42-2*9)==97
    # Signatures of two-root cones that can reach equality at width four.
    sigs = []
    def tight(b, pool, w, cost, counts):
        if b==4:
            if 2*cost+w*prod(pool)<=128:
                sigs.append(counts)
            return
        for n in range((64-cost)//w+1):
            u=sorted([*pool]+[4-b]*n)
            if u:
                tight(b+1,u[1:],w*u[0],cost+n*w,(*counts,n))
    tight(1,[4],4,0,())
    assert sigs==[(0,1,1),(0,2,0),(1,1,0)]
    assert all(2*(20-4*e)+(e+1)*10<64 for e in (1,2))
    for u,v in product(range(5),repeat=2):
        for tiles in range(min(u*v,2*u,2*v)+1):
            assert 3*(u*v-tiles)-tiles>=-4
    assert 2+4*21-1 == 1+4*(16+5) == 85
    assert 3+4*(20+Fraction(5,16))>84
    for bits in product((0,1),repeat=6):
        edges=[set(edge) for edge,bit in zip(combinations(range(4),2),bits) if bit]
        if edges and all(a&b for a,b in combinations(edges,2)):
            cap=8 if set.intersection(*edges) else 4*len(set.union(*edges))
            assert cap<16
    # The binary/unary quintet exposes G_2 exactly on the designated pair.
    tile = [(-1,-2)+c for c in witness(2,iter(range(3,7)))]
    assert len(tile)==5 and all(len(set(map(abs,c)))==4 for c in tile)
    for x,y in product((False,True),repeat=2):
        assert sat(tile+[(1 if x else -1,),(2 if y else -2,)]) == (not (x and y))
    assert all(2*(21-4*e)+(e+1)*10<64 for e in (1,2))
    assert 21-3*4==9 and 2*9+10<32 and 1+4*(16+6)==89
    # Condition on the marked partner (root 0, choice 0); the two
    # neighbors can involve at most two additional roots.
    opts=set(product(range(3),range(4)))-{(0,0)}
    for a,b in combinations(opts,2):
        rows=[(0,i,j) for i,j in product(range(4),repeat=2)]
        assert 2*sum(row[a[0]]!=a[1] and row[b[0]]!=b[1] for row in rows)>=len(rows)
    for r in range(1,9):  # larger r already has r+80>88
        for n in range(4*r+1):
            assert 2*r+176-n+max(0,2*n-4*r)>=176+(n!=2*r)
        for a in range(4*r+1):
            for b in range(2*a+1):
                low=22 if not a else max(20*a,40 if b else 0)
                assert low>=22-2*a+4*b+(a>=2)
    assert price_three()==42
    print('Root-tuple discounts and blocker budgets through width 60; price-3 cone minimum 42')


def projection_checks():
    L = [1]
    for k in range(1,201):
        L.append(1+k*L[-1])

    # The finite sufficient test in the frozen-mixed-choice theorem.
    def works(k,g,D):
        t = L[k-1]
        budget = (g-1)*factorial(k-2)//(L[k-2]-1)
        if budget and any(2*(t+g-k*e)+(e+1)*2*L[k-1-D]>4*t
                          for e in (1,budget)):
            return False
        for h in range(2,k+2):
            if k**(h-2)>budget:
                break
            if h>k:
                return False
            for s in range(k-h+1):
                M = factorial(s)
                if k**(h-2)*M>budget:
                    break
                for m in sorted({M,M+1,2*M}):  # first value of each price band
                    if k**(h-2)*m>budget:
                        break
                    units = k**(h-1)*(L[s] if m==M else 2*m if m<2*M else m)
                    if (units-g)*factorial(k-1)>=(t-k+h+s)*factorial(s+h-1):
                        continue
                    j = s+(h-1)*D
                    if j>=k-1 or 2*L[j]>units:
                        return False
        return True

    for k,g,D in ((5,9,1),(6,11,1),(7,11,1),(8,20,1),(9,22,1),(10,25,1),
                  (16,47,2),(20,63,2),(40,414,2),(100,22042,2),(200,107106,2)):
        assert works(k,g,D) and g<=factorial(k-1) and L[k-1]-g>=2**k
    for ell in range(128,1025):
        u = ell.bit_length()  # ceil(log2(ell+1))
        a = ell//(8*u)
        D = a+1
        assert 2<=a and 4*u*D<=ell and D+2<=ell
        assert 1+a*(ell+1)+a*D<=4*ell**2 < 2**ell-1
        assert 6*(4*ell**2)**D<=2**ell
    # Conditional ancestor weights on an actual tile, in all mixed outcomes.
    base = witness(2,iter(range(3,7)))
    for i,j in product(range(4),repeat=2):
        costs=[]
        for choice in base[0]:
            true={choice}
            cost=0
            for c in base:
                if i or j or not all(-x in true for x in c if x<0):
                    continue
                cost += 4 if c==base[0] else 8
                true.update(x for x in c if x>0 and c!=base[0])
            costs.append(cost)
        assert costs==([20,20] if i==j==0 else [0,0])
    print('Frozen mixed choices: finite cap tests and large-width estimates OK')


def packing_checks():
    for q in range(5,10):
        B = 23 if q==9 else 24
        C = B-1
        assert (C-16)//2<=3 and 16+8>C and C+q<32
        for e in (1,2,3):
            assert 2*(C-4*e)+(e+1)*10<64
        assert C-3*4+q+10<32
        assert 2*(C-4*4)+14<32 and 2*(C-5*4)+20<32
        bounds=[]
        for r in range(2,19):
            for n in range((0 if q<=6 else 2*r)+1):
                overlap=Fraction(n*max(0,n-7),256*(r//2))
                v=r+4*(B-Fraction((B-20)*n,16)+B*overlap)
                bounds.append(max(r+80,-(-v.numerator//v.denominator)))
        assert min(bounds)==(98 if q<=6 else 93 if q<=8 else 91)
        assert 1+4*(42-2*q)>=min(bounds)
    # Projection shortening: use disjoint A and B tags on the residuals;
    # include the four saved root tags and both residual body truth bits.
    for ny,nz in product(range(2),repeat=2):
        tags=set(range(6))-{0,3}
        for bits in product((False,True),repeat=8):
            A,B=any(bits[:3]),any(bits[3:6])
            new=any(bits[i] for i in tags) and (not ny or bits[0] or bits[6]) and (not nz or bits[3] or bits[7])
            old=any((A or y) and (B or z) and not(y and z) and
                    (not ny or not y or bits[6]) and (not nz or not z or bits[7])
                    for y,z in product((False,True),repeat=2))
            assert not new or old
    print('Cheap tuple, intersecting tile and projection bounds for caps 5..9 OK')


def main():
    if not __debug__:
        raise RuntimeError('Checks require assertions; run without -O')
    sizes = [1]
    for k in range(1, 11):
        sizes.append(1 + k * sizes[-1])
        assert gap_checks(k) == sizes[k] == sum(factorial(k) // factorial(a)
                                                for a in range(k + 1))
    assert sizes[:5] == [1, 2, 5, 16, 65]
    print('Gap inequality and closed sum: widths 1..10 OK')
    sign_formula = list(clauses(4, 4))
    assert len(sign_formula) == 16 and not sat(sign_formula)
    assert all({abs(x) for x in c} == {1, 2, 3, 4} for c in sign_formula)
    for k in range(1, 4):
        tested, best = small_minimum(4, k)
        assert best is None or best >= sizes[k]
        if k <= 2:
            assert best == sizes[k]
        print(f'4 available variables, width {k}: {tested} formulas, minimum {best}')
    for n,want in ((4,104),(5,260320)):
        assert small_minimum(n,4) == (want,None)
    print('Width 4: truth tables on 4 and 5 available variables, no counterexample')
    assert [root_search(n) for n in (6,7)] == [127,9895]
    print('Width 4: saturated rooted truth-table search on 6 and 7 variables: all satisfiable')
    assert root_search(8)==1797652
    print('Width 4 on 8 variables: 1797652 saturated rooted truth tables all satisfiable')
    tuple_checks()
    projection_checks()
    packing_checks()
    profile_checks()
    for k in range(4,9):
        sink_check(k)
        for j in range(1,k):
            c = Fraction(sizes[k-2]-1,factorial(k-2))
            assert (k-j)*sizes[j-1] >= 1+c*factorial(j-1)
        assert sizes[k-2]+factorial(k-2) <= sizes[k-1]-factorial(k-1)
        if k>=5:
            assert sizes[k-1]-2 >= 2**k
    mixed_width_three()
    for k,q in [(4,q) for q in range(10,16)]+[(5,56)]:
        t = sizes[k-1]
        f = split_leaves(k,t-q)
        occ = Counter(x for c in f for x in c)
        vs = set(map(abs,occ))
        assert len(f)==len(set(map(frozenset,f)))==1+k*(2*t-q)==len(vs)+1
        assert all(len(c)==len(set(map(abs,c)))==k for c in f)
        assert all(occ[x]==1 and occ[-x]<=q for x in vs)
        assert sum(min(c)>0 for c in f)==1 and not sat(f)
        assert all(sat(f[:i]+f[i+1:]) for i in range(len(f)))
    print('Leaf constructions including width 5, q=56: size, degrees, MU and deficiency OK')
    for k in range(5):
        check_witness(k, sizes)
    print('G_0..G_4: size, literal constraints, MU and deficiency OK; sizes', sizes[:5])


if __name__ == '__main__':
    main()
