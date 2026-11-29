"""Exhaust the four-colour path gadgets; check the charge table by integer arithmetic."""
from fractions import Fraction as F
from itertools import product
from functools import cache
import z3

P=range(4)
def distance_two(word):
    return all(word[i]!=word[j] for j in range(len(word)) for i in range(max(0,j-2),j))

@cache
def options(length,A,B):
    return [w for w in product(P,repeat=length) if distance_two((A,)+w+(B,))]

def odd(word):
    return {c for c in P if word.count(c)%2}

def ordinary(length,A,B,F):
    return {w[0] for w in options(length,A,B) if w[-1]!=F}

for A,B,Fb in product(P,repeat=3):
    if B==Fb: continue
    for length in (1,2,3):
        normal=ordinary(length,A,B,Fb)
        assert bool(normal)==(length!=1 or A!=B)
        if length==3 and A!=Fb:
            assert normal==set(P)-{A}
        if length==2 and A in (B,Fb):
            assert len(normal)>=2
    for z in P:
        if z!=B:
            pool={w[0] for w in options(3,A,B) if w[-1]==z}
            assert pool
            if z==A: assert pool==set(P)-{A}
            if A==B: assert pool==set(P)-{A,z}
        if z not in (A,B):
            pool={w[0] for w in options(2,A,B) if w[-1]==z}
            assert pool and (A!=B or len(pool)>=2)
    # All four-degree-two consecutive chains with two protected endpoints.
    for Fa in set(P)-{A}:
        assert any(w[0]!=Fa and w[-1]!=Fb for w in options(4,A,B))
    assert any(w[-1]!=Fb for w in options(2,A,B))
# Small cycles, rooted cycles, arbitrary joins of the cyclic words 012 and 0123.
for m in (3,4):
    for A,Fa in product(P,repeat=2):
        if A==Fa: continue
        assert any(w[0]!=Fa and w[-1]!=Fa and w[0]!=w[-1]
                   for w in options(m-1,A,A))
for before,after in product(((0,1,2),(0,1,2,3)),repeat=2):
    assert distance_two(before+after)
# Parity is a bit vector. A single new colour can destroy the odd witness
# set in at most one way, independently of the previous number of neighbours.
for parity in range(16):
    assert sum((parity^(1<<i))==0 for i in P)<=1
for A,B,z in product(P,repeat=3):
    if not (z==A!=B or A==B!=z): continue
    for prior in product(set(P)-{A},repeat=3):
        assert any(w[-1]==z and odd(prior+(w[0],)) for w in options(3,A,B))
print('PASS four-colour ordinary/fixed-end path tables, four-internal-vertex reductions, rooted cycles, parity at equality')

# Check the centre-colour constraints for every independent external restriction;
# repeated external endpoints only equate some of these restrictions.
boundaries=[(b,f) for b,f in product(P,repeat=2) if b!=f]
for n0 in (0,1):
    for n1 in range(3-2*n0):
        for terms in product(boundaries,repeat=n0+n1+1):
            forbidden=set()
            for b,f in terms[:n0]: forbidden.update([b,f])
            for b,f in terms[n0:n0+n1]: forbidden.add(b)
            b,f=terms[-1]
            assert any(A not in forbidden and len(ordinary(3,A,b,f))>=2 for A in P)
for b,f in boundaries:
    for short_end in P:
        assert any(A!=short_end and len(ordinary(2,A,b,f))>=2 for A in (b,f))
for A in P:
    for length in (1,2,3): # direct witness is A; all other added neighbours avoid A.
        assert any(B!=A and ordinary(length,A,B,A) for B in P)
    for B in set(P)-{A}:
        for length in (2,3):
            for witness in set(P)-{A,B}:
                assert any(w[-1]==witness for w in options(length,A,B))
    for inputs in product(P,repeat=3): # degree-3 centre, all 1-threads
        assert any(A not in inputs for A in P)

