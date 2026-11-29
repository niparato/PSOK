"""Rational geometry and positive margins for the obstacle bound."""
from fractions import Fraction as F
from itertools import combinations
from math import isqrt

p = F(3,2)


def vertices(planes):
    """Intersect all pairs and retain feasible points of ax+bz <= d."""
    result = set()
    for (a,b,d),(e,f,g) in combinations(planes,2):
        det = a*f-e*b
        if det:
            x, z = F(d*f-b*g, det), F(a*g-e*d, det)
            if all(h*x+k*z <= l for h,k,l in planes):
                result.add((x,z))
    return result


def geometry(t,b,center_z,D):
    # Change of variables z=y/sqrt(3) in the two original strips.
    right = vertices([(1,-1,1),(-1,1,t-1),(1,0,1),(1,-3,1)])
    left = vertices([(-1,-3,0),(1,3,2*b),(-1,0,0),(0,-1,0)])
    assert right=={(1,0),(1,t),(1-3*t/2,-t/2)}
    assert left=={(0,0),(2*b,0),(0,2*b/3)}
    gap = min((min(x+sign*3*z for x,z in right) -
               max(x+sign*3*z for x,z in left))/2 for sign in (-1,1))
    assert gap==(1-3*t-2*b)/2 and gap>0
    farthest=max((x-F(1,2))**2+3*(z-center_z)**2 for x,z in right|left)
    assert farthest < D**2/4
    widths=[]
    for poly in (right,left):
        directions = ([x for x,z in poly],[(x+3*z)/2 for x,z in poly],
                      [(-x+3*z)/2 for x,z in poly])
        widths.append([max(vec)-min(vec) for vec in directions])
    assert widths==[[3*t/2,3*t,3*t/2],[2*b,b,2*b]]
    return farthest,gap


def final_margins(h,t,b,D,s,a,c,center_z):
    max_d2,gap = geometry(t,b,center_z,D)
    assert 4*p*p>=3*(p+h)**2
    return [s*s-h*(3+h)/3, D**2/4-max_d2, t/4-h-s-a,
            (b-F(1,4))/2-h-7*s/4-c, gap-c, 3*a*a-2*D*h, 2*c*c-2*D*h]


h,t,b,D,s,a,c=map(F,['1/5060','.10451','.32868','1.0696','.0140586','.0118712','.0145395'])
margins=final_margins(h,t,b,D,s,a,c,b/3)
expected = list(map(F,['13232865923/4800675000000000000','537/625000000',
                       '181/2530000000','1627/5060000000','31/2000000',
                       '3704039/395312500000000','13824973/506000000000000']))
assert margins==expected and min(margins)>0
print('h=1/5060; all six vertices regenerated; seven margins:', *margins)
h,t,b,D,s,a,c=map(F,['1/5200','13/125','329/1000','11/10','1387/100000','1193/100000','3/200'])
margins=final_margins(h,t,b,D,s,a,c,F(1,10))
assert margins[4]==0 and all(x>0 for i,x in enumerate(margins) if i!=4)
h,t,b,D,W=map(F,['1/7000','14/125','639/2000','16/15','309/25000'])
_,gap=geometry(t,b,b/3,D)
assert gap>=W and W**2/D>h
for r,k,m in [(t/4,1,3*t),((b-F(1,4))/2,F(5,4),5*b/2)]:
    u=r-W-k*h
    assert u>0 and u**2>2*h*(k*k*(p+h)+(2*k+1)*(m+h))/3
print('intermediate strip bounds for 1/5200 and 1/7000 passed')

def sqrt_down(x):
    scale=10**8
    n=isqrt((scale**2*x.numerator)//x.denominator)
    assert n*n<=scale**2*x<(n+1)**2
    return F(n,scale)


h=F(1,5059)
b=F(1,4)
s=sqrt_down(h*(3+h)/3)
for j in range(3):
    D=sqrt_down(1+4*b*b/3)
    U=sqrt_down(D*h)
    V=sqrt_down(2*D*h/3)
    t=4*(V+h+s)
    b=F(1,4)+2*(U+h+7*s/4)
excess=3*t+2*b+2*U-1
assert excess==F(1035109,101180000000)>0
print('infeasible at 1/5059 within this estimate, excess',excess)
