"""Tables in §§2–5 computed from the Petersen graph, with all 30 x 30 boundaries."""
from fractions import Fraction
from itertools import combinations, combinations_with_replacement as multisets, permutations, product
from functools import cache

vertices = list(map(frozenset, combinations(range(1, 6), 2)))
arcs = [(u,v) for u in vertices for v in vertices if not u & v]
universe = (1 << len(arcs)) - 1
arc_id = {edge:i for i,edge in enumerate(arcs)}
def mask(indices):
    return sum(1 << i for i in set(indices))

def elements(bits):
    while bits:
        low = bits & -bits
        yield low.bit_length() - 1
        bits -= low

# States are directed walk edges. Advance all endpoints synchronously then reverse.
walk = [{i} for i in range(30)]
walk_next = [{j for j,(a,b) in enumerate(arcs) if a==v and b!=u} for u,v in arcs]
U = []
for distance in range(9):
    U.append([mask(arc_id[(arcs[j][1],arcs[j][0])] for j in ends) for ends in walk])
    walk = [set.union(*(walk_next[j] for j in ends)) for ends in walk]

listed = [[21],[11,20],[4,7,13,16],[3,6,12,15,25,26,28,29],
          [1,2,5,8,9,10,14,17,18,19,25,26,28,29],
          [0,11,20,25,26,28,29],[1,2],[21],[]]
widths = [1,2,4,8,14,23,28,29,30]
for t,rows in enumerate(U):
    assert rows[0] == (mask(listed[t]) ^ (universe if t>=5 else 0))
    assert {x.bit_count() for x in rows} == {widths[t]}
    assert all(((rows[i]>>j)&1)==((rows[j]>>i)&1) for i,j in product(range(30),repeat=2))
local = [x for v in vertices for x in permutations(i for i,(start,_) in enumerate(arcs) if start==v)]
assert len(local)==60
assert all(sum(row[pos]==i for row in local)==2 for i in range(30) for pos in range(3))

# Distinct acceptable sets at the third arm; keeping every boundary pair, not just orbit reps.
@cache
def remaining(A,B):
    return mask(c for a,b,c in local if A>>a&1 and B>>b&1)

@cache
def propagated(t,S):
    out=0
    for i in elements(S):
        out |= U[t][i]
    return out

@cache
def boundaries(p,q):
    return {remaining(A,B) for A,B in product(U[p],U[q])}

@cache
def minimum(r,p,q):
    return min(propagated(r,s).bit_count() for s in boundaries(p,q))

table=[[0,0,0,0,0,0,0,1],[0,0,0,0,0,2,3],[0,0,0,4,6,7],[0,4,8,12,12],[5,15,21,21],[18,26,26],[27,28],[28]]
assert [[minimum(0,p,q) for q in range(p,8)] for p in range(8)]==table
print('terminal directions / all ordered boundary pairs:',len(arcs), len(arcs)**2)
print('walk widths and 36 minima:', widths, table)
high=set(row for row in multisets(range(8),3) if sum(row)>=12)
assert len(high)==50
for anchor,expected in zip([(1,6,7),(2,5,6),(3,4,5)],[13,13,9]):
    gone={row for row in high if all(b>=a for a,b in zip(anchor,row))}
    assert len(gone)==expected and all(minimum(*row)==30 for row in gone)
    high-=gone
assert sorted((r,p,q,30-minimum(r,p,q)) for r,p,q in high)==[
 (0,5,7,4),(0,6,6,3),(0,6,7,2),(0,7,7,2),(1,4,7,6),(1,5,6,3),(1,5,7,1),(1,6,6,1),
 (2,3,7,4),(2,4,6,1),(2,4,7,1),(2,5,5,1),(3,3,6,1),(3,3,7,1),(4,4,4,6)]
reps=[0,1,3,4,5,9,11,21,22,24,25]
stab=[dict(zip(range(1,6),perm)) for perm in permutations(range(1,6))
      if {perm[0],perm[1]}=={1,2} and {perm[2],perm[3]}=={3,4}]
def orbit(i):
    return {arc_id[tuple(frozenset(p[x] for x in s) for s in arcs[i])] for p in stab}
assert sorted(set.union(*(orbit(i) for i in reps)))==list(range(30)) and sum(map(lambda i:len(orbit(i)),reps))==30
assert [list(elements(universe ^ propagated(4,remaining(U[4][0],U[4][f])))) for f in reps]==[
 [0,11,20,21,24,27],[],[],[],[],[],[0,11,20],[0,21],[22],[0],[]]
branch444={propagated(4,s) for s in boundaries(4,4)}
for s in branch444:
    ends={arcs[i][1] for i in elements(universe ^ s)}
    assert any(ends<=set(pair) for pair in arcs)
assert min(remaining(s,a).bit_count() for s,a in product(branch444,U[7]))>=28
assert all(remaining(s,t)&a for s,t,a in product(branch444,branch444,U[2]))
assert [minimum(4,p,q) for p,q in [(1,6),(2,5),(3,4)]]==[23,27,24]
def allowed444(u,v):
    p,q=sorted((u,v))
    return p==0 or p==1 and q<=5 or p==2 and q<=4 or p==q==3

choices=[[(1,4),(3,2)],[(1,6),(2,1)],[(1,4),(2,1)],[(1,1)],[(1,6)]]
for r,p,q in high:
    if (r,p,q)==(4,4,4):
        continue
    amount=Fraction(r+p+q-11,(r,p,q).count(r))
    assert any(amount<=c and 30-minimum(r,p,q)<=b for c,b in choices[r])
for p,q in multisets(range(8),2):
    if not allowed444(p,q):
        assert minimum(4,p,q)>=23
def accepts(r,b,p,q):
    return minimum(0,p,q)<=b and (r!=4 or allowed444(p,q))
single=[]
for r,entries in enumerate(choices):
    row=[]
    for c,b in entries:
        types=[(p,q) for p,q in multisets(range(8),2) if accepts(r,b,p,q)]
        row.append(max(r+p+q for p,q in types))
        for p,q in types:
            assert r+p+q<=11 and (r+p+q+c<=11 or (r,p,q,c)==(4,0,7,1))
    single.append(row)
assert single==[[8,7],[9,8],[10,9],[10],[11]]
two=[]
for r in range(5):
    row=[]
    for s in range(r,5):
        values=[]
        for (c,b),(d,e),t in product(choices[r],choices[s],range(8)):
            if widths[t]<=b+e and accepts(r,b,s,t) and accepts(s,e,r,t):
                load=r+s+t+c+d
                assert load<=11 or (r,s,t)==(4,4,2)
                values.append(load)
        row.append(max(values))
    two.append(row)
assert two==[[8,8,8,8,10],[7,8,8,10],[9,9,11],[9,11],[12]]
assert 3*max(b for row in choices for c,b in row)<30
assert 2+1/(1+Fraction(11,2))==Fraction(28,13)==Fraction(2*28,28-2)
print('high types: 50 = 13 + 13 + 9 + 15; 444 boundary sets:',len(branch444))
print('one / two sending arms:', single,two)
print('PASS all loads <= 11 after the checked 244 reduction; density 28/13, planar girth 28')
