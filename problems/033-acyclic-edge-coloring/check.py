"""Exact Presburger checks of the discharging certificate. Run with python and z3-solver."""
from fractions import Fraction as F
from itertools import combinations, combinations_with_replacement, product
from collections import defaultdict
import z3

D,d,k,n=z3.Ints('D d k n')
def rational(x):
    return z3.RealVal(str(x))

# A is constant on each of the following 12 classes, including the infinite final class.
def contribution(degree):
    if degree < 4:
        return F(0)
    if degree <= 6:
        return 1-F(7,2*degree)
    if degree <= 12:
        return 1-F(3,degree-1)
    return F(3,4)

classes=range(2,14)
def in_class(var,c):
    return var>=13 if c==13 else var==c

def check(conditions, denied, label):
    solver=z3.Solver()
    solver.add(*conditions,denied)
    answer=solver.check()
    if answer!=z3.unsat:
        raise AssertionError((label, answer, solver.model() if answer==z3.sat else None))

# A degree-3 recipient with no neighbour of degree >=7 needs two neighbours of degree 6.
triples=[a for a in combinations_with_replacement(range(2,7),3) if sum(a)-3>=14]
assert triples and all(a.count(6)>=2 for a in triples)
assert all(contribution(c)<=contribution(c+1) for c in classes)
cases=0
rules=[]
for dc in range(4,14):
    # Worst payment on an edge to a degree-3 vertex. All other non-2 edges cost no more.
    ordinary=F(0) if dc<6 else F(1,4) if dc==6 else F(1,2)
    for kc in classes:
        for relation,test in [('smaller', d<k),('equal', d==k),('larger', d>k)]:
            if (dc<kc and relation!='smaller') or (dc>kc and relation!='larger') or (dc==kc<13 and relation!='equal'):
                continue
            # k is the minimum remote degree over all n two-neighbours. An upper
            # bound for each individual transfer follows by monotonicity of A.
            if relation=='smaller':
                pay=contribution(dc)
            elif relation=='equal':
                pay=F(3,4)
            else:
                pay=F(3,2)-contribution(kc)
            floor=d-rational(ordinary)*(d-n)-rational(pay)*n
            rules.append((z3.And(in_class(d,dc),in_class(k,kc),test), floor))
            cases+=1

base=[D>=14,d>=4,d<=D,k>=2,k<=D,n>=1,n<=d,d+k>=D+2,
      z3.If(d==D,n<=k,n<=d+k-D-1)]
check(base,z3.Not(z3.Or(*(condition for condition,_ in rules))),'coverage of rate bands')
def refute_if(extra, bad, label):
    check(base+extra,z3.Or(*(z3.And(condition,bad(bound)) for condition,bound in rules)),label)

target=rational(F(7,2))
refute_if([],lambda f:f<target,'all local charges for n>0')
refute_if([d==D-1,k<=d],lambda f:f<=target,'strict at maximum D-1')
refute_if([d==D,D>=15],lambda f:f<=target,'strict at maximum D>=15')
eq_rows={(4,4),(5,5),(6,6),(7,7),(14,14)}
refute_if([d==14,D==14,z3.Not(z3.Or(*(z3.And(n==a,k==b) for a,b in eq_rows)))],
          lambda f:f<=target,'exact allowed equality rows')
for a,b in eq_rows:
    assert any(z3.is_true(z3.simplify(z3.substitute(z3.And(condition,f==target),
           (D,z3.IntVal(14)),(d,z3.IntVal(14)),(k,z3.IntVal(b)),(n,z3.IntVal(a)))))
           for condition,f in rules)
for dc in range(4,8):
    # The remote vertex w with degree 4..7 has at least one 2-neighbour.
    # At degree 7, if every other neighbour has degree <=3, Lemma 1 fails.
    if dc==7:
        assert 1+6*2<14
        assert 7-6*max(contribution(7),F(1,2))>F(7,2)
    else:
        refute_if([d==dc,D==14],lambda f:f<=target,'remote below 7 must have slack')
