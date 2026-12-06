"""Exact Dirichlet and equilibrium certificate checks. Run with Python 3.12."""
from fractions import Fraction as F
from itertools import permutations, product

PLAYERS = range(3)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def mesh(n):
    P = [(a, b, n-a-b) for a in range(n+1) for b in range(n-a+1)]
    adj = {}
    for p in P:
        adj[p] = []
        for i, j in permutations(PLAYERS, 2):
            if p[i] and p[j]:  # along an edge both changing coordinates must be live
                q = list(p)
                q[i] += 1
                q[j] -= 1
                adj[p].append(tuple(q))
        require(len(adj[p]) == (6, 2, 0)[p.count(0)], ('degree', p))
    return adj


def mean(adj, V, p):
    N = adj[p]
    return tuple(sum(c, F(0))/len(N) for c in zip(*(V[q] for q in N)))


def extend(adj, data):
    # Solve the Dirichlet equations for several right hand sides together.
    U = [p for p in adj if p not in data]
    m = len(U)
    d = len(next(iter(data.values())))
    M = [[F(len(adj[p])*(p == q) - (q in adj[p])) for q in U] +
         [sum((data[q][i] for q in adj[p] if q in data), F(0)) for i in range(d)]
         for p in U]
    for j in range(m):
        k = next(k for k in range(j, m) if M[k][j])
        M[k], M[j] = M[j], M[k]
        diag = M[j][j]
        M[j] = [v/diag for v in M[j]]
        for k in range(m):
            if k != j and (v := M[k][j]):
                M[k] = [x-v*y for x, y in zip(M[k], M[j])]
    V = data | {p: tuple(row[m:]) for p, row in zip(U, M)}
    require(all(V[p] == mean(adj, V, p) for p in U), 'Dirichlet residual')
    return V


def det(M):  # independent Leibniz expansion, only for the tiny brute-force test
    out = 0
    for s in permutations(range(len(M))):
        term = (-1)**sum(i > j for k, i in enumerate(s) for j in s[k+1:])
        for i, j in enumerate(s):
            term *= M[i][j]
        out += term
    return out


def hitting(n):
    adj = mesh(n)
    D = [p for p in adj if min(p)]
    for bits in product(range(2), repeat=len(D)):
        R = {p for p, bit in zip(D, bits) if bit}
        U = [p for p in D if p not in R]
        L = [[6*(p == q)-(q in adj[p]) for q in U] for p in U]
        b = [sum(q in R for q in adj[p]) for p in U]
        H = extend(adj, {p: (F(p in R),) for p in adj if p not in U})
        for j, p in enumerate(U):
            C = [row[:j]+[v]+row[j+1:] for row, v in zip(L, b)]
            require(F(det(C), det(L)) == H[p][0], ('Cramer', n, R, p))


# One acceptance, then unanimity. Four offer words: barred A/B/C, then fresh cube.
OFFERS = [
    ['44422/4002/402/00/0', '44400/4000/401/11/1', '00222/0002/102/11/1', '44422/4422/402/11/1'],
    ['66666/4442/402/42/6', '54445/5401/541/51/5', '32223/1023/123/13/3', '40613/0011/563/77/7'],
]
REPLIES = ['66622/6622/462/66/6', '55455/5555/511/11/1', '33233/3333/113/11/1']


def word(masks):
    return '/'.join(''.join(str(masks[p]) for p in sorted(masks) if p[0] == a)
                    for a in sorted({p[0] for p in masks}))


