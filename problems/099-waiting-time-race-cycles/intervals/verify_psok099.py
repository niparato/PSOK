#!/usr/bin/env python3
"""Independent prefix automaton plus interval lower probabilities."""
from fractions import Fraction as F
from functools import lru_cache
from decimal import Decimal
G=1<<96

def word(i,j=None):
    return 'H'*i if j is None else 'H'*i+'T'+'H'*j
A,B,C=word(37),word(1,22),word(9,12)

@lru_cache(None)
def automaton(w):
    m=len(w)
    return tuple(tuple(max(k for k in range(min(m,i+1)+1)
                       if (w[:i]+ch).endswith(w[:k]))
                       for ch in 'HT') for i in range(m))

def prefix_lower(w,lo,hi,L=1500):
    """Every state mass and first-hit mass rounded independently down."""
    assert 0<lo<=hi<1
    Q=automaton(w)
    h,q=lo,1-hi
    a,b=h.numerator,h.denominator
    c,d=q.numerator,q.denominator
    cur=[G]+[0]*(len(w)-1)
    f=[0]; s=[G]
    for _ in range(L):
        nxt=[0]*(len(w)+1)
        for i,x in enumerate(cur):
            j,k=Q[i]
            nxt[j]+=x*a//b
            nxt[k]+=x*c//d
        f.append(nxt.pop())
        s.append(sum(nxt))
        cur=nxt
    return f,s

def twice_score(U,V):
    f,_=U; g,s=V
    return sum(x*(2*z+y) for x,y,z in zip(f,g,s))

def fmt(n,d=2*G**2,digits=9):
    scale=10**digits
    t=n*scale//d
    return f'{t//scale}.{t%scale:0{digits}d}'

def reproduce():
    lo,hi=F(969998,10**6),F(970002,10**6)
    laws=[prefix_lower(w,lo,hi) for w in (A,B,C)]
    print('Reproduction with downward rounding, G=2^96, L=1500:')
    for i in range(3):
        n=twice_score(laws[i],laws[(i+1)%3])
        print('ABC'[i]+'ABC'[(i+1)%3],fmt(n),n)
        assert n>G**2

