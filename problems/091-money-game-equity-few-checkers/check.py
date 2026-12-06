"""Exhaustive integer search/certificate for small uncapped money games."""
from itertools import combinations_with_replacement, product
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
from fractions import Fraction

A, B, C = range(3)
FLIP = (B, A, C)


def moves(x, y, i, j, gammon=None):
    if gammon is None: gammon = len(y)==15
    # Keep longest plays, then prefer the larger die if just one is usable.
    best = (-1, 0)
    ends = set()

    def visit(a, b, dice, n, used):
        nonlocal best
        if dice and a:
            d = dice[0]
            moved = False
            for p in set(a if a[-1] != 25 else (25,)):
                z = p - d
                if z <= 0 and (a[-1] > 6 or (z < 0 and a[-1] != p)):
                    continue
                q = 25-z
                if z > 0 and b.count(q) >= 2:
                    continue
                aa = list(a)
                aa.remove(p)
                if z > 0:
                    aa.append(z)
                bb = b
                if z > 0 and q in b:
                    bb = tuple(t for t in b if t != q) + (25,)
                visit(tuple(sorted(aa)), bb, dice[1:], n+1, used+d)
                moved = True
            if moved:
                return
        rank = (n, used)
        if rank >= best:
            if rank > best:
                ends.clear()
                best = rank
            if a:
                ends.add((b,a))
            else:
                ends.add(None if not gammon else -(2 + (b[-1]>=19)))

    if i == j:
        visit(x, y, (i,)*4, 0, 0)
    else:
        visit(x, y, (i,j), 0, 0)
        visit(x, y, (j,i), 0, 0)
    return ends


def graph(shapes):
    sides = {n: list(combinations_with_replacement(range(1,26), n))
             for n in {n for shape in shapes for n in shape}}
    boards = [(x,y) for a,b in shapes for x,y in product(sides[a], sides[b])
              if not any(25-p in y for p in x)]
    index = {b:i for i,b in enumerate(boards)}
    assert len(index) == len(boards)
    index[None] = len(boards)
    groups = []
    for x,y in boards:
        row = Counter()
        for i,j in combinations_with_replacement(range(1,7), 2):
            ts = tuple(sorted(index[t] for t in moves(x,y,i,j)))
            assert ts
            if len(x) == len(y) == 1:
                # Cross-check with the independent last-checker transition.
                simple = set()
                for dice in ([(i,)*4] if i==j else [(i,j),(j,i)]):
                    a, b = x[0], y[0]
                    for d in dice:
                        a = max(0, a-d)
                        if a==0:
                            break
                        if a+b==25:
                            b = 25
                    simple.add(index[((b,), (a,)) if a else None])
                assert set(ts) == simple
            row[ts] += 1 if i == j else 2
        assert sum(row.values()) == 36
        groups.append(([(t[0],c) for t,c in row.items() if len(t)==1],
                       [(t,c) for t,c in row.items() if len(t)>1]))
    return boards,groups


def rolled(groups, vals, end):
    v = vals + [end]
    get = v.__getitem__
    return [sum(v[t]*c for t,c in singles) + sum(max(map(get,ts))*c for ts,c in choices)
            for singles,choices in groups]


