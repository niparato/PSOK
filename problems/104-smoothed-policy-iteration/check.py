"""Exact small-game checks for PROOF.md (no random sampling)."""
from collections import Counter
from fractions import Fraction as F
from itertools import combinations, product
from math import prod


def need(ok, msg):
    if not ok:
        raise AssertionError(msg)


def choices(vertices, out):
    return product(*(out[i] for i in vertices))


def lasso(i, policy, r, g, boundary):
    # policy maps tail to head. Return value, prefix length and ordered cycle.
    steps, seen = [], {}
    while i in policy and i not in seen:
        seen[i] = len(steps)
        e = i, policy[i]
        steps.append(e)
        i = e[1]
    if i in seen:
        q = seen[i]
        cycle = tuple(steps[q:])
        center = (1-g)*sum(g**t*r[e] for t, e in enumerate(cycle))/(1-g**len(cycle))
        v = center
    else:
        q, cycle, v = len(steps), (), boundary[i]
    for e in reversed(steps[:q]):
        v = (1-g)*r[e]+g*v
    if cycle:
        R = max(abs(r[e]) for e in steps)
        need(q < len(policy) and 1-g**q <= q*(1-g), 'cycle prefix length')
        need(abs(v-center) <= 2*R*(1-g**q), 'entry-phase estimate')
    return v, q, cycle


def reachable(start, out):
    s = {start}
    while True:
        t = s.union(*(out[i] for i in s))
        if t == s:
            return s
        s = t


def evaluate_game(S, mx, out, r, g):
    """Brute force all policy pairs; take the min separately at each start."""
    A = tuple(i for i in S if i in mx)
    M = tuple(i for i in S if i not in mx)
    val = {}
    for sig in choices(A, out):
        values = []
        for tau in choices(M, out):
            p = dict(zip(A+M, sig+tau))
            u = {i: lasso(i, p, r, g, {})[0] for i in S}
            need(all(u[i] == (1-g)*r[i,p[i]]+g*u[p[i]] for i in S), 'pair equation')
            values.append(u)
        v = {i: min(u[i] for u in values) for i in S}
        need(v in values, 'no simultaneous minimizing response')
        need(all(v[i] == min((1-g)*r[i,j]+g*v[j] for j in out[i]) for i in M), 'Min equation')
        val[sig] = v
    return A, val


def iterate(game, priority, start, r, g):
    A, val = game
    s = tuple(start[i] for i in A)
    hist, switches, seen = [], [], set()
    while True:
        need(s not in seen, 'policy repeated')
        seen.add(s)
        v = val[s]
        hist.append(v)
        for i,j in priority:
            if i in A and (1-g)*r[i,j]+g*v[j] > v[i]:
                ix = A.index(i)
                s = s[:ix]+(j,)+s[ix+1:]
                need(val[s][i] > v[i] and all(val[s][h] >= v[h] for h in v), 'not monotone')
                switches.append((i,j))
                break
        else:
            need(all(all(u[i] <= v[i] for i in v) for u in val.values()), 'not optimal')
            return hist, switches


def sign(x):
    return (x > 0)-(x < 0)


def crossing_check(e, u, a, centers, n, H, r, g, stats):
    R = max([1]+[abs(x) for f,x in r.items() if f != e])
    cs = [x for cyc,x in centers.items() if e not in cyc]
    need(0 < len(cs) <= H, 'cycle center count')
    radius = 2*n*(1-g)*R
    spans = []
    for c in sorted(cs):
        need(abs(c) <= R, 'center reward range')
        if spans and c-radius <= spans[-1][1]:
            spans[-1] = spans[-1][0], c+radius
        else:
            spans.append((c-radius,c+radius))
    width = sum(y-x for x,y in spans)
    need(width <= 4*n*H*(1-g)*R, 'merged widths')
    jumps = [False]*(len(u)-1)
    for h in e:
        which = [next(k for k,(x,y) in enumerate(spans) if x <= v[h] <= y) for v in u]
        ch = [x != y for x,y in zip(which, which[1:])]
        inc = [w[h]-v[h] for v,w in zip(u,u[1:])]
        need(sum(ch) < H and all(d >= 0 for d in inc), 'component jumps')
        need(sum(d for d,b in zip(inc,ch) if not b) <= width, 'within intervals')
        jumps = [x or y for x,y in zip(jumps,ch)]
    variation = sum(abs(x-y) for x,y,b in zip(a,a[1:],jumps) if not b)
    need(sum(jumps) <= 2*H and variation <= 8*n*H*R, 'threshold bound')
    # Exact integral for U[-1,1], density 1/2 <= 1 (use density bound 1).
    ex = F(0)
    for x,y,b in zip(a,a[1:],jumps):
        lo,hi = sorted((x,y))
        prob = max(0, min(hi,1)-max(lo,-1))*F(1,2)
        need(prob <= (1 if b else hi-lo), 'crossing probability')
        ex += prob
    need(ex <= 2*H+8*n*H*R, 'conditional expected changes')
    stats['conditional tests'] += 1
    stats['exceptional steps tested'] += sum(jumps)


