"""Verify the integer cut/dual data, all-n coefficient, and small exact games."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb
from pathlib import Path
import csv

here=Path(__file__).resolve().parent
data = here / 'results' / 'certificate-rows.csv'

def test(ok,detail):
    if not ok:
        raise ValueError(detail)

def state_mass(k,s,a):
    # Enumerate prefixes having k/2-a plus signs. Each permits C(s,a) leaves.
    prefixes=comb(k-s,k//2-a)
    return prefixes,Q(prefixes*comb(s,a),comb(k,k//2))

def local(b,s,a):
    cells=(b-1)*b**(s-1)
    free=b**s-1
    # With two equally spaced candidates per cell, sum distances to arbitrary
    # occupied centers >= (#candidates-#centers) spacings. The smaller
    # sign probability is a common weight for every candidate.
    return Q(2*cells-free,2*cells)*Q(min(s-a,a),s)

def beta(k):
    # Cut imbalance law from independent phase bits. Enumerate number of bits
    # of each sign active, including negative odd imbalances.
    t=k//2
    return sum(Q(comb(t,i)*comb(t,j)*abs(-((j-i)//2)),2**k)
               for i in range(t+1) for j in range(t+1))

def short(b,k):
    inv=Q(2**k,comb(k,k//2))
    return Q(b-2,b-1)*inv*(k+1-inv)/k

def total_lower(b,k):
    return sum(state_mass(k,s,a)[1]*local(b,s,a) for s in range(1,k+1)
               for a in range(max(0,s-k//2),min(s,k//2)+1))

def finite_certificate():
    b,k=6,128
    counts=Counter()
    mass=defaultdict(Q)
    weight=defaultdict(Q)
    seen=set()
    with data.open(newline="") as f:
        for line,row in enumerate(csv.DictReader(f),2):
            r={key:Q(value) for key,value in row.items()}
            s,a=int(r["rounds_left"]),int(r["plus_left"])
            test(s==r["rounds_left"] and a==r["plus_left"] and 1<=s<=k and
                 0<=a<=k//2 and 0<=s-a<=k//2 and (s,a) not in seen,("bad key",line))
            seen.add((s,a))
            count,prob=state_mass(k,s,a)
            bound=local(b,s,a)
            expected=dict(rounds_left=s,plus_left=a,prefix_count=count,mass=prob,
                          p_plus=Q(a,s),intervals=(b-1)*b**(s-1),free=b**s-1,
                          local=bound,weighted=prob*bound)
            test(r==expected,("CSV",line,[(key,r.get(key),v) for key,v in expected.items() if r.get(key)!=v]))
            counts[s]+=1
            mass[s]+=prob
            weight[s]+=prob*bound
    expected={(p+m,p) for p in range(65) for m in range(65) if p+m>0}
    test(seen==expected and len(expected)==4224,"complete state set")
    with (here / 'results' / 'rounds.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['rounds left','rows','total probability','lower bound contribution'])
        for s in range(1,k+1):
            test(mass[s]==1,("mass",s))
            out.writerow([s,counts[s],mass[s],weight[s]])
    # Translation by half a cell at scale s must permute finest cut cells,
    # flip that bit, and preserve every finer phase. Integer divisibilities.
    cells=[(b-1)*b**(s-1) for s in range(1,k+1)]
    mesh=4*cells[-1]
    for i,c in enumerate(cells):
        test(mesh%(2*c)==0 and all(d%(2*c)==0 for d in cells[i+1:]),("bit symmetry",i))
    opt=beta(k)
    q=Q(comb(k,k//2),2**k)
    test(opt==k*q/4,"balanced cut distribution")
    y=1/(comb(k,k//2)*opt)
    test(comb(k,k//2)*y*opt==1,"dual normalization")
    full=sum(weight.values())/opt
    fast=short(b,k)
    test(Q('10.195375608187')<full<Q('10.195375608188') and
         Q('10.193122345036')<fast<Q('10.193122345037') and
         fast<full and 6**128<=2**331,"certified values")
    print("4224 CSV rows, 128 masses and cut scales; dual leaf weight",y,"OPT",opt)
    print("short",fast,"full",full,flush=True)

def nonnegative_polynomial(poly,degree,start):
    # Newton expansion p(start+j) in C(j,i). Its forward differences at
    # start give all coefficients for a polynomial of at most this degree.
    vals=[poly(start+i) for i in range(degree+1)]
    while vals:
        test(vals[0]>=0,("polynomial coefficient",vals[0]))
        vals=[v-u for u,v in zip(vals,vals[1:])]

def uniform():
    # Close the two induction inequalities using w_(k+2)/w_k=(k+2)/(k+1).
    # w_k^2 >= 1+3k/2 and w_k^2 <= 2k, with equality at k=2.
    nonnegative_polynomial(lambda k:(2+3*k)*(k+2)**2-(8+3*k)*(k+1)**2,3,2)
    nonnegative_polynomial(lambda k:2*(k+2)*(k+1)**2-2*k*(k+2)**2,3,2)
    test(comb(2,1)==2 and Q(4,comb(2,1))**2==4,"induction initial")
    test((Q(2,5)**2)*25==4 and 4**12<2**25 and
         6**5<2**13 and 2**25<6**10,"initial ranges")
    test(short(4,12)>Q(21,10) and Q(21,10)**2>Q(2,5)**2*26,"intermediate")
    for k in range(10,36,2):
        test(short(6,k)**2 >= Q(2,5)**2*(k+2)*Q(13,5),("uniform finite",k))
    # For k>=36, F=w+w/k-w^2/k >= sqrt(3k/2)-2 >= (6/5-1/3)sqrt(k).
    test(Q(6,5)**2<Q(3,2) and 36>=6**2 and
         (Q(4,5)*(Q(6,5)-Q(1,3)))**2>Q(2,5)**2*Q(13,5)*Q(38,36),"uniform tail")
    # Machin + converging alternating arctan sums; exponent comparisons for log2(6).
    def atan_bounds(x):
        terms=[(-1)**j*x**(2*j+1)/(2*j+1) for j in range(7)]
        return sum(terms[:6]),sum(terms)
    alo,ahi=atan_bounds(Q(1,5))
    blo,bhi=atan_bounds(Q(1,239))
    plo,phi=16*alo-4*bhi,16*ahi-4*blo
    test(2**25849<6**10000 and 6**200<2**517,"log enclosure")
    test(Q('0.6236')**2<Q(8,25)*plo/Q(517,200) and
         Q(8,25)*phi/Q(25849,10000)<Q('0.6237')**2,"asymptotic coefficient")
    print("all-n constant 2/5; asymptotic coefficient in (0.6236,0.6237)",flush=True)

def points(b,k):
    m=[(b-1)*b**(s-1) for s in range(k,0,-1)]
    scale=4*m[0]
    points=[[[(4*i+offset)*(m[0]//count) for i in range(count)] for offset in (1,3)] for count in m]
    servers=sorted(x for a in points for row in a for x in row)[1::2]
    return scale,points,servers

def small_game(b,k,extra,expected):
    scale,phases,servers=points(b,k)
    n=len(servers)
    added=[scale*(n+j+2) for j in range(extra)]
    servers+=added
    opt=beta(k)
    children=defaultdict(Counter)
    for plusses in combinations(range(k),k//2):
        word=added.copy()
        for i,choice in enumerate(phases):
            word+=choice[0 if i in plusses else 1]
        test(sum(abs(x-y) for x,y in zip(sorted(word),servers))==scale*opt,("leaf OPT",b,k,extra))
        u=()
        for x in word:
            children[u][x]+=1
            u+=x,
    @cache
    def cost(prefix,available):
        if available==0:
            return 0
        total=0
        for x,leaves in children[prefix].items():
            nxt=prefix+(x,)
            total+=min(leaves*abs(y-x)+cost(nxt,available^(1<<j))
                       for j,y in enumerate(servers) if available>>j & 1)
        return total
    best=Q(cost((),(1<<len(servers))-1),comb(k,k//2)*scale)
    test(best==expected and best>=total_lower(b,k),("small game",best))
    print("Bellman",(b,k,extra),"OPT",opt,"online",best,"states",cost.cache_info().currsize,flush=True)
    cost.cache_clear()

def partition_four(b,expected):
    scale,stages,servers=points(b,4)
    total=0
    for e in (0,1):
        A=stages[0][e]
        T=sorted(stages[1][e]+stages[2][1-e]+stages[3][1-e])
        D=stages[1][1-e]
        J=sorted(stages[2][e]+stages[3][1-e])
        K=sorted(stages[2][1-e]+stages[3][e])
        # v,w count selected servers for D and J/K respectively.
        front={(0,0):0}
        for i,y in enumerate(servers):
            aft={}
            for (v,w),c in front.items():
                u=i-v-w
                choices=[]
                if u<len(A):
                    choices.append((v,w,3*abs(y-A[u])))
                if v<len(D):
                    choices.append((v+1,w,abs(y-T[v+w])+2*abs(y-D[v])))
                if w<len(J):
                    choices.append((v,w+1,abs(y-T[v+w])+abs(y-J[w])+abs(y-K[w])))
                for vv,ww,toll in choices:
                    a=c+toll
                    if (vv,ww) not in aft or aft[vv,ww]>a:
                        aft[vv,ww]=a
            front=aft
        total+=front[len(D),len(J)]
    best=Q(total,6*scale)
    test(best==expected,("partition",b,best))
    print("partition",(b,4),"online",best,flush=True)

finite_certificate()
uniform()
for args in [(2,2,0,Q(1,4)),(2,2,2,Q(1,4)),(4,2,0,Q(1,4)),(2,4,0,Q(47,96)),(2,4,1,Q(47,96))]:
    small_game(*args)
partition_four(2,Q(47,96))
partition_four(4,Q(421,768))
print("PASS")