# Faster endpoint checker for H^h and H^i T H^j.
# A separate precision from the independent reproduction above.
R=1<<384
def fast_law(w,p,L,grid=R,tight=False):
    R=grid
    q=1-p; h=w.count('H'); m=len(w)
    assert w.count('T')<=1
    def scaled(s):return s.numerator*R//s.denominator
    a,d=p.numerator,p.denominator
    f=[0]*(L+1); S=[R]*(L+1)
    if h==m:
        c=scaled(p**h); v=scaled(q*p**h)
        for t in range(m,L+1):
            f[t]=c if t==m else v*S[t-m-1]//R
            S[t]=S[t-1]-f[t]
    else:
        k=min(w.index('T'),m-1-w.index('T'))
        c=scaled(q*p**h); v=scaled(q*p**(h-k)); E=0
        for t in range(m,L+1):
            # floor the entire sum, not each signed contribution
            E=(a*E*R+d*(v*f[t-m+k]-c*f[t-m]))//(d*R)
            f[t]=c*S[t-m]//R-E
            S[t]=S[t-1]-f[t]
    assert min(f)>=0 and min(S)>=0 and max(f)<=R and max(S)<=R, (w,p,L)
    # Error on complete waiting-time PMF through L, in sum of absolute errors.
    e=2*q*L
    if tight:
        k=0 if h==m else min(w.index('T'),m-1-w.index('T'))
        e=2*q*p**(h-k)*L
    rho=F(3*L+2,R)
    error=L*rho*3**(-(-e.numerator//e.denominator))
    return f,S,error

def fast_point(words,p,L=None):
    if L is None:L=max(max(map(len,words)), (24*p.denominator+(p.denominator-p.numerator)-1)//(p.denominator-p.numerator))
    laws=[fast_law(w,p,L) for w in words]
    return [F(twice_score(laws[i][:2],laws[(i+1)%3][:2]),2*R**2)
            -laws[i][2]-laws[(i+1)%3][2] for i in range(3)]

def mean_upper(w,lo,hi):
    q=1-hi
    if set(w)=={'H'}:
        return (lo**(-len(w))-1)/(1-lo)
    if w.count('T')==1:
        i=w.index('T');j=len(w)-1-i;k=min(i,j)
        return (lo**(-k)-1)/(1-lo)+1/(lo**(i+j)*q)
    return sum(1/(lo**w[:k].count('H')*q**w[:k].count('T'))
               for k in range(1,len(w)+1) if w.endswith(w[:k]))

def curve_penalty(words,lo,hi):
    means=[mean_upper(w,lo,hi) for w in words]
    return [min(means[i],means[(i+1)%3])*(hi-lo)**2/(4*lo*(1-hi))
            for i in range(3)]

def certify(words,lo,hi,depth=20):
    """Exact endpoint interpolation; subdivide only when needed."""
    cached={}
    def get(p):
        if p not in cached:cached[p]=point(words,p)
        return cached[p]
    def go(a,b,d):
        va,vb=get(a),get(b)
        if min(va+vb)<=F(1,2):return None
        bounds=[min(x,y)-err for x,y,err in zip(va,vb,curve_penalty(words,a,b))]
        if min(bounds)>F(1,2):return bounds,1
        if not d:return None
        m=(a+b)/2
        left=go(a,m,d-1)
        if left is None:return None
        right=go(m,b,d-1)
        if right is None:return None
        return [min(x,y) for x,y in zip(left[0],right[0])],left[1]+right[1]
    return go(lo,hi,depth)

def det(M):
    """Bareiss integer determinant with independent row pivoting."""
    z=[list(row) for row in M]; n=len(z); prev=1; sign=1
    for k in range(n-1):
        r=next((i for i in range(k,n) if z[i][k]),None)
        if r is None:return 0
        if r!=k:z[r],z[k]=z[k],z[r];sign=-sign
        pivot=z[k][k]
        for i in range(k+1,n):
            for j in range(k+1,n):
                x=z[i][j]*pivot-z[i][k]*z[k][j]
                z[i][j],rem=divmod(x,prev)
                assert rem==0
            z[i][k]=0
        prev=pivot
    return sign*z[-1][-1]

def exact_edge(u,v,p):
    """Exact rational score, using the border PGF from the baseline solution."""
    a,d=p.numerator,p.denominator;b=d-a
    m,n=len(u),len(v); T=automaton(v)
    P=[[[int(i==j) for j in range(n)] for i in range(n)]]
    for k in range(m):
        nxt=[[0]*n for i in range(n)]
        for i in range(n):
            for j,x in enumerate(P[-1][i]):
                for z,c in zip(T[j],(a,b)):
                    if z<n:nxt[i][z]+=c*x
        P.append(nxt)
    h=u.count('H'); c=a**h*b**(m-h)
    K=[[c*P[m][i][j] for j in range(n)] for i in range(n)]
    for k in range(1,m+1):
        if u[:k]!=u[-k:]:continue
        j=m-k
        h=u[k:].count('H')
        c2=a**h*b**(j-h)
        for r in range(n):
            for s in range(n):
                K[r][s]+=c2*(d**(2*m-2*j)*P[j][r][s]-d**(2*m-2*j-1)*P[j+1][r][s])
    y=[c*sum(d*x+z for x,z in zip(P[m-1][i],P[m][i])) for i in range(n)]
    D=det(K);assert D>0
    C=[row.copy() for row in K]
    for i in range(n):C[i][0]=y[i]
    return F(det(C),2*D)

# Use exact point scores for arbitrary short words.
def point(words,p):
    if all(w.count('T')<=1 for w in words):
        if max(map(len,words))*(1-p)<=F(17,10):
            return fast_point(words,p)
        means=[mean_upper(w,p,p) for w in words]
        L=max(max(map(len,words)),int(24/(1-p))+1,
              int(16*max(min(means[i],means[(i+1)%3]) for i in range(3)))+1)
        laws=[fast_law(w,p,L,tight=True) for w in words]
        return [F(twice_score(laws[i][:2],laws[(i+1)%3][:2]),2*R**2)
                -laws[i][2]-laws[(i+1)%3][2] for i in range(3)]
    if max(map(len,words))<=12:
        return [exact_edge(words[i],words[(i+1)%3],p) for i in range(3)]
    def edge(u,v):
        if u.count('T')<=1 and v.count('T')<=1:
            L=max(len(u),len(v),int(24/(1-p))+1,int(16*min(mean_upper(u,p,p),mean_upper(v,p,p)))+1)
            a,b=fast_law(u,p,L,tight=True),fast_law(v,p,L,tight=True)
            return F(twice_score(a[:2],b[:2]),2*R**2)-a[2]-b[2]
        if len(v)<=len(u):return exact_edge(u,v,p)
        return 1-exact_edge(v,u,p)
    return [edge(words[i],words[(i+1)%3]) for i in range(3)]

if __name__=='__main__':
    reproduce()
    lo,hi=F('0.969959755'),F('0.970165452')
    cert=certify((A,B,C),lo,hi)
    assert cert is not None
    print('Expanded interval:',lo,hi,'cells',cert[1], 'bounds',*[fmt(x.numerator,x.denominator,12) for x in cert[0]])
    for p,ws in [(F('0.969959754'),(B,A,C)),(F('0.970165453'),(A,C,B))]:
        x=point(ws,p)[0]; assert x>F(1,2); print('Exterior reverse edge',p,fmt(x.numerator,x.denominator,12))
