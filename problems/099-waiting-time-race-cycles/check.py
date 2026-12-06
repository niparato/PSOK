"""Exact certificate for the common-bias races in PROOF.md."""
from fractions import Fraction as F
from itertools import product


def require(ok, message):
    if not ok:
        raise ArithmeticError(message)


def profile(w):
    return tuple((b, w[:b].count('H')) for b in range(1, len(w)+1)
                 if w.endswith(w[:b]))


def powers(w, a, d, max_m):
    # P[j] = (d*Q_w)^j, excluding transitions to the absorbing state.
    n = len(w)
    transitions = []
    for i in range(n):
        edges = []
        for s, mass in [('H', a), ('T', d-a)]:
            u = w[:i] + s
            k = max(k for k in range(len(u)+1) if u.endswith(w[:k]))
            if k < n:
                edges.append((k, mass))
        transitions.append(edges)
    P = [[[int(i == j) for j in range(n)] for i in range(n)]]
    for _ in range(max_m):
        X = P[-1]
        P.append([[sum(mass*X[k][j] for k, mass in edges) for j in range(n)]
                  for edges in transitions])
    return P


def cramer(K, y):
    # Fraction-free elimination; leave the column of x[0] until last.
    # Final two entries are Cramer determinants, up to permutation sign.
    A = [row[::-1] + [v] for row, v in zip(K, y)]
    n = len(A)
    sign = (-1)**(n*(n-1)//2)
    prev = 1
    for j in range(n-1):
        if not A[j][j]:
            i = next(i for i in range(j+1,n) if A[i][j])
            A[i], A[j] = A[j], A[i]
            sign = -sign
        pivot = A[j][j]
        for i in range(j+1,n):
            for k in range(j+1,n+1):
                A[i][k], rem = divmod(pivot*A[i][k]-A[i][j]*A[j][k], prev)
                require(rem == 0, 'nonexact elimination')
        prev = pivot
    return sign*(A[-1][-1]-A[-1][-2]), sign*A[-1][-2]


def signed_dets(prof, P, a, d):
    # Unreduced numerator and denominator of 2 W(A,B) - 1.
    # The supplied powers belong to B and prof to A.
    m, h = prof[-1]
    c = a**h * (d-a)**(m-h)
    coeff = [0]*(m+1)
    coeff[m] = c
    for b, hb in prof:
        j = m-b
        t = a**(h-hb)*(d-a)**(j-h+hb)*d**(2*(m-j)-1)
        coeff[j] += d*t
        coeff[j+1] -= t
    n = len(P[0])
    terms = [(s,P[k]) for k,s in enumerate(coeff) if s]
    K = [[sum(s*X[i][j] for s,X in terms) for j in range(n)] for i in range(n)]
    y = [c*(d*sum(r)+sum(t)) for r,t in zip(P[m-1],P[m])]
    return cramer(K,y)


def mean(prof, p):
    return sum(1/(p**h*(1-p)**(b-h)) for b,h in prof)


TRIPLE = ('H'*9,'H'*8+'T','THT')
CENTER = F(1599,2000)


def certificate(u, w, samples):
    # p=(7994+7996*t)/(10000+10000*t). Test numerator in the power basis.
    m = u[-1][0]
    D = 2*m*len(w)
    values = []
    for t in range(D+1):
        a,d = 7994+7996*t,10000*(1+t)
        if t not in samples:
            samples[t] = powers(w,a,d,9)
        num,den = signed_dets(u,samples[t],a,d)
        require(den>0,'denominator sign')
        values.append(num)
    newton = []
    fac = 1
    for k in range(D+1):
        c,r = divmod(values[0],fac)
        require(not r,'nonintegral Newton coefficient')
        newton.append(c)
        values = [b-a for a,b in zip(values,values[1:])]
        fac *= k+1
    poly = [newton.pop()]
    for k in reversed(range(D)):
        poly = [a-k*b for a,b in zip([newton[k]]+poly,poly+[0])]
    if min(poly)>0: return 1
    if max(poly)<0: return -1
    return 0


def upper_bound():
    require((CENTER-F(1,10000), CENTER+F(1,10000)) ==
            (F(7994,10000),F(7996,10000)), 'interval endpoints')
    a,d = CENTER.as_integer_ratio()
    for (u,v),k in zip(zip(TRIPLE,TRIPLE[1:]+TRIPLE[:1]), (1580,167,148)):
        g = F(*signed_dets(profile(u),powers(v,a,d,len(u)),a,d))
        require(k < 10**5*g < k+1, ('central margin',u,v))
        require(certificate(profile(u),v,{})==1, ('upper bound',u,v))
    print('Strict cycle certified on the full interval and its reflection.')


def lower_bound():
    p = CENTER
    a,d = p.as_integer_ratio()
    reps = {}
    for n in range(1,9):
        for s in product('HT',repeat=n):
            w = ''.join(s)
            reps.setdefault(profile(w),w)
    require(len(reps)==170,'profile count')
    mu = {v:mean(v,p) for v in reps}
    edges = {v:set() for v in reps}
    vertices = list(reps)
    ambiguous = 0
    for i,v in enumerate(vertices):
        w = reps[v]
        P = powers(w,a,d,8)
        samples = {}
        for u in vertices[:i]:
            g = F(*signed_dets(u,P,a,d))
            if abs(g)>4*min(mu[u],mu[v])*F(1,10000):
                sign = 1 if g>0 else -1
            else:
                sign = certificate(u,w,samples)
            if sign>=0: edges[u].add(v)
            if sign<=0: edges[v].add(u)
            ambiguous += int(sign==0)
    for u in vertices:
        for v in edges[u]:
            require(not any(u in edges[w] for w in edges[v]),'possible triangle')
    require(ambiguous==1, 'ambiguous pair count')
    print('All length-at-most-eight races checked up to profile identity;',
          ambiguous,'inconclusive pair(s) kept in both directions; no possible triangle.')


def search_nine():
    reps = {}
    for n in range(1,10):
        for letters in product('HT',repeat=n):
            w = ''.join(letters)
            reps.setdefault(profile(w),w)
    vertices = list(reps)
    require(len(vertices)==264, 'nine-letter profile count')
    edge = {v:set() for v in vertices}
    for i,v in enumerate(vertices):
        P = powers(reps[v],99,100,9)
        for u in vertices[:i]:
            num,den = signed_dets(u,P,99,100)
            require(den>0,'denominator at 99/100')
            if num>0: edge[u].add(v)
            if num<0: edge[v].add(u)
    for u in vertices:
        for v in edge[u]:
            require(not any(u in edge[w] for w in edge[v]),'short cycle at 99/100')
    print('At 99/100: no strict triangle through maximum length nine.')


# Fixed-point arrays store multiples of 1/G. Each omitted tail of a
# win-probability sum is nonnegative. See the cumulative error bound in PROOF.
G = 1 << 256


def prefix_law(v,N):
    L = 30*N
    def coef(h,q_power):
        return G*(N-1)**h // N**(h+q_power)
    f = [0]*(L+1)
    S = [G]*(L+1)
    if len(v)==1:
        m, = v
        f[m] = coef(m,0)
        S[m] -= f[m]
        c = coef(m,1)
        for t in range(m+1,L+1):
            f[t] = c*S[t-1-m]//G
            S[t] = S[t-1]-f[t]
    else:
        h,k = sum(v),min(v)
        m = h+1
        c,z = coef(h,1),coef(h-k,1)
        E = 0
        for t in range(m,L+1):
            E = ((N-1)*G*E + N*(z*f[t-m+k]-c*f[t-m]))//(N*G)
            f[t] = c*S[t-m]//G - E
            S[t] = S[t-1]-f[t]
    require(min(f)>=0 and min(S)>=0 and max(S)<=G,'fixed-point probability range')
    require(N%2==0 and 2*L*(3*L+2)*3**60*10**10<G,'score error budget')
    return f,S


def finite_score(slow,fast,N,random_tie):
    f,_ = prefix_law(slow,N)
    u,S = prefix_law(fast,N)
    return F(sum(a*(2*b+(c if random_tie else 0)) for a,b,c in zip(f,S,u)),2*G**2)


def long_cycles():
    error = F(1,10**10)
    vs = ((120,), (79,1), (38,34))
    for i in range(3):
        score = finite_score(vs[i],vs[(i+1)%3],100,True)
        require(score-error>F(501,1000), 'cycle at 99/100')
    print('At 99/100: maximum length 120 suffices (as also at 1/100).')
    for n in range(1,10):
        for a,d in ((2,3),(99,100),(9999,10000)):
            p = F(a,d)
            g = F(*signed_dets(profile('H'*n),powers('T',a,d,n),a,d))
            require(g==((1+2*p)*p**(2*n)-p)/(p*(1+p**(2*n+1))), 'run versus tail')
    N = 10000
    vs = ((12221,), (7800,400), (3800,3600))
    for i,v in enumerate(vs):
        slow = tuple(h+5 for h in v)
        fast = tuple(h-6 for h in vs[(i+1)%3])
        score = finite_score(slow,fast,N,False)
        bad = (F(51,10**6) if len(v)==2 else 0) + (F(26,10**5) if len(fast)==2 else 0)
        require(score-error>F(1,2)+bad, ('grid comparison',slow,fast))
        lower = (score-error)*10**6//1
        require(lower==(500339,500627,500426)[i], 'grid table entry')
        require(bad*10**6==(260,311,51)[i], 'grid allowance')
        print('Grid strict-win lower bound (millionths):', lower)
    for k,bound in ((1,F(51,10**6)),(5,F(26,10**5))):
        x = F(k,N-1)
        require(x/(2*(1-x))<bound,'multiple-point bound')
    require(max(sum(v)+int(len(v)==2)*5 for v in vs)==12221,'length after rounding')


if __name__ == '__main__':
    search_nine()
    upper_bound()
    lower_bound()
    long_cycles()