# Exhaust every grouping of the 4 or 6 outgoing arms in the adjacent-pair reduction.
def partitions(prefix,length):
    if len(prefix)==length:
        yield prefix
    else:
        for i in range(max(prefix,default=-1)+2):
            yield from partitions(prefix+(i,),length)

group_counts=[]
for shared_triangle in (False,True):
    lengths=(3,3,3,3) if shared_triangle else (1,3,3,1,3,3)
    origins=(0,0,1,1) if shared_triangle else (0,0,0,1,1,1)
    count=0
    for group in partitions((),len(lengths)):
        count+=1
        # Endpoints becoming isolated have original even degree >=4 if hit by a
        # 3-thread. Any isolated endpoint must be hit at least three times.
        isolated=[]
        for g in set(group):
            arms=[i for i in range(len(lengths)) if group[i]==g]
            if len(arms)>=3:
                assert any(lengths[i]==3 for i in arms)
                if len(arms)%2==0: isolated.append(g)
        assert len(isolated)<=1
        for fixed in [-1]+[i for i,a in enumerate(lengths) if a==3 and group[i] in isolated]:
            for centre in (0,1):
                assert sum(o==centre and l==3 and i!=fixed for i,(o,l) in enumerate(zip(origins,lengths)))>=1
    group_counts.append(count)
# Any two boundary restrictions at each centre leave a properly matched colour pair.
for b1,f1,b2,f2 in product(P,repeat=4):
    assert any(a!=b for a in set(P)-{b1,f1} for b in set(P)-{b2,f2})
assert group_counts==[203,15]
print('PASS adjacent centres: all',sum(group_counts),'labelled arm partitions with/without shared triangle; all boundary-colour restrictions')

# Presburger arithmetic handles all possible incident thread counts; d has no cutoff.
v=z3.Ints('n0 n1 n2 n3')
a,b,c,e=v
d=sum(v); s=b+2*c+3*e; q=z3.Int('q')
T=z3.And(a==1,b==1,c==0,e==2)
U=z3.And(a==1,b==2,c==0,e==0,q==1)
W=z3.And(a==2,b==0,c==0,e==2,q==2)
charge=z3.If(T,13*d-3*s+1,13*d-3*s-q)
allowed=[*[x>=0 for x in v],d>=3,q>=0,q<=a,
         z3.Implies(d%2==1,z3.And(c==0,e==0)),
         z3.Implies(d==3,a>=1),
         z3.Not(z3.And(e>=1,2*a+b<=2)),
         z3.Not(z3.And(a==0,e==0,c>=1,b<=1)),
         z3.Implies(T,q==0)]
def impossible(claim):
    solver=z3.Solver()
    solver.add(*allowed,claim)
    answer=solver.check()
    assert answer==z3.unsat, solver.model() if answer==z3.sat else answer
impossible(z3.And(d%2==0,s>3*d-5))
impossible(z3.And(d==4,s==7,z3.Not(T)))
impossible(charge<32)
impossible((charge==32)!=z3.Or(T,U,W))
impossible(z3.And(d>=5,d%2==1,charge<9*d))
impossible(z3.And(d>=6,d%2==0,charge<3*d+15))
assert 13*2+3+3==32 and F(32,13)-F(22,9)==F(2,117)
print('PASS integer charge >=32 for all degrees and exactly the U,T,W branch equality types')
# All induced subgraphs of the claimed example, and all vertex subsets on which a C5 could be induced.
edges=[]; n=2
for length in (3,3,3,3,4):
    path=[0]+list(range(n,n+length-1))+[1]; n+=length-1
    edges.extend(zip(path,path[1:]))
maximum=F(0)
for mask in range(1,1<<n):
    subset=mask.bit_count()
    induced=[(a,b) for a,b in edges if mask>>a & mask>>b &1]
    maximum=max(maximum,F(len(induced)*2,subset))
    if subset==5 and len(induced)==5:
        assert not all(sum(x in edge for edge in induced)==2 for x in range(n) if mask>>x&1)
assert maximum==F(32,13)
print('PASS example: mad=32/13, induced C5 absent,', (1<<n)-1,'nonempty vertex subsets')
