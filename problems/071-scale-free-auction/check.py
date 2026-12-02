"""Exact finite certificate for the partial bound in PROOF.md (Python 3.12)."""
from fractions import Fraction as F
from itertools import product

b, c, g, r, L = map(F, ('.199', '.021', '.896', '2.47', '.52489'))
a = 1-b-c
N = 32

def top(q, g):
    return 2*g*q/(g+(1-g)*q)

def certify():
    assert a >= 2*b and a > L and b >= c > 0 and 0 < g < 1 < g*r
    assert a+(b-c)+2*c == 1
    d = 2*c-(a-L)*(1-g)/g
    assert d > 0
    H = d*d/(4*c)
    # Coefficients multiplying (1-q)^(j+1), in b*k + c*(G-top).
    A = [2*(b/r*(j+1)*(1-1/r)**j + c*g*(1-g)**j)/(j+2)
         for j in range(N+1)]
    for i in range(1000):
        lo, hi = F(i, 1000), F(i+1, 1000)
        z = 1-(lo+hi)/2
        value = sum(h*z**(j+1) for j, h in enumerate(A))
        slope = -sum((j+1)*h*z**j for j, h in enumerate(A))
        for q in (lo, hi):
            line = value + slope*(q-(lo+hi)/2)
            assert a+c*top(q,g)+line-H*q-L*(2-q) > 0, (i,q)

def old_triangle():
    # Upper bounds for the actual revenues on one triangle, not lower bounds.
    q, g0, r0, a0, b0, c0 = map(F, ('.092065', '.884695', '2.468455',
                                             '.784809', '.198256', '.016935'))
    z = (1-q)*(1-1/r0)
    k = 2*(1-q)/r0*(sum(F(j+1,j+2)*z**j for j in range(N+1))
                        + z**(N+1)/(1-z))
    z = (1-q)*(1-g0)
    G = top(q,g0)+2*g0*(1-q)*(sum(z**j/(j+2) for j in range(N+1))
                              + z**(N+1)/(1-z))
    assert (a0+b0*k+c0*G)/(2-q) < F('.52484') < L

def small_cases(a=a,b=b,c=c,g=g,r=r,L=L):
    # Enumerate deterministic branches, profiles, and unilateral misreports.
    grid = tuple(map(F, (0, 1, 2, 3, 4, 5)))
    branches = ((1,1,0), (r,r,0), (g,r,0), (r,g,1))
    def outcome(x,y,l,h,priority):
        if x >= l*y and (y < h*x or priority == 0):
            return (1,0,l*y,0)
        if y >= h*x:
            return (0,1,0,h*x)
        return (0,0,0,0)
    for l,h,p in branches:
        for x,y in product(grid,repeat=2):
            X,Y,P,Q = outcome(x,y,l,h,p)
            assert X+Y <= 1 and x*X >= P >= 0 and y*Y >= Q >= 0
            assert outcome(2*x,2*y,l,h,p) == (X,Y,2*P,2*Q)
            for v in grid:
                X1,_,P1,_ = outcome(v,y,l,h,p)
                _,Y1,_,Q1 = outcome(x,v,l,h,p)
                assert x*X-P >= x*X1-P1 and y*Y-Q >= y*Y1-Q1
    # I.i.d. uniform on each nonempty subset: check actual branch revenues
    # against the kernel mixture. Only point masses here need be regular.
    for mask in range(1,1<<len(grid)):
        S = [v for i,v in enumerate(grid) if mask & (1<<i)]
        rev = kernel = 0
        for x,y in product(S,repeat=2):
            rev += sum(w*sum(outcome(x,y,*B)[2:])
                       for w,B in zip((a,b-c,c,c),branches))
            kernel += a*min(x,y)+2*b*r*y*(x>=r*y)+2*c*g*y*(x>=g*y)
        assert rev == kernel
        if len(S)==1:
            assert rev >= L*S[0]


# Follow-up certificate. All tables contain exact rational bounds or their floors.
from functools import lru_cache
from indep_check import Curve

def search_candidates():
    g0,r0,w0,eps = map(F, ('.913549','2.196982','.331177','.000001'))
    count=0
    for d in range(1,5):
        for bits in product(range(2), repeat=2*d-1):
            qs=[F(3+bits[j],32*4**j) for j in range(d)]
            ws=[F(2+bits[d+j-1],2*4**(j+1)) for j in range(1,d)]
            ws=[1-sum(ws)]+ws
            assert all(w>0 for w in ws) and sum(ws)==1
            f=Curve([(u,sum(w*min(u/q,(1-u)/(1-q)) for q,w in zip(qs,ws)))
                     for u in sorted({F(0),F(1),*qs})])
            _, opt=f.benchmark()
            rev=(1-2*(w0+eps))*f.area_revenue()
            for t in (g0,r0):
                rev+=(w0-eps)*(t-eps)/(t+eps)*f.kernel(t+eps)[0]
            assert rev > F('.532137')*opt > 0
            count+=1
    assert count==170
    print(f'No candidate-mechanism counterexample in {count} regular polygon tests.')

A,B,G,R,T=map(F,('.414','.293','.905','2.335','.53045'))

