"""Exact split-tree frontier; verify the realizing clauses and the two-by-two lift search."""
from itertools import product
from collections import Counter
from functools import cache


def pad(v, budget):
    return tuple(max(x - budget, y) for x, y in zip(v, v[1:] + (0,)))


def leq(a, b):
    return all(x <= y for x, y in zip(a, b))


def frontier(k, q, limit):
    levels = [[]]
    rules = {}
    for m in range(1, limit + 1):
        cand = {tuple(range(k, 0, -1)): None} if m == 1 else {}
        for i in range(1, m):
            for a in levels[i]:
                for b in levels[m-i]:
                    v = tuple(x+y for x, y in zip(pad(a, 1), pad(b, q)))
                    cand[v] = (a, b)
        levels.append([])
        for v in sorted(cand):  # any same-cost dominator is earlier
            if not any(leq(a, v) for a in rules):
                rules[v] = m, cand[v]
                levels[m].append(v)
        if (0,)*k in rules:
            return rules
    raise AssertionError('no empty stairway within the size limit')


def tag(f, lit, budget, k):
    changed = sorted((i for i,c in enumerate(f) if len(c) < k), key=lambda i: len(f[i]))[:budget]
    for i in changed:
        f[i] += (lit,)
    return changed


def realize(v, rules, k, q, ids):
    """Return clauses, falsifying decision paths, and deletion witnesses (sets of true vars)."""
    _, rule = rules[v]
    if rule is None:
        return [()], [()], [set()]
    x = next(ids)
    a, pa, sa = realize(rule[0], rules, k, q, ids)
    b, pb, sb = realize(rule[1], rules, k, q, ids)
    ia = tag(a, x, 1, k)[0]
    ib = tag(b, -x, q, k)[0]
    return (a+b, [p+(x,) for p in pa]+[p+(-x,) for p in pb],
            [s|sb[ib] for s in sa]+[sa[ia]|s|{x} for s in sb])


def checked_formula(v, rules, k, q):
    n = rules[v][0]-1
    f, paths, rows = realize(v, rules, k, q, iter(range(1,n+1)))
    assert len(f) == len(set(map(frozenset,f))) == n+1
    occ = Counter(x for c in f for x in c)
    for x in range(1,n+1):
        assert occ[x] == 1 and 1 <= occ[-x] <= q
    assert tuple(sum(max(0,k-len(c)-t) for c in f) for t in range(k)) == v
    # Disjoint partial falsifying assignments covering the truth table.
    cubes = list(map(set,paths))
    for i,(p,c) in enumerate(zip(cubes,f)):
        assert set(c) <= p and len(c) == len(set(map(abs,c))) <= k
        assert not any(-x in p for x in p)
        assert all(any(-x in r for x in p) for r in cubes[:i])
    assert sum(1 << (n-len(p)) for p in cubes) == 1 << n
    for i,s in enumerate(rows):
        assert all(any((x>0) == (abs(x) in s) for x in c) == (j!=i) for j,c in enumerate(f))
    return f


def grid_search(q, rules):
    # Each slot has two external literals. Validate its local truth table by
    # projection: a proper subset of the checked MU base is satisfiable.
    base = {}
    def slot(i,j):
        v = next(v for v in rules if not pad(pad(v,i),j)[0])
        if v not in base:
            base[v] = checked_formula(v, rules, 4, q)
        f = base[v][:]
        x = len(f)+1
        tag(f,x,i,4)
        tag(f,x+1,j,4)
        assert all(len(c)==len(set(map(abs,c)))==4 for c in f)
        uses = [sum(lit in c for c in f) for lit in (x,x+1)]
        assert uses[0]<=i and uses[1]<=j
        # Satisfying root rows are exactly those that satisfy at least one used tag.
        return len(f), tuple(bool(u) for u in uses)

    def truth(lits, used):
        return sum(1<<r for r in range(16) if any(on and ((lit>0)==bool(r & (1<<(abs(lit)-1))))
                                                   for lit,on in zip(lits,used)))
    p, used = slot(1,1)
    roots = truth((1,2),used) & truth((3,4),used)
    cells = [[slot(i,j) for j in range(q+1)] for i in range(q+1)]
    def cell(s,t,i,j):
        n, used = cells[i][j]
        return n, truth((-s,-t),used)
    lookup = {(s,t):[[cell(s,t,i,j) for j in range(q+1)] for i in range(q+1)]
              for s in (1,2) for t in (3,4)}
    best = None
    for a,b,x,y in product(range(q+1),repeat=4):
        n1,m1 = lookup[1,3][a][x]
        n2,m2 = lookup[1,4][q-a][y]
        n3,m3 = lookup[2,3][b][q-x]
        n4,m4 = lookup[2,4][q-b][q-y]
        assert roots & m1 & m2 & m3 & m4 == 0
        size = 2*p+n1+n2+n3+n4
        best = size if best is None else min(size,best)
    # Two full-width roots. Exhaust one row's allocations, giving each
    # column variable its entire budget anew in every row (a relaxation).
    if q<=13:
        single = cells[q][0][0]
        v = [0]*(q+1)
        row = [0]
        for _ in range(4):
            v = [min(v[b-i]+cells[i][q][0] for i in range(b+1)) for b in range(q+1)]
            row.append(v[q])
        bound = min(2+(8-p-l)*single+max(p*row[l],l*row[p])
                    for p,l in product(range(1,5),repeat=2))
        assert bound == [407,217,152,126,108,100,95,90,86][q-5]
        assert bound > rules[(0,)*4][0]
    return best


