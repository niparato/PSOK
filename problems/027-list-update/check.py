"""Unroll the phase distribution to ordinary request words and solve its exact game.

Terminal functions are scaled by 2048. Each tree node stores sums weighted by
an integer mass; no division is needed in the dynamic program.
"""
from fractions import Fraction as Q
from heapq import heapify, heappop, heappush
from itertools import combinations, permutations
from pathlib import Path
import csv

def test(ok, msg):
    if not ok:
        raise ValueError(msg)

folder = Path(__file__).resolve().parent
source = folder / 'SOLUTION.md'
document = source.read_text()
potential = list(map(int,document.split('2048H_3(s)$ の全値',1)[1].split('```text\n',1)[1].split('```',1)[0].split()))
perm = [''.join(t) for t in permutations('12345')]
index = {p:i for i,p in enumerate(perm)}
test(len(potential)==len(perm)==120,"potential size")
def move(p,i,j):
    return p[:j]+p[i]+p[j:i]+p[i+1:]

adj = [[index[move(p,i+1,i)] for i in range(4)] for p in perm]
ranks = {x:[p.index(x) for p in perm] for x in perm[0]}
moves = {x:[[index[move(p,p.index(x),j)] for j in range(p.index(x)+1)] for p in perm] for x in perm[0]}
distance = [sum(p.index(a)>p.index(b) for a,b in combinations('12345',2)) for p in perm]
def closed(v, cost):
    # Min cost after arbitrary paid swaps, solved as a multi-source graph distance.
    v=v.copy()
    heap = [(z,i) for i,z in enumerate(v)]
    heapify(heap)
    while heap:
        z,i=heappop(heap)
        if z!=v[i]:
            continue
        new=z+cost
        for j in adj[i]:
            if new<v[j]:
                v[j]=new
                heappush(heap,(new,j))
    return v

def read(x, after, mass_unit):
    # Before/after the access one may pay to swap adjacent items. Immediately
    # after access the requested item may also be moved forward for free.
    after=closed(after,mass_unit)
    at_access=[r*mass_unit+min(after[j] for j in targets) for r,targets in zip(ranks[x],moves[x])]
    return closed(at_access,mass_unit)

def offline_step(x, before):
    access = [10**8]*120
    for v,rank,targets in zip(before,ranks[x],moves[x]):
        for j in targets:
            access[j]=min(access[j],v+rank)
    return closed(access,1)

leafrows = []
maskrows = {0:(0,None,None,Q(0))}
for line in document.splitlines():
    if not line.startswith('| '):
        continue
    cells=[s.strip() for s in line.strip('|').split('|')]
    if cells[0] in ('4','425','4253','4254') and len(cells)==7 and cells[1] in index:
        word,q,weight,cost,pairs,mask,v=cells
        neg=set(pairs.split(', '))
        bits=sum(1<<i for i,(a,b) in enumerate(combinations(q[1:],2)) if ''.join(sorted((a,b))) not in neg)
        test(bits==int(mask),("initial sign mask",word,q,bits,mask))
        leafrows.append((word,q,int(weight),int(cost),int(mask),Q(v)))
    if len(cells)==5 and cells[0].isdigit() and cells[1].isdigit():
        mask,r,s,l,v=cells
        maskrows[int(mask)]=(int(r),int(s),int(l),Q(v))
test(len(leafrows)==9 and len(maskrows)==14,"input tables")
pairs = list(combinations(range(1,5),2))
def sign_step(mask,r,long):
    active = {edge for i,edge in enumerate(pairs) if mask>>i & 1}
    test(all((i,r) not in active for i in range(1,r)),("ineligible choice",mask,r))
    surviving = {e for e in active if r not in e}
    if long:
        surviving={tuple(i+(i<r) for i in e) for e in surviving}
    else:
        surviving|={(i,r) for i in range(1,r)}
    return sum(1<<pairs.index(e) for e in surviving)

