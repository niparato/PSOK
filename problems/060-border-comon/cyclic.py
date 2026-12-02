"""Six-variable cubics with binary entries on one cyclic addition table."""
from itertools import combinations_with_replacement, combinations, permutations
from math import gcd


def rank(rows):
    piv = {}
    for row in rows:
        r = list(row)
        for j in range(len(r)):
            x = r[j]
            if not x:
                continue
            if j not in piv:
                piv[j] = r
                break
            p = piv[j]
            y = p[j]
            r = [y*a-x*b for a,b in zip(r,p)]
            g = gcd(*r)
            if g > 1:
                r = [v//g for v in r]
    return len(piv)


def koszul(triples, p):
    # e_I (wedge p) times dual e_j maps to sum F_ijk (e_i wedge e_I) times e_k.
    rows = list(combinations(range(6), p+1))
    rows = [(J,k) for J in rows for k in range(6)]
    by_degree = {}
    for I in combinations(range(6), p):
        for j in range(6):
            col = {}
            for i,jj,k in triples:
                if j == jj and i not in I:
                    key = tuple(sorted((i,)+I)), k
                    col[key] = (-1)**sum(a<i for a in I)
            if col:
                deg, = {(sum(J)+k)%6 for J,k in col}
                by_degree.setdefault(deg, []).append(col)
    return sum(rank([[c.get(row,0) for row in rows if (sum(row[0])+row[1])%6 == deg]
                     for c in cols]) for deg,cols in by_degree.items())


def search():
    survivors=[]
    counts=[0]*4
    for residue in range(6):
        table=[m for m in combinations_with_replacement(range(6),3) if sum(m)%6==residue]
        for bits in range(1<<len(table)):
            keep=[m for j,m in enumerate(table) if bits>>j&1]
            counts[0]+=1
            triples=set(t for m in keep for t in permutations(m))
            if rank([[int((i,j,k) in triples) for j in range(6) for k in range(6)] for i in range(6)])<6:
                continue
            counts[1]+=1
            if koszul(triples,1)>30: continue
            counts[2]+=1
            if koszul(triples,2)>60: continue
            counts[3]+=1
            survivors.append((residue,tuple(keep)))
    print('cyclic masks, concise, pass wedge 1, pass wedge 2:',counts)
    if counts != [4096,2520,188,188]: raise AssertionError('cyclic enumeration counts')
    return survivors

def weight_certificate(table,keep,n):
    from fractions import Fraction as Q
    # Eliminate equality rows first. Then use Fourier-Motzkin and back substitute.
    eq=[[m.count(i) for i in range(n)]+[0] for m in keep]
    ge=[[m.count(i) for i in range(n)]+[-1] for m in table if m not in keep]
    def shrink(rows):
        unique={tuple(v//g for v in r) for r in rows if (g:=gcd(*r))}
        return list(map(list,unique))
    steps=[]
    for j in reversed(range(n)):
        steps.append((eq,ge))
        pivot=next((r for r in eq if r[j]),None)
        if pivot:
            p=pivot if pivot[j]>0 else [-v for v in pivot]
            def project(r): return [p[j]*x-r[j]*y for x,y in zip(r,p)]
            eq,ge=shrink(map(project,eq)),shrink(map(project,ge))
        else:
            lo=[r for r in ge if r[j]>0]; hi=[r for r in ge if r[j]<0]
            ge=shrink([r for r in ge if not r[j]]+
                      [[a[j]*y-b[j]*x for x,y in zip(a,b)] for a in lo for b in hi])
    if any(r[-1] for r in eq) or any(r[-1]<0 for r in ge): return None
    w=[]
    for j,(eq,ge) in enumerate(reversed(steps)):
        def bound(r): return Q(-r[-1]-sum(a*b for a,b in zip(r,w)),r[j])
        vals=[bound(r) for r in eq if r[j]]
        lo=[bound(r) for r in ge if r[j]>0]; hi=[bound(r) for r in ge if r[j]<0]
        w.append(vals[0] if vals else max(lo) if lo else min(hi) if hi else Q(0))
    if not all((sum(w[i] for i in m)==0 if m in keep else sum(w[i] for i in m)>=1) for m in table):
        raise AssertionError('invalid weights')
    return w

def check_cyclic():
    pairs=0
    # Exact coefficient sums for the six Fourier cubes in Z[z]/(z^2-z+1).
    roots=[(1,0)]
    for _ in range(6):
        a,b=roots[-1]; roots.append((-b,a+b))
    if roots[-1]!=roots[0]: raise AssertionError('root order')
    for r,k in search():
        table=[m for m in combinations_with_replacement(range(6),3) if sum(m)%6==r]
        w=weight_certificate(table,k,6)
        if w is not None:
            for m in combinations_with_replacement(range(6),3):
                coeff=tuple(map(sum,zip(*(roots[h*(sum(m)-r)%6] for h in range(6)))))
                exponent=sum(w[i] for i in m)
                if coeff!=(0,0) and exponent<0: raise AssertionError('pole')
                limit=coeff if exponent==0 else (0,0)
                if limit!=(6*int(m in k),0): raise AssertionError('incorrect Fourier limit')
            continue
        blocks=[set(m) for m in k if len(set(m))==2]
        if (len(blocks)!=3 or len(set.union(*blocks))!=6 or
                any(not any(set(m)<=b for b in blocks) for m in k)):
            raise AssertionError('missing binary-block certificate')
        for b in blocks:
            mixed, = [m for m in k if set(m)==b]
            a, = [i for i in b if mixed.count(i)==2]
            y, = b-{a}
            # 3 a^2 y is tangent to a^3; adding y^3 gives ((y+a)^3+(y-a)^3)/2.
            if set(m for m in k if set(m)<=b) not in ({mixed},{mixed,(y,y,y)}):
                raise AssertionError('unrecognized binary cubic')
        pairs+=1
    if pairs!=20: raise AssertionError('certificate counts')
    print('All 188 survivors certified: 168 cyclic face limits, 20 binary block sums.')