for dc in range(4,14):
    ordinary=F(0) if dc<6 else F(1,4) if dc==6 else F(1,2)
    bound=d*(1-rational(ordinary))
    common=[D>=14,d<=D,in_class(d,dc)]
    check(common,bound<target,'no degree-two neighbour')
    check(common+[d>=D-1],bound<=target,'strict at actual maximum when n=0')
# Low-degree senders pay zero on eligible 2-links. Recipients get exactly their deficit.
assert all(contribution(c)==0 for c in (2,3)) and 14+2-3>3
assert 2+F(3,2)==3+F(1,2)==3+2*F(1,4)==F(7,2)
print('PASS D>=14, including unbounded D: rational charge >= 7/2; rate/ordering bands:',cases)
print('PASS maximum D-1 strict; D>=15 saturated strict; D=14 equality (n,k):',sorted(eq_rows))
print('PASS remote degrees 4..7 strict at equality. Only (14,14) can survive.')

# Check the finite construction illustrating why the same charge certificate stops at D=13.
# Build the stated subdivision and its claimed 13-colouring, then check every pair is a forest.
inf=13
edges=[]
for i,j in combinations(range(14),2):
    if (i,j)==(0,inf):
        edges.append((i,j,0))
    else:
        x=(i,j)
        if j==inf:
            a,b=i,1+i%12
        else:
            a,b=j,i
        edges.extend([(i,x,a),(x,j,b)])
incident=defaultdict(list)
for u,v,c in edges:
    incident[u].append(c)
    incident[v].append(c)
assert all(len(cs)==len(set(cs)) for cs in incident.values())
for pair in combinations(range(13),2):
    parent={x:x for x in incident}
    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x
    for u,v,c in edges:
        if c in pair:
            a,b=root(u),root(v)
            assert a!=b
            parent[a]=b
for s in range(2,15):
    for r in (0,1):
        for t in range(s*(s-1)//2-r+1):
            assert 4*(2*t+r)<7*(s+t)
print('PASS D=13 illustrative construction:',len(incident),'vertices,',len(edges),'edges, 78 two-colour forests')

# Certify the local exchange table in Lemma 2 without a bound on path length.
# In a fixed colour pair every external component is a path, a cycle or an
# isolated point. Remove v,w,y,z. External paths either join two ports or end
# away from the gadget; components without ports cannot be affected. Contract
# each port-to-port path to an edge. All partial pairings below include even
# extra cases (without requiring consistency between different colour pairs).
def pairings(ports):
    if not ports:
        yield ()
        return
    a,*rest=ports
    yield from pairings(rest)
    for j,b in enumerate(rest):
        for pairs in pairings(rest[:j]+rest[j+1:]):
            yield ((a,b),)+pairs

def forest_and_connection(edges):
    parent={u:u for u in 'vwyzx'}
    def root(v):
        while v!=parent[v]: v=parent[v]
        return v
    for i,j in edges:
        a,b=root(i),root(j)
        if a==b: return False,None
        parent[b]=a
    return True,root('v')==root('w')

passed=0
for pair in combinations('abcts',2):
    before=[('v',u) for u,c in [('y','b'),('z','c')] if c in pair]
    after=[('v',u) for u,c in [('y','c'),('z','b')] if c in pair]
    added=[(u,'x') for u,c in [('v','a'),('w','b')] if c in pair]
    # v lacks exactly a; b and c already supplied by the two displayed links.
    # w lacks b,c; presence of t,s at w is free. The forced paths imply w has a.
    for extras in product((False,True),repeat=sum(c in 'ts' for c in pair)):
        w_extra=iter(extras)
        ports=[]
        for c in pair:
            if c=='a': ports.extend('wyz')
            if c in 'ts':
                ports.append('v')
                if next(w_extra): ports.append('w')
        for edges in pairings(ports):
            possible,connected=forest_and_connection(list(edges)+before)
            if not possible or 'a' in pair and any(c in pair for c in 'bc') and not connected:
                continue
            assert forest_and_connection(list(edges)+after)[0]
            assert forest_and_connection(list(edges)+after+added)[0]
            passed+=1
print('PASS swap/restore: all 10 representative colour pairs and',passed,'admissible contracted boundary matchings')