def game(n, unanimous, brute):
    adj = mesh(n)
    D = [p for p in adj if min(p)]
    # Start from literal terminal payments (do not assume the evaluation formula).
    V0 = extend(adj, {p: tuple(F(3*(x == n)-1) for x in p) for p in adj if n in p})
    require(all(V0[p] == tuple(F(3*x,n)-1 for x in p) for p in adj), 'base value')
    edge = {p: V0[p] for p in adj if not min(p)}
    gains, passes = [], []
    last = [V0]*3
    for remaining in (range(1, 4) if brute else (1, 2)):
        O, replies = {}, {}
        for p in D:
            for i in PLAYERS:
                T = tuple(2*x for x in mean(adj, last[i], p))
                opp = [j for j in PLAYERS if j != i]
                m = replies[p,i] = sum(1 << j for j in opp if T[j] >= -1)
                effective = (m == (7 ^ (1 << i))) if unanimous else bool(m)
                O[p,i] = T if effective else tuple(F(3*(i == j)-1) for j in PLAYERS)
                if remaining == 1:
                    require(all(bool(m & (1<<j)) == (6*p[j] >= n) for j in opp), 'last reply')
                elif n == 7 and not unanimous:
                    require(all(bool(m & (1<<j)) == (p[j] >= 2) for j in opp), 'first reply')
        if n == 7 and remaining == 2 and unanimous:
            for i in PLAYERS:
                require(word({p: replies[p,i] for p in D}) == REPLIES[i], 'first reply word')
        values = []
        for barred in (range(4) if brute else PLAYERS if remaining == 1 else (3,)):
            eligible = [i for i in PLAYERS if i != barred]
            if brute:
                candidates = product([-1]+eligible, repeat=len(D))
            else:
                w = OFFERS[unanimous][barred].replace('/', '')
                candidates = [tuple(next((i for i in PLAYERS if int(k) & (1<<i)), -1) for k in w)]
            valid = []
            for cand in candidates:
                V = extend(adj, edge | {p: O[p,i] for p,i in zip(D,cand) if i != -1})
                masks = {}
                for p in D:
                    u = mean(adj, V, p)
                    masks[p] = 0
                    for i in reversed(eligible):
                        diff = O[p,i][i] - u[i]
                        if not brute:
                            (gains if diff > 0 else passes).append(diff)
                        if diff > 0:
                            masks[p] |= 1 << i
                            u = O[p,i]
                policy = tuple(next((i for i in eligible if masks[p] & (1<<i)), -1) for p in D)
                if policy == cand:
                    if not brute:
                        require(word(masks) == OFFERS[unanimous][barred], 'offer word')
                    else:
                        require(word(masks) == small_words(n, remaining)[barred], 'small offer word')
                        require(all(replies[p,i] == 7 ^ (1 << i) for p in D for i in PLAYERS), 'small replies')
                    valid.append(V)
            require(valid, ('no certified profile', n, barred, unanimous))
            if brute:
                require(len(valid) == 1, 'multiple effective policies on small mesh')
            values.append(valid[0])
        last = values
    if n == 7:
        require(min(gains) == (F(1,7) if unanimous else F(25987,638568)) and
                max(passes) == 0, 'extremal offer/pass margins')
        p = (1,1,5)
        expected = (F(-4,7), F(-4,7), F(8,7)) if unanimous else (-1,-1,2)
        require(last[0][p] == expected and F(6*p[0],n)-2 == F(-8,7), 'example')
    return len(D)


def small_words(n, r):
    if n == 3:
        return ['0']*4
    if n == 4:
        return ['42/0', '40/1', '02/1', '42/1']
    require(n == 5, 'small mesh')
    if r == 1:
        return ['442/42/0', '440/41/1', '022/12/1', '442/42/1']
    return ['402/00/0', '400/00/1', '002/00/1', '402/00/1']


# Order within each list is barred A, B, C, none (offers), or A,B,C (proposer for votes).
SIX_LAST = ['4442/402/00/0', '4400/400/41/1', '0022/002/12/1', '4442/402/42/1']
SIX_LIVE = ['4422/402/00/0', '4400/400/11/1', '0022/002/11/1', '4422/402/11/1']
SIX_EVEN = ['4662/462/42/6', '4445/551/51/1', '3222/133/13/1']
SIX_ODD = ['4662/462/42/0', '4440/551/51/1', '0222/133/13/1']


def prescribed_step(adj, edge, last, offers, votes=None, weak=False):
    # No policy search: evaluate the specified branches, then certify their signs.
    # At the excluded cone apex, either branch of an equality is allowed.
    D = [p for p in adj if min(p)]
    O = {}
    for i in PLAYERS:
        masks = ([7 ^ (1<<i)]*len(D) if votes is None else map(int, votes[i].replace('/', '')))
        for p, mask in zip(D, masks, strict=True):
            t = tuple(2*x for x in mean(adj, last[i], p))
            for j in PLAYERS:
                if i != j:
                    good = t[j] >= -1 if mask & (1<<j) else (t[j] <= -1 if weak else t[j] < -1)
                    require(good, ('vote', p, i, j))
                    if votes == SIX_EVEN and p[i] == 4 and not weak:
                        require(t[j] > -1, 'strict even take at the high corner')
            # One; also covers Both in the all-accept case.
            O[p,i] = t if mask else tuple(3*(j == i)-1 for j in PLAYERS)
    result = []
    for h, w in enumerate(offers):
        masks = dict(zip(D, map(int, w.replace('/', '')), strict=True))
        S = {p: next(i for i in PLAYERS if m & (1<<i)) for p,m in masks.items() if m}
        V = extend(adj, edge | {p:O[p,i] for p,i in S.items()})
        for p in D:
            u = mean(adj, V, p)
            for i in reversed(PLAYERS):
                if i == h:
                    require(not masks[p] & (1<<i), 'barred proposer')
                    continue
                d = O[p,i][i]-u[i]
                if masks[p] & (1<<i):
                    require(d >= 0 if weak else d > 0, ('offer', p, i, h))
                    u = O[p,i]
                else:
                    require(d <= 0, ('pass', p, i, h))
            require(u == V[p], ('policy value', p))
        result.append(V)
    return result