def nested_grids(q, rules, limit):
    # Keep every nondominated (size, profile), not only the first zero.
    def prune(items):
        out=[]
        for cost,v in sorted(set(items)):
            if not any(leq(u,v) for _,u in out):
                out.append((cost,v))
        return out

    def combine(a,b):
        return prune((m+n,tuple(x+y for x,y in zip(u,v)))
                     for m,u in a for n,v in b if m+n<=limit)

    bases=[(rules[v][0],v,checked_formula(v,rules,4,q)) for v in rules]
    @cache
    def slot(budgets):
        result=[]
        for m,u,f in bases:
            g=f[:]
            for i,b in enumerate(budgets,m+1):
                tag(g,i,b,4)
                assert sum(i in c for c in g)<=b
                u=pad(u,b)
            assert all(len(c)==len(set(map(abs,c)))<=4 for c in g)
            assert u==tuple(sum(max(0,4-len(c)-j) for c in g) for j in range(4))
            result.append((m,u))
        return prune(result)

    @cache
    def side(p,c):
        a=slot((1,)*(p+c))
        for _ in range(c):
            a=combine(a,slot((q,)))
        return a

    @cache
    def row(cols,b):
        if len(cols)==1:
            return slot((b,cols[0]))
        return prune(w for i in range(b+1) for w in combine(
            slot((i,cols[0])),row(cols[1:],b-i)))

    @cache
    def grid(p,l,j):
        # Couple all rows at column 1, renewing other columns in each row.
        if p==1:
            return row((j,)+(q,)*(l-1),q)
        return prune(w for i in range(j+1) for w in combine(
            row((i,)+(q,)*(l-1),q),grid(p-1,l,j-i)))

    for p in range(1,5):
        for l in range(p,5):
            if p==l==2:
                cells=prune(w for i,j in product(range(q+1),repeat=2)
                            for w in combine(row((i,j),q),row((q-i,q-j),q)))
            else:
                cells=grid(p,l,q)
            for c,d in product(range(5-p),range(5-l)):
                # Check the defining outer CNF on its actual truth rows.
                x=tuple(range(1,1+p+c)); y=tuple(range(1+p+c,1+p+c+l+d))
                outer=[x,y]+[(-i,) for i in x[p:]+y[l:]]+[(-i,-j) for i in x[:p] for j in y[:l]]
                for bits in product((False,True),repeat=p+c+l+d):
                    assert any(all(bits[abs(t)-1]!=(t>0) for t in clause) for clause in outer)
                for m,v in combine(cells,combine(side(p,c),side(l,d))):
                    assert any(n<=m and leq(u,v) for n,u,_ in bases), (q,p,l,c,d,m,v)
    print(f'width 4, q={q}: all two-root grid profiles dominated; nested closure OK')


def profile_checks():
    expected = [373,197,137,113,97,89,85,81,77,73,69,65]
    grids = [558,250,182,150,126,110,106,102,98,94,90]
    for q, target in enumerate(expected,5):
        rules = frontier(4,q,target)
        witness = checked_formula((0,)*4, rules, 4,q)
        assert len(witness) == target
        if q<=9:
            nested_grids(q,rules,target)
        if q==9:
            assert sum(min(c)>0 for c in witness)==1
        if q<16:
            best = grid_search(q,rules)
            assert best == grids[q-5] and best >= target
            print(f'width 4, q={q}: MU(1) optimum {target}, grid minimum {best}')