def check(out, r, g, owners, orders, stats):
    S = tuple(range(len(out)))
    n,m = len(S),len(r)
    reach = [reachable(i,out) for i in S]
    comps = sorted({tuple(j for j in S if j in reach[i] and i in reach[j]) for i in S})
    sizes = [prod(len(out[i]) for i in C) for C in comps]
    P = max(sizes)
    H = n*P
    need(P <= n**max(map(len,comps)), 'size specialization')
    local = {}
    centers = {}
    for C in comps:
        local[C] = [dict(zip(C,sel)) for sel in choices(C,out)]
        for p in local[C]:
            for i in C:
                v,q,cycle = lasso(i,p,r,g,dict.fromkeys(S,F(0)))
                if cycle and q == 0:
                    centers[cycle] = v
    need(len(centers) <= H, 'global centers')
    for mx in owners:
        game = evaluate_game(S,mx,out,r,g)
        sub = {C:evaluate_game(tuple(sorted(reach[C[0]].difference(C))),mx,out,r,g) for C in comps}
        for order in orders:
            for sig in game[1]:
                init = dict(zip(game[0],sig))
                hist,sw = iterate(game,order,init,r,g)
                stats['runs'] += 1
                stats['pivots'] += len(sw)
                bound = 0
                for C,pc in zip(comps,sizes):
                    D = reach[C[0]].difference(C)
                    w,ds = iterate(sub[C],order,init,r,g)
                    need([e for e in sw if e[0] in D] == ds, 'projection')
                    ts = [0]
                    for i,j in sw:
                        ts.append(ts[-1]+(i in D))
                    need(all(v[h] == w[t][h] for v,t in zip(hist,ts) for h in D), 'boundary values')
                    tables = [[] for _ in w]
                    for p in local[C]:
                        u = [v | {i:lasso(i,p,r,g,v)[0] for i in C} for v in w]
                        for i in C:
                            for j in out[i]:
                                if p[i] == j:
                                    continue
                                a = [(v[i]-g*v[j])/(1-g) for v in u]
                                for tb,x,v in zip(tables,a,u):
                                    s = sign(r[i,j]-x)
                                    need(s == sign((1-g)*r[i,j]+g*v[j]-v[i]), 'threshold identity')
                                    tb.append(s)
                                crossing_check((i,j),u,a,centers,n,H,r,g,stats)
                    K = sum(sum(a != b for a,b in zip(s,t)) for s,t in zip(tables,tables[1:]))
                    block = [0]
                    for x,y in zip(tables,tables[1:]):
                        block.append(block[-1]+(x != y))
                    counts = Counter(block[ts[h]] for h,(i,j) in enumerate(sw) if i in C)
                    need(all(x < pc for x in counts.values()), 'frozen local policy count')
                    need(sum(counts.values()) <= pc*(1+K), 'block bound')
                    mc = sum(len(out[i]) for i in C)
                    need(len(tables[0]) <= pc*mc, 'test count')
                    # Algebra of (1) checked at rho=1/4, not a sampled Gaussian mean.
                    B = 2*H+8*n*H*(4+m)
                    bound += pc*(1+pc*mc*B)
                    stats['table changes'] += K
                need(bound <= n*P+m*P**2*B, 'aggregation')


