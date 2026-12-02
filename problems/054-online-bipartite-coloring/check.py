"""Integer certificate for a scale-invariant upper bound on binary-merge tails."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations, product

A, B = 77137, 20000
D = 1 << 80
W, N = 800, 4000


def ceildiv(a, b):
    return -(-a // b)


def dilated(p):
    # Upper linear interpolation of p(A*x/B) (using the chord also on [0,1]).
    raw = []
    for i in range(N+1):
        j, f = divmod(A*i, B)
        raw.append(D if j >= N else ceildiv((B-f)*p[j]+f*p[j+1], B))
    u = raw.copy()
    for i in range(N):
        extra = 0
        for j in range(A*i//B+1, min(N, A*(i+1)//B)+1):
            f = B*j-A*i
            extra = max(extra, ceildiv(A*p[j]-(A-f)*raw[i]-f*raw[i+1], A))
        if extra + raw[i+1] > D:
            u[i] = u[i+1] = D
        else:
            u[i] = max(u[i], raw[i]+extra)
            u[i+1] = max(u[i+1], raw[i+1]+extra)
    u[0] = 0
    u[1] = max(u[1], min(D, 4*p[8]))
    for i in range(1, N+1):
        u[i] = max(u[i-1], u[i])
    return u


def advance(u):
    du = [y-x for x,y in zip(u,u[1:])]
    q = [0, max(1, ceildiv(u[1]**2, 4*D))]
    # At split (a,b), charge the entire diagonal interpolation error to (a,b).
    for m in range(2,N):
        best = 0
        for a in range(1, (m+1)//2+1):
            b = m-a
            x, y = q[a], q[b]
            val = 2*((x+y)*D-x*y)+(u[a]-x)*(u[b]-y)+du[a-1]*du[b]
            if val > best:
                best = val
        v = max(q[-1], m*m, 4*q[1] if m==2 else 0, ceildiv(best,2*D))
        if v >= D:
            break
        q.append(v)
    return q + [D]*(N+1-len(q))


def profile():
    p = [0]*W+[D]*(N+1-W)
    for k in range(80):
        u = dilated(p)
        q = advance(u)
        if all(x<=y for x,y in zip(q,p)):
            assert k+1 == 35
            print('Profile found at iteration',k+1)
            return q,u
        p = q
    raise AssertionError('No profile found')


def verify(q,u):
    # Independent of how these two arrays were found.
    assert len(q)==len(u)==N+1 and q[0]==u[0]==0 and q[N]==u[N]==D
    assert all(0<=x<=y<=D for x,y in zip(q,u))
    assert all(x<=y for v in (q,u) for x,y in zip(v,v[1:]))
    assert u[1]**2 <= 4*D*q[1] and q[2]>=4*q[1]
    # U dominates the dilation of the chordal interpolant of Q at all breakpoints.
    for i in range(N+1):
        j, f = divmod(A*i, B)
        assert B*u[i] >= (B-f)*q[min(N,j)]+f*q[min(N,j+1)]
    for j in range(N+1):
        i, f = divmod(B*j,A)
        assert (A-f)*u[i]+f*u[i+1] >= A*q[j]
    for m in range(2,N):
        if q[m]==D:
            break
        for a in range(1,(m+1)//2+1):
            b=m-a
            slack = 2*((q[m]-q[a]-q[b])*D+q[a]*q[b])-(u[a]-q[a])*(u[b]-q[b])
            assert slack >= (u[a]-u[a-1])*(u[b+1]-u[b])
    assert A**1027 >= 2**2000 * B**1027
    assert A > 3*B and N < 3**8 and 2*8 + 2 + 3 == 21
    print('Verified dilation, small-mass inequality, all split and diagonal inequalities, and logarithmic coefficient.')


def small_graphs():
    checked = 0
    for n in range(1, 6):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            edges = [e for i,e in enumerate(pairs) if mask >> i & 1]
            side = next((s for s in product(range(2), repeat=n)
                         if all(s[a]!=s[b] for a,b in edges)), None)
            if side is None:
                continue
            checked += 1
            components = {}
            actual = {(): Fraction(1)}  # color vectors
            model = {(): Fraction(1)}   # level vectors
            for v in range(n):
                nbr = {a for a,b in edges if b==v}
                child = [j for j,vertices in components.items() if vertices & nbr]
                old = set().union(*(components.pop(j) for j in child))
                components[v] = old | {v}
                colors = defaultdict(Fraction)
                for cs, prob in actual.items():
                    top = max(((cs[a]+1)//2 for a in old), default=0)
                    pair = (2*top-1, 2*top)
                    legal = [c for c in pair if top and all(
                        (cs[a]==c)==(side[a]==side[v]) for a in old if cs[a] in pair)]
                    choices = legal or [2*top+1, 2*top+2]
                    for c in choices:
                        assert all(cs[a]!=c for a in nbr)
                        colors[cs+(c,)] += prob/len(choices)
                actual = colors
                levels = defaultdict(Fraction)
                for ls, prob in model.items():
                    if not child:
                        levels[ls+(1,)] += prob
                    else:
                        m = max(ls[j] for j in child)
                        keep = Fraction(1, 2**(sum(ls[j]==m for j in child)-1))
                        levels[ls+(m,)] += prob*keep
                        if keep!=1:
                            levels[ls+(m+1,)] += prob*(1-keep)
                model = levels
            observed = defaultdict(Fraction)
            for cs, prob in actual.items():
                ls = tuple((c+1)//2 for c in cs)
                assert len(set(cs)) <= 2*max(ls)
                observed[ls] += prob
            assert observed==model and sum(observed.values())==1
    print('Checked all coloring branches against the level law on', checked,
          'ordered bipartite graphs with 1 through 5 vertices.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('This certificate requires assertions enabled')
    small_graphs()
    verify(*profile())