def base(n):
    adj = mesh(n)
    f = {p:tuple(F(3*x,n)-1 for x in p) for p in adj}
    return adj, f, {p:v for p,v in f.items() if not min(p)}


def leader_extension(adj, edge, data):
    return [extend(adj, edge | {p:v for p,v in data.items() if p.index(max(p)) != h})
            for h in range(4)]


def small_family(n):
    adj,f,edge = base(n)
    def lift(z):
        return leader_extension(adj, edge, {p:tuple(z if x==n-2 else -z/2 for x in p)
                                for p in adj if min(p) and max(p)==n-2})
    stage = prescribed_step(adj, edge, [f]*3, small_words(n,1))
    stage = prescribed_step(adj, edge, stage, small_words(n,2))
    c,b,z2,fixed = ((F(7,6),-F(1,3),F(5,6),F(7,8)) if n==4 else
                    (F(328,195),-F(4,39),F(26,15),F(328,215)))
    require(stage == lift(z2) and fixed == c/(1-b) and -1 < b < 0, 'scalar base and fixed point')
    z3 = c+b*z2
    for z in (z2,z3,fixed):
        image = c+b*z
        require(min(z2,z3) <= image <= max(z2,z3), 'interval invariance')
        require(prescribed_step(adj, edge, lift(z), small_words(n,2)) == lift(image), 'affine interval map')


def period_two():
    adj, f, edge = base(6)
    require(f == extend(adj, {p:tuple(3*(x==6)-1 for x in p) for p in adj if 6 in p}), 'mesh-6 evaluation')
    def lift(x,y):
        data = {}
        for p in adj:
            if min(p) and max(p)==4:
                data[p] = tuple(3*(j==p.index(4))-1 for j in PLAYERS)
            if min(p) and max(p)==3:
                data[p] = tuple({1:-F(7,6)+x, 2:F(1,6)+y, 3:1-x-y}[k] for k in p)
        return leader_extension(adj, edge, data)
    last = [f]*3
    x9, y9 = -F(1401169577272,14107575828454563), -F(6929113570376,14107575828454563)
    for r in range(1,10):
        last = prescribed_step(adj, edge, last, SIX_LAST if r==1 else SIX_LIVE,
                               None if r==1 else SIX_ODD if r%2 else SIX_EVEN)
    def inside(x,y):
        return -F(1,1000) <= x < 0 and 6*x <= y <= 4*x
    require(last == lift(x9,y9) and inside(x9,y9), 'odd seed')
    for x,y,a,b in [(0,0,0,0), (-F(1,1000),-F(4,1000),-F(272,1035125),-F(943,828100)),
                    (-F(1,1000),-F(6,1000),-F(709,2070250),-F(6891,4140500))]:
        even = prescribed_step(adj,edge,lift(x,y),SIX_LIVE,SIX_EVEN,weak=(x==0))
        if x == 0:
            require(even == lift(0,0), 'common value limit')
        odd = prescribed_step(adj,edge,even,SIX_LIVE,SIX_ODD,weak=(x==0))
        require(odd == lift(a,b) and (a==b==x==0 or inside(a,b)), 'two-step image')
        require(x==0 or 0 < a/x < F(1,2), 'two-step decay')