def compare_curves():
    q=F('.092065')
    f=Curve([(F(0),F(0)),(q,F(1)),(F(1),F(0))])
    assert (a+b*f.kernel(r)[1]+c*f.kernel(g)[1]) < F('.526')*f.benchmark()[1]
    for q in (F('.1'),F('.3'),F('.7')):
        upper=[(F(0),F(0)),(q/4,F('.3')),(q,F(1))]
        f0=Curve(upper+[(F(1),F(0))])
        for end in (F(0),F('.2')):
            f=Curve(upper+[((1+q)/2,F('.7')),(F(1),end)])
            E=f.area_revenue()-f0.area_revenue()
            assert 0<E<=1-q and f.benchmark()==f0.benchmark()
            assert f.kernel(G)[0] >= f0.kernel(G)[1]+G*E
            assert f.kernel(R)[0] >= f0.kernel(R)[1]-2*R*q/(1+(R-1)*q)*E

def followup_certificate(A,B,G,R,T,domains,nv,ns):
    assert A>0 and B>0 and 0<G<1<G*R and A<T<A+B*G

    scale=10**8
    def down(z):return (z*scale).__floor__()

    edges=[F(1)]
    for end,n in ((1/G,32),(1/G**2,64),(R,144),(F(4),32)):
        start=edges[-1];assert end>start
        edges.extend(start+(end-start)*j/n for j in range(1,n+1))
    # First chord: sale quantile from the current point to the maximum.
    generic={}
    for i in range(nv):
        l,h=F(i,nv),F(i+1,nv)
        for j,y in enumerate(edges):
            if l*y>1:continue
            if j==len(edges)-1:
                # Unbounded final cell: pi >= G*y*l_actual. Combine BEFORE bounding y.
                generic[i,j]=(A-T+B*G)*l*y+(T-A)*l
                continue
            Y=edges[j+1];cost=(A-T)*min(h*(Y-1),1-l)
            if y>=1/G:
                m=l*(Y-1)/((G*Y-1)*(1-l)+(Y-1)*l)
                cost+=B*G*y*m
            generic[i,j]=cost

    @lru_cache(1)
    def rows(k):
        s,S=F(k,ns),F(k+1,ns)
        ans=[]
        for i in range(nv):
            l,h=F(i,nv),F(i+1,nv)
            row=[]
            for j,y in enumerate(edges):
                if (i,j) not in generic:continue
                cost=generic[i,j]
                if y<1/G:
                    if h<s or edges[j+1]<1+(1/G-1)*s*(1-h)/(h*(1-s)):continue
                else:
                    if l>S:continue
                    if j<len(edges)-1:
                        Y=edges[j+1]
                        if Y<=1/G**2:
                            den=(1-s)*(G*Y-1)+(1/G-1)*s
                            m=s*(1/G-1)/den
                        elif l:
                            ss=max(s,l);f=(G*Y-1/G)/(Y-1/G)
                            m=1/((1-f)/ss+f/l)
                        else:m=F(0)
                        cost=max(cost,(A-T)*min(h*(Y-1),1-l)+B*G*y*m)
                row.append((j,down(cost)))
            assert row
            ans.append(row)
        return ans

    coeff=[2*B*(1/R*(j+1)*(1-1/R)**j+G*(1-G)**j)/(j+2) for j in range(N+1)]
    @lru_cache(None)
    def prices(lo,hi):
        mid=(lo+hi)/2;z=1-mid
        V=sum(h*z**(j+1) for j,h in enumerate(coeff))
        D=-sum((j+1)*h*z**j for j,h in enumerate(coeff))
        # Baseline excludes the discounted offers from upper opposing quantiles.
        base=min(A+V+D*(q-mid)-T*(2-q) for q in (lo,hi))
        base-=(1-lo)*max(0,2*B*R*hi/(1+(R-1)*hi)-A-B*G)
        # q-dependent part of each cell cost. Jensen lower bound for the markup increment.
        H=1-hi+R*hi
        gain=[]
        for y in edges:
            t=min(y,R);J=t*(1-hi)+R*hi
            m=R*(1-hi)*(t-1)*(1/(H*J)+(t-1)/(J*(H+J)))
            pi=G*y/(hi+(1-hi)*G*y) if y<1/G else 0
            gain.append(down(B*(m+pi)))
        return base,gain
    def cell(lo,hi,k,depth):
        mid=(lo+hi)/2
        base,gain=prices(lo,hi)
        tot=sum(min(c+gain[j] for j,c in row) for row in rows(k))
        if base+2*min(lo*tot,hi*tot)/(scale*nv)<=0:
            assert depth<18,(lo,hi,k)
            cell(lo,mid,k,depth+1);cell(mid,hi,k,depth+1)
    for k in range(ns):
        if F(k,ns)<=G:
            for lo,hi in domains:cell(lo,hi,k,0)
    print(f'Certified ratio >= {T} on {domains}.')


def candidate_box():
    a,b,g,r,t=map(F,('.33764','.33117','.913550','2.196983','.532137'))
    eps=F('.000001');w=F('.331177')
    assert a<=1-2*(w+eps) and b<=(w-eps)*(g-2*eps)/g and b<=(w-eps)*(r-2*eps)/r
    q=F('.26')
    assert a+b*(g-2*eps)>=2*(w+eps)*r*q/(1+(r-1)*q)
    followup_certificate(a,b,g,r,t,[(F(0),F('.04')),(q,F(1))],192,48)

if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('run without -O')
    small_cases()
    old_triangle()
    certify()
    print('Passed: small-profile and i.i.d. revenue checks; old triangle comparison;')
    print('all 1000 rational intervals certify the unrestricted lower bound 0.52489.')
    search_candidates()
    compare_curves()
    assert A+2*B==1
    small_cases(A,B,B,G,R,T)
    followup_certificate(A,B,G,R,T,[(F(0),F(1))],384,96)
    candidate_box()