def search(shapes, depth, steps, one_sided=False, prune=False, base=None):
    boards,groups = graph(shapes)
    n = len(groups)
    print(f'{n} boards with counts {shapes}', flush=True)
    # Can cooperating checker players ensure survival on EVERY dice sequence?
    sure = [True]*n + [False]
    for _ in range(16):
        sure = [all(sure[t] for t,_ in singles) and
                all(any(sure[t] for t in ts) for ts,_ in choices)
                for singles,choices in groups] + [False]
        if not any(sure):
            break
    assert not any(sure)

    def rolls(rows,d):
        return [rolled(groups, [-v for v in r], d) for r in rows]
    def backup(r,d):
        return [[max(x,min(d,2*y)) for x,y in zip(r[B],r[A])], r[A],
                [max(x,min(d,2*y)) for x,y in zip(r[C],r[A])]]
    lo,hi,d = [[-1]*n]*3, [[1]*n]*3, 1
    for _ in range(depth):
        l,u = rolls(hi,d),rolls(lo,d)
        d *= 36
        nl,nu = backup(l,d),backup(u,d)
        for k in range(3):
            assert all(36*a<=b<=c<=36*e for a,b,c,e in zip(lo[k],nl[k],nu[k],hi[k]))
        lo,hi = nl,nu
    l,u = rolls(hi,d), rolls(lo,d)
    if base is not None:
        for i,s in enumerate(boards):
            base[s] = (tuple(Q * row[i] // d for row in lo),
                       tuple(-(-Q * row[i] // d) for row in hi))
    d *= 36
    # p is needed only in the one-sided (original) certificate.
    opts = [[[(k==B or (one_sided and p==0) or u[h][i]>=min(d,2*l[A][i]),
               k!=B and ((one_sided and p==0) or min(d,2*u[A][i])>=l[h][i])
                    and ((one_sided and p==1) or 2*l[A][i]<=d))
              for i in range(n)] for k,h in enumerate(FLIP)] for p in range(1+one_sided)]
    gs = [groups]*3
    if prune:
        gs = []
        for k in range(3):
            a = [-z for z in hi[k]] + [d//36]
            b = [-z for z in lo[k]] + [d//36]
            g = []
            for singles, choices in groups:
                cs = dict(singles)
                cm = Counter()
                for ts,c in choices:
                    best = max(a[t] for t in ts)
                    viable = tuple(t for t in ts if b[t]>=best)
                    assert viable
                    if len(viable)==1:
                        t, = viable
                        cs[t] = cs.get(t,0)+c
                    else:
                        cm[viable] += c
                g.append((list(cs.items()),list(cm.items())))
            gs.append(g)
    w = [[[1]*n]*3 for _ in opts]
    for step in range(1,steps+1):
        nw = []
        for p in range(len(opts)):
            r = [rolled(g,row,0) for g,row in zip(gs,w[-1-p])]
            nw.append([[max(x if a else 0, 2*y if b else 0)
                        for (a,b),x,y in zip(opts[p][k],r[h],r[A])] for k,h in enumerate(FLIP)])
        w = nw
    top = max(max(row) for player in w for row in player)
    print(f'W_{steps} maximum = {top} / {36**steps}', flush=True)
    return n,top


Q = 1 << 16


def ace_sides(count, cost):
    # cost = number off the ace, plus one for a nonempty ace pile.
    for ones in range(count+1):
        rest = count-ones
        if rest + bool(ones) <= cost:
            for tail in combinations_with_replacement(range(2,26),rest):
                yield (1,)*ones + tail


@lru_cache(maxsize=32768)
def capped_row(x,y,gammon):
    cs=Counter()
    for i,j in combinations_with_replacement(range(1,7),2):
        cs[frozenset(moves(x,y,i,j,gammon))]+=1 if i==j else 2
    return tuple(cs.items())


def layer(boards, base):
    n=len(boards)
    index={s:i for i,s in enumerate(boards)}
    assert len(index)==n
    exits=[]
    groups=[]
    for x,y in boards:
        counts=Counter()
        e=max(0,x.count(1)-5); f=max(0,y.count(1)-5)
        for ts,c in capped_row(x[e:],y[f:],len(y)==15):
            ids=[]
            for t in ts:
                if (e or f) and isinstance(t,tuple):
                    t=((1,)*f+t[0],(1,)*e+t[1])
                h=index.get(t)
                if h is None:
                    if isinstance(t,tuple):
                        assert sum(map(len,t)) < len(x)+len(y) and t in base
                    index[t]=h=n+len(exits)
                    exits.append(t)
                ids.append(h)
            assert ids
            counts[tuple(sorted(ids))] += c
        assert sum(counts.values())==36
        groups.append(([(t[0],c) for t,c in counts.items() if len(t)==1],
                       [(t,c) for t,c in counts.items() if len(t)>1]))
    sure=[True]*n + [False]*len(exits)
    for _ in range(32):
        sure=[all(sure[t] for t,_ in ss) and all(any(sure[t] for t in ts) for ts,_ in cs)
              for ss,cs in groups] + [False]*len(exits)
        if not any(sure): break
    assert not any(sure)
    limit=3 if max(map(len,boards[0]))==15 else 1
    flip=(B,A,C,3) if limit==3 else FLIP
    ks=range(len(flip))
    # Fixed boundary intervals in the sign of the current roller.
    el=[[] for _ in ks]; eu=[[] for _ in ks]
    for t in exits:
        for k in ks:
            if isinstance(t,tuple):
                l,u=base[t]; j=min(k,len(l)-1)
                a,b=-u[j],-l[j]
            else:
                a=b=Q*(1 if t is None or k==3 else -t)
            el[k].append(a); eu[k].append(b)

    def avg(gs,v):
        get=v.__getitem__
        return [sum(c*v[t] for t,c in ss)+sum(c*max(map(get,ts)) for ts,c in cs) for ss,cs in gs]

    def rolls(z,ex):
        return [avg(groups,[-p for p in z[k]]+ex[k]) for k in ks]

    def backup(r):
        return [r[A] if k==B else [max(x,min(36*Q,2*y)) for x,y in zip(r[h],r[A])]
                for k,h in enumerate(flip)]

    lo=[[-limit*Q]*n for _ in ks]; hi=[[limit*Q]*n for _ in ks]
    for _ in range(24):
        nl=[[x//36 for x in row] for row in backup(rolls(hi,el))]
        nu=[[-(-x//36) for x in row] for row in backup(rolls(lo,eu))]
        assert all(a<=b<=c<=d for k in ks for a,b,c,d in zip(lo[k],nl[k],nu[k],hi[k]))
        lo,hi=nl,nu
    l,u=rolls(hi,el),rolls(lo,eu)
    opts=[[(k==B or x>=min(36*Q,2*a),
            k!=B and min(36*Q,2*b)>=y and 2*a<=36*Q)
           for x,y,a,b in zip(u[h],l[h],l[A],u[A])] for k,h in enumerate(flip)]
    # Keep potentially best checker moves, then kill all exits (index n).
    gs=[]
    for k in ks:
        a=[-p for p in hi[k]]+el[k]; b=[-p for p in lo[k]]+eu[k]
        gg=[]
        for ss,cs in groups:
            sc=Counter(); mc=Counter()
            for t,c in ss:
                if t<n: sc[t]+=c
            for ts,c in cs:
                best=max(a[t] for t in ts)
                keep=tuple(t for t in ts if t<n and b[t]>=best)
                if len(keep)==1: sc[keep[0]]+=c
                elif keep: mc[keep]+=c
            gg.append((list(sc.items()),list(mc.items())))
        gs.append(gg)
    w=[[1]*n for _ in ks]
    for r in range(1,65):
        rw=[avg(g,v) for g,v in zip(gs,w)]
        w=[[max(x if a else 0,2*y if b else 0) for (a,b),x,y in zip(opts[k],rw[h],rw[A])]
           for k,h in enumerate(flip)]
        if 2*max(map(max,w))<=36**r: break
    assert 2*max(map(max,w))<=36**r,(n,r,max(map(max,w)))
    for i,s in enumerate(boards):
        base[s]=(tuple(row[i] for row in lo),tuple(row[i] for row in hi))
    print(f'Layer {tuple(map(len,boards[0]))}: {n} boards; killed-stake block {r} passes',flush=True)
    return n


def new_layers(base):
    total=0
    rows=0
    for a,b in sorted(((a,b) for a in range(1,16) for b in range(1,a+1) if a+b>=5),key=sum):
        cost=4
        boards=[]
        for ca in range(1,cost):
            if ca>2 and b!=1 and a+b!=5: continue
            for x in ace_sides(a,ca):
                if len(x)-x.count(1)+int(1 in x)!=ca: continue
                cb=cost-ca if b==1 or a+b==5 else min(2,cost-ca)
                for y in ace_sides(b,cb):
                    if not any(25-p in y for p in x):
                        boards.append((x,y))
                        if a!=b: boards.append((y,x))
        if a+b==5: assert len(boards)==(14450 if b==1 else 19048)
        total+=layer(boards,base)
        rows+=1
    assert (total,rows)==(452826,116)
    print(f'New exact layer searches: {total} boards.')


def old_case(case):
    shapes,depth,steps,one_sided,prune,n,top=case
    base={}
    assert search(shapes,depth,steps,one_sided,prune,base)==(n,top)
    if one_sided:
        assert 10*top<=7*36**steps
    else:
        assert 20*top<=36**steps
    return base


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Run without -O: assertions are part of the certificate.')
    small = [(1,1),(1,2),(2,1)]
    cases = [([(1,1)], 7,15,True,False,601,154378835462449077017140),
             (small,18,30,False,False,15651,426519494212125716954108594110576498769396830),
             (small+[(1,3),(3,1)],20,40,False,False,146301,3126670335358931288400265638736231904401452952038012747597772),
             (small+[(2,2)],30,45,False,True,106552,430343191965416054538815617141380757353395673362004980902726806277636)]
    base = {}
    with ProcessPoolExecutor(2) as pool:
        for row in pool.map(old_case,cases): base.update(row)
    print('Certificate passed: all boards with at most four checkers left in total.')
    new_layers(base)
    # Check the constants of the local obstruction and its cubeless test.
    d=Fraction(25,36)
    assert (1+2*d)/(2+d)==Fraction(86,97)
    assert 3*(1-d)-d/2<1 and 2*(3*(1-d)-d)<1 and 2*d>1
    X=(-3,-2,-1,1,2,3)
    assert [min(3*x,4*x-1) for x in X]==[-13,-9,-5,3,6,9]
    assert [max(3*x,2*x+2) for x in X]==[-4,-2,0,4,6,9]
    assert 97*(3*776-8*33)==86*3*776
    assert moves((1,), (2,)*15, 1,1)=={-2}
    assert moves((1,), (25,)*15, 1,1)=={-3}
    print('Layer, scoring and conditional-criterion checks passed.')