def nonextension():
    # A specified lower-stage equilibrium need not extend by pure decision regions.
    adj,f,edge = base(7)
    D = [p for p in adj if min(p)]
    row1 = OFFERS[0][:3] + ['44422/4002/402/11/1']
    row2 = ['44422/4422/402/00/0', '44400/4400/411/11/1', '00222/0022/112/11/1', OFFERS[0][3]]
    rows = [row1, row2, row2[:3]+['44422/4422/412/11/1'],
            ['44422/4422/000/00/0','44000/4400/410/11/1','00022/0022/012/11/1','44422/4422/412/11/1'],
            ['44022/4002/000/00/0','44000/4000/000/11/1','00022/0002/000/11/1','44022/4002/000/11/1'],
            row1, ['44422/4622/402/00/0', *row2[1:3], '44422/4622/412/11/1']]
    votes = [word({p:sum(1<<j for j in PLAYERS if i!=j and p[j]>=2) for p in D}) for i in PLAYERS]
    last = [f]*3
    for row in rows:
        last = prescribed_step(adj,edge,last,row,votes)
    O = {}
    for p in D:
        for i in (0,2):
            t = tuple(2*x for x in mean(adj,last[i],p))
            require(all(t[j] != -1 for j in PLAYERS if i!=j), 'stage-eight indifference')
            O[p,i] = t if any(t[j]>-1 for j in PLAYERS if j!=i) else tuple(3*(i==j)-1 for j in PLAYERS)

    def possible(p,lo,hi):
        moves = {-1}  # outcome of later priority turns (-1 = all pass)
        for i in (2,0):
            new = set()
            for m in moves:
                if O[p,i][i] >= (lo if m==-1 else O[p,m])[i]:
                    new.add(i)
                if O[p,i][i] <= (hi if m==-1 else O[p,m])[i]:
                    new.add(m)
            moves = new
        return moves

    choices = {p:{-1,0,2} for p in D}
    K = max(abs(x) for v in (*edge.values(),*O.values()) for x in v)
    low, high = [{**edge, **{p:(s*K,)*3 for p in D}} for s in (-1,1)]
    for _ in range(30):
        av = {p:(mean(adj,low,p),mean(adj,high,p)) for p in D}
        for p,(lo,hi) in av.items():
            choices[p] &= possible(p,lo,hi)
            for w,b,fn in ((low,lo,min),(high,hi,max)):
                w[p] = tuple(fn((b if m==-1 else O[p,m])[i] for m in choices[p]) for i in PLAYERS)
    # bits: pass=1, A=2, C=4
    require(word({p:sum({-1:1,0:2,2:4}[m] for m in choices[p]) for p in D}) == '44111/4511/731/22/2',
            'relaxed candidates')
    count = 0
    for cand in product(*(choices[p] for p in D)):
        count += 1
        V = extend(adj,edge|{p:O[p,i] for p,i in zip(D,cand) if i>=0})
        for p,i in zip(D,cand):
            u = mean(adj,V,p)
            if i not in possible(p,u,u):
                break
        else:
            raise AssertionError('stage-eight equilibrium found')
    require(count == 12, 'enumeration size')


def integrability():
    for n in range(1,5):
        adj=mesh(n)
        require(all(sum(min(q)>0 for q in adj[p]) <= 2 for p in adj if min(p)), 'survival bound')
    adj=mesh(5)
    v={p:(1 if max(p)==3 else 2) for p in adj if min(p)}
    require(len(v)==6 and sum(w==1 for w in v.values())==3, 'subtriangle types')
    for p,w in v.items():
        neighbors = sorted(v[q] for q in adj[p] if q in v)
        require(neighbors == ([2,2] if w==1 else [1,1,2,2]) and sum(neighbors) >= 3*w,
                'survival lower bound')


if __name__ == '__main__':
    for n in range(1,5):
        hitting(n)
    print('All interior target subsets on meshes 1 through 4: determinant checks passed.')
    adj = mesh(7)
    R = {p for p in adj if min(p) and 6*p[0] <= 7 and 6*p[1] <= 7}
    require(R == {(1,1,5)}, 'interior C corner')
    H = extend(adj, {p:(F(p in R),) for p in adj if p in R or not min(p)})
    require(H[(2,2,3)][0] == F(7558,62333), 'corner hitting probability')
    print('Mesh 7: probability of the C corner before an edge from (2,2,3) =', H[(2,2,3)][0])
    for unanimous in (False, True):
        for n in (3,4,5):
            game(n, unanimous, True)
        size = game(7, unanimous, False)
        require(size == 15, 'interior site count')
        print(('Unanimity' if unanimous else 'One acceptance') +
              ': exhaustive equilibrium search at caps 1-3 on meshes 3-5 and mesh-7 tables passed.')
    for n in (4,5):
        small_family(n)
    period_two()
    nonextension()
    print('Mesh 7: seven-stage One continuations verified; 0 of 12 surviving maps extend with B barred.')
    integrability()
    print('All-cap interval certificates on meshes 4,5; alternating take/fold triangle on mesh 6; stake-tail checks passed.')
