"""Use the displayed rational vertex prices as LP certificates on nine graphs.
Recompute the budget (expected number of accepted edges) from the algorithm.
"""
from csv import DictReader, writer
from fractions import Fraction as Q
from functools import cache
from math import comb
from pathlib import Path

here=Path(__file__).resolve().parent
results = here / 'results'

def check(ok,detail):
    if not ok:
        raise ValueError(detail)

def path(n):
    return [(i,i+1) for i in range(n-1)]

graphs={'edge':path(2),'P4':path(4),'P6':path(6),'C4':path(4)+[(3,0)],
        'C6':path(6)+[(5,0)],'K1,4':[(0,i) for i in range(1,5)],
        'K2,3':[(i,j) for i in range(2) for j in range(2,5)],
        'T123':[(0,1),(0,2),(2,3),(0,4),(4,5),(5,6)],
        'B111':[(i,j+3) for i in range(3) for j in range(i,3)]}

def expected(edges,s,p,a,b):
    masks=[(1<<u)|(1<<v) for u,v in edges]
    m=len(edges)
    @cache
    def suffix(todo,early,middle,occupied,shadow):
        # The remaining order is uniform. The number of edges in each phase is
        # fixed for this recursion. In phase 3 shadow & ~occupied are the
        # available reserved vertices; ~shadow are the Y vertices.
        if not todo:
            return Q(occupied.bit_count(),2)
        total=Q(0)
        for i,edge in enumerate(masks):
            if not todo>>i&1:
                continue
            remaining=todo^(1<<i)
            if early:
                if edge & shadow:
                    total+=suffix(remaining,early-1,middle,occupied,shadow)
                else:
                    total+=p*suffix(remaining,early-1,middle,occupied,shadow|edge)
                    total+=(1-p)*suffix(remaining,early-1,middle,occupied|edge,shadow|edge)
            elif middle:
                blocked=bool(edge&shadow)
                total+=suffix(remaining,0,middle-1,occupied if blocked else occupied|edge,shadow if blocked else shadow|edge)
            else:
                available=not (edge & occupied) and (edge & shadow)!=edge
                total+=suffix(remaining,0,0,occupied|edge if available else occupied,shadow)
        return total/todo.bit_count()
    all_edges=(1<<m)-1
    greedy=suffix(all_edges,0,m,0,0)
    alg=Q(0)
    for early in range(m+1):
        for mid in range(m-early+1):
            late=m-mid-early
            prob=comb(m,early)*comb(m-early,mid)*a**early*(b-a)**mid*(1-b)**late
            alg+=prob*suffix(all_edges,early,mid,0,0)
    return s*greedy+(1-s)*alg

def verify():
    totals={}
    prices={}
    with (results / 'graph-prices.csv').open(newline='') as f:
        for row in DictReader(f):
            key = int(row['setting']), row['graph']
            totals[key] = [Q(row[column]) for column in ('expected size', 'total prices', 'min cover')]
            prices[key] = [Q(x.strip()) for x in row['vertex prices'].split(',')]
    check(len(prices)==len(totals)==18,"graph tables")
    all_checks=0
    with (results / 'small-graph-duals.csv').open('w',newline='') as f:
        out=writer(f)
        out.writerow(['setting','graph','vertex 1','vertex 2','cover','margin','budget slack'])
        for rev,(s,p,a,b,target) in enumerate([
                (Q(4,15),Q(1,2),Q(2,15),Q(1,3),Q(101,180)),
                (Q(10,37),Q(13,27),Q(1,8),Q(13,40),Q(20421985367039,36372480000000))]):
            for g,edges in graphs.items():
                z=prices[rev,g]
                value=expected(edges,s,p,a,b)
                cover=[z[i]+z[j] for i,j in edges]
                check(min(z)>=0 and value>=sum(z) and min(cover)>=target,("dual",rev,g))
                check([value,sum(z),min(cover)]==totals[rev,g],("published table",rev,g,value,sum(z),min(cover)))
                for (i,j),amount in zip(edges,cover):
                    out.writerow([rev,g,i,j,amount,amount-target,value-sum(z)])
                all_checks+=len(cover)
    print("Small-graph prices: 9 graphs, 2 settings,",all_checks,"edge inequalities and 18 independently computed expected budgets")
if __name__=='__main__':
    verify()