for mask,(r,s,l,v) in maskrows.items():
    if mask:
        test((s,l)==(sign_step(mask,r,False),sign_step(mask,r,True)),("transition",mask))
        test(v==r+(maskrows[s][3]+maskrows[l][3])/2,("cost",mask))

def words(word,q,mask,mass,cost,depth=0):
    word += q[0]*2
    if mask==0:
        yield word,q,mass,cost
        return
    r,short,long,_=maskrows[mask]
    test(depth<7 and mass%2==0,("distribution",word))
    x=q[r]
    yield from words(word+x,q,short,mass//2,cost+r,depth+1)
    yield from words(word+x*3,move(q,r,0),long,mass//2,cost+r,depth+1)

def recode(q):
    return [index[''.join(str(q.index(v)+1) for v in p)] for p in perm]

def phase(revised):
    endings={}
    for i,(word,q,m,c,mask,v) in enumerate(leafrows):
        off=distance
        for x in word:
            off=offline_step(x,off)
        test(off[index[q]]==c,("offline core",word,q))
        test(v==maskrows[mask][3],("table cost",q))
        if revised and i in (0,7):
            mask=0 if i==0 else 26
        for word,end,mass,cost in words(word,q,mask,m*128,c):
            if word in endings:
                prev_end,prev_mass,prev_cost=endings[word]
                test(prev_end==end and prev_cost==cost,("ambiguous comparator",word))
                mass+=prev_mass
            endings[word]=end,mass,cost

    children={}
    for word in endings:
        for i in range(len(word)+1):
            prefix=word[:i]
            children.setdefault(prefix,set())
            if i<len(word):
                children[prefix].add(word[i])
    test((len(endings),len(children))==((156,1047) if revised else (193,1306)),"tree size")
    rows={q:recode(q) for q in {z[0] for z in endings.values()}}
    initial=potential if revised else [-2048*d for d in distance]

    def solve(prefix,offline):
        vals=[0]*120
        mass=0
        if prefix in endings:
            q,mass,cost=endings[prefix]
            order=rows[q]
            test(all(offline[i]==cost+distance[j] for i,j in enumerate(order)),("offline terminal",prefix))
            vals=[mass*initial[j] for j in order]
        for x in sorted(children[prefix]):
            child_mass,child_vals=solve(prefix+x,offline_step(x,offline))
            read_vals=read(x,child_vals,child_mass*2048)
            vals=[a+b for a,b in zip(vals,read_vals)]
            mass+=child_mass
        return mass,vals

    mass,values=solve('',distance)
    test(mass==64*128,"phase mass")
    delta=[Q(v,mass*2048)-Q(h,2048) for v,h in zip(values,initial)]
    price=Q(sum(m*c for _,m,c in endings.values()),mass)
    length=Q(sum(len(w)*m for w,(_,m,_) in endings.items()),mass)
    ratio=min(delta)/price
    full=(min(delta)+length)/(price+length)
    test((price,length,ratio,full)==((Q(5751,512),Q(1877,128),Q(17285,11502),Q(32301,26518))
        if revised else (Q(6133,512),Q(2159,128),Q(18431,12266),Q(3967,3282))),"phase values")
    if revised:
        test((min(initial),max(initial),max(delta))==(-11078,1536,Q(34759,2048)),"potential range")
        test(all(abs(initial[i]-initial[j])<=2048 for i in range(120) for j in adj[i]),"swap sensitivity")
    name="revised" if revised else "original"
    with (folder / "results" / (name+".csv")).open("w",newline="") as f:
        out=csv.writer(f); out.writerow(["initial","corrected cost","slack above claimed floor"])
        out.writerows((p,z,z-min(delta)) for p,z in zip(perm,delta))
    print(name,"words",len(endings),"prefixes",len(children),"offline endpoint equalities",len(endings)*120,
          "online states",len(delta),"delta",min(delta),"offline",price,"partial ratio",ratio,"full ratio",full,flush=True)

phase(False)
phase(True)
print("PASS")