def nested_check(out, r, g, mx, order, stats):
    S = tuple(range(len(out)))
    n = len(S)
    reach = [reachable(i,out) for i in S]
    comps = sorted({tuple(j for j in S if j in reach[i] and i in reach[j]) for i in S})
    game = evaluate_game(S,mx,out,r,g)
    minus = {e:-x for e,x in r.items()}
    mn = set(S)-mx
    initial_min = {i:max(out[i]) for i in mn}

    def inner(vertices, fixed):
        rows = [(fixed[i],) if i in fixed else out[i] for i in S]
        return iterate(evaluate_game(vertices,mn,rows,minus,g),order[::-1],initial_min,minus,g)

    for sig in game[1]:
        init = dict(zip(game[0],sig))
        h, sw = iterate(game,order,init,r,g)
        P = max(prod(len(out[i]) for i in C) for C in comps)
        m = len(order)
        B = 2*n*P+8*n*n*P*(4+m)  # rho=1/4
        A = n*P+m*P**2*B
        eps = F(1,4)
        J = 8*A  # 2*A/eps is integral here
        for cutoff in (1,J):
            full = []
            fixed = init.copy()
            for t in range(min(cutoff,len(sw))+1):
                full.append(inner(S,fixed))
                need(all(full[-1][0][-1][i] == -h[t][i] for i in S), 'inner exact evaluation')
                if t < len(sw):
                    fixed[sw[t][0]] = sw[t][1]
            W = 0
            for C in comps:
                pc = prod(len(out[i]) for i in C)
                D = tuple(sorted(reach[C[0]].difference(C)))
                dgame = evaluate_game(D,mx,out,r,g)
                _,ds = iterate(dgame,order,init,r,g)
                restricted = {i:init[i] for i in D if i in mx}
                aux = []
                for k in range(min(cutoff,len(ds))+1):
                    w,steps = inner(D,restricted)
                    aux.append(steps)
                    tables = [[] for _ in w]
                    for sel in choices(C,out):
                        p = dict(zip(C,sel))
                        for tb,v in zip(tables,w):
                            u = v | {i:lasso(i,p,minus,g,v)[0] for i in C}
                            tb.extend(sign((1-g)*minus[i,j]+g*u[j]-u[i]) for i in C for j in out[i] if j != p[i])
                    W += pc*sum(sum(a != b for a,b in zip(s,t)) for s,t in zip(tables,tables[1:]))
                    if k < len(ds):
                        restricted[ds[k][0]] = ds[k][1]
                for k,(_,steps) in enumerate(full):
                    idx = sum(i in D for i,j in sw[:k])
                    need(aux[idx] == [e for e in steps if e[0] in D], 'wrong inner projection')
            need(all(len(steps) <= n*P+W for _,steps in full), 'auxiliary domination')
            if cutoff == J:
                need(W <= 2*(J+1)*m*P**2*B/eps and len(sw) <= J, 'test tail events')
                need(len(sw)+sum(len(s) for _,s in full) <= J+(J+1)*(n*P+2*(J+1)*m*P**2*B/eps), 'nested bound')
            stats['nested calls checked'] += len(full)


def main():
    stats = Counter()
    discounts = [F(0),F(1,2),F(1023,1024)]
    # Up to two labeled states: every simple digraph without dead ends, sign
    # reward assignment, ownership, initial policy, both scan directions.
    for n in (1,2):
        S = tuple(range(n))
        rows = [js for k in range(1,n+1) for js in combinations(S,k)]
        owners = [set(c) for k in range(n+1) for c in combinations(S,k)]
        for out in product(rows,repeat=n):
            edges = [(i,j) for i in S for j in out[i]]
            for rs in product((-1,1),repeat=len(edges)):
                for g in discounts:
                    check(out,dict(zip(edges,rs)),g,owners,[edges,edges[::-1]],stats)
    # More than one nontrivial SCC, and downstream absorption at loops with
    # different rewards. Interleave component priorities in opposite ways.
    out = [(0,1,2),(0,3),(2,3,4),(2,4),(4,)]
    edges = [(i,j) for i in range(len(out)) for j in out[i]]
    order = edges[::2]+edges[1::2]
    for rs in [(-1,0,1,0,-1,-1,1,0,-1,0,1),(0,-1,0,1,0,1,-1,1,0,-1,-1)]:
        need(len(rs) == len(edges), 'test graph')
        for g in discounts:
            check(out,dict(zip(edges,rs)),g,[{0,2,3},{1,3},set(range(5))],
                  [order,order[::-1]],stats)
        nested_check(out,dict(zip(edges,rs)),discounts[-1],{0,2,3},order,stats)
    need(stats['table changes'] and stats['exceptional steps tested'], 'inactive test suite')
    print('Exact small-game checks passed: '+', '.join(f'{v} {k}' for k,v in stats.items()))


if __name__ == '__main__':
    main()
