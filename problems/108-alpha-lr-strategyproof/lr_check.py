"""Check alpha-LR using both the printed and proof-described first case."""
from itertools import combinations, product
from collections import Counter
from time import perf_counter
def cost(p, t, z):
    return (abs(p-z[0]) if t & 1 else 0) + (abs(p-z[1]) if t & 2 else 0)
import sys


def lr(x,t,alpha,printed=False):
    # The paper reindexes from the first occupied node, p.12.
    left = [p for p in x if p <= alpha]
    right = [p for p in x if p > alpha]
    parts = (set(left),set(right))
    approved = (set(p for p,a in zip(x,t) if a&1), set(p for p,a in zip(x,t) if a&2))
    def median(side):
        p = left if side == 0 else right
        if not p: return None
        s = p[0]+p[-1]
        return s//2 if side == 0 else (s+1)//2
    case1=[]
    for a in range(2):
        for b in range(2):
            if (printed or a != b) and approved[0] == parts[a] and approved[1] == parts[b]:
                u,v = median(a),median(b)
                if u is not None and v is not None: case1.append((u,v))
    if case1: return tuple(sorted(set(case1)))
    case2=[]
    for j in range(2):
        for side in range(2):
            if approved[j] <= parts[side]:
                side2 = 0 if not approved[j] else side
                u = median(side2)
                if u is not None:
                    v = alpha+1 if side2 == 0 else alpha
                    case2.append((u,v) if j == 0 else (v,u))
    if case2: return tuple(sorted(set(case2)))
    return ((alpha,alpha+1),)


def run(m):
    c=Counter(); first={}; start=perf_counter()
    for n in range(2,min(6,m)+1):
        for x in combinations(range(1,m+1),n):
            types = list(product(range(4),repeat=n))
            span=x[-1]-x[0]+1
            for alpha in range(x[0],x[-1]):
                out={t:lr(x,t,alpha) for t in types}
                printed={t:lr(x,t,alpha,True) for t in types}
                # Theorems 5.3/5.4 use the occupied span, not the outer graph.
                chosen = alpha == x[0]+((span//2) if span%2==0 else ((span+1)//2))-1
                theorem = ('5.3' if span%2==0 else '5.4') if chosen else None
                solutions=[(a,b) for a in range(1,m+1) for b in range(1,m+1) if a!=b]
                for t in types:
                    group='zero' if 0 in t else 'nonzero'
                    z=out[t]; box=printed[t]
                    c['5.1 profiles '+group]+=1
                    if any(a==b for a,b in box):
                        c['printed infeasible '+group]+=1
                        first.setdefault('printed infeasible '+group,(m,x,t,alpha,box))
                    if box != z:
                        c['printed differs '+group]+=1
                    for i in range(n):
                        ct=[cost(x[i],t[i],v) for v in z]
                        for report in range(4):
                            if report==t[i]: continue
                            fake=t[:i]+(report,)+t[i+1:]
                            cc=[cost(x[i],t[i],v) for v in out[fake]]
                            g='zero' if 0 in t or report==0 else 'nonzero'
                            c['5.1 deviations '+g]+=1
                            badbox = any(a==b for a,b in box) or any(a==b for a,b in printed[fake])
                            if badbox:
                                c['5.1 printed infeasible deviations '+g]+=1
                            if max(ct)>min(cc):
                                if badbox:
                                    c['5.1 proof violation printed infeasible '+g]+=1
                                c['5.1 violations '+g]+=1
                                first.setdefault('5.1 '+g,(m,x,t,alpha,i,report,z,out[fake]))
                    if theorem:
                        c[theorem+' profiles '+group]+=1
                        if any(a==b for a,b in box):
                            c[theorem+' printed infeasible '+group]+=1
                        opt=min(max(cost(p,a,v) for p,a in zip(x,t)) for v in solutions)
                        vals=[max(cost(p,a,v) for p,a in zip(x,t)) for v in z]
                        if opt==0:
                            if any(a==b for a,b in box):
                                c[theorem+' printed infeasible zero optimum '+group]+=1
                            c[theorem+' zero optimum '+group]+=1
                            c[theorem+' zero optimum positive cost '+group]+=any(vals)
                        elif any(v>2*opt for v in vals):
                            if any(a==b for a,b in box):
                                c[theorem+' proof violation printed infeasible '+group]+=1
                            c[theorem+' violations '+group]+=1
                            first.setdefault(theorem+' '+group,(m,x,t,alpha,z,opt,vals))
    print('m',m,'seconds',round(perf_counter()-start,3),flush=True)
    for k in sorted(c): print(k,c[k])
    for k,v in first.items(): print('FIRST',k,v)

if __name__=='__main__': run(int(sys.argv[1]))

