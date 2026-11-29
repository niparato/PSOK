"""All coefficients for the six-case ceiling for the family of constant vertex weights.

Expand directly as sums of products of *linear factors*. Each factor depends
affinely on d; under d=(l+hX)/(1+X) its homogeneous numerator is the pair of
its values at l and h. The unused degree is supplied by factors (1+X).
"""
from fractions import Fraction as Q
from pathlib import Path
import csv

def check(ok,detail):
    if not ok:
        raise ValueError(detail)

k=Q(123,2000)
# End ranges. The derivative of d(1/2-d)/(1/2+d) has numerator 1/4-d-d^2.
check(Q(1,8)/(2*(1+Q(1,8)))<k and Q(3,8)*Q(1,8)/Q(7,8)<k and
      Q(1,4)-Q(3,8)-Q(3,8)**2<0,"outside the central intervals")

def coefficients(n,lo,hi):
    D=n+4
    def lin(x,y):
        return (x+y*lo,x+y*hi)
    d=lin(0,1)
    t=lin(1,1)
    A=lin(Q(1,2),1)
    B=lin(Q(1,2),-1)
    ell=lin(-n,n*n)
    r=lin(1+n,1-n*n)
    limit=Q(n**n,(n+1)**(n+1))
    for v in (lo,hi):
        E=n*(n*v-1)
        R=(1+v)-E
        check(min(E,R)>=0 and E/n+R/(n+1)==v,("weights",n,v))
        check(v-(1+v)/n<=0<=v-(1+v)/(n+1),("opposite signs",n,v))
    # 2k*t*B*d + 2k*A^(n+1)*ell*(1/(2n)+d)
    # + 2k*A^(n+2)*r*(1/(2(n+1))+d)
    # - 2k*B*ell*(t/n-d)*M_n - B*d^2.
    terms=[
        (2*k,[t,B,d]),
        (2*k,[A]*(n+1)+[ell,lin(Q(1,2*n),1)]),
        (2*k,[A]*(n+2)+[r,lin(Q(1,2*(n+1)),1)]),
        (-2*k*limit,[B,ell,lin(Q(1,n),Q(1,n)-1)]),
        (-1,[B,d,d]),
    ]
    coeff=[0]*(D+1)
    for mult,factors in terms:
        v=[mult]
        for a,b in factors+[(1,1)]*(D-len(factors)):
            nxt=[0]*(len(v)+1)
            for i,x in enumerate(v):
                nxt[i]+=x*a
                nxt[i+1]+=x*b
            v=nxt
        coeff=[a+b for a,b in zip(coeff,v)]
    return coeff

def verify():
    listed={8:[424680],7:[46093],6:[4150,4150,26231,121644],
            5:[300056],4:[3561843],3:[20800390]}
    prev=Q(1,8)
    terms=0
    with (Path(__file__).resolve().parent / 'results' / 'ceiling-coefficients.csv').open('w',newline='') as f:
        out=csv.writer(f)
        out.writerow(['n','left','right','power of X','coefficient'])
        for n,expected in listed.items():
            left=max(Q(1,8),Q(1,n))
            right=min(Q(3,8),Q(1,n-1))
            check(prev==left and left<right,("domain",n))
            splits=4 if n==6 else 1
            for j in range(splits):
                l=left+(right-left)*j/splits
                h=left+(right-left)*(j+1)/splits
                co=coefficients(n,l,h)
                check(len(co)==n+5 and min(co)>0 and (min(co)*10**9)//1==expected[j],
                      ("polynomial",n,l,h,min(co)))
                for i,c in enumerate(co):
                    out.writerow([n,l,h,i,c])
                terms+=len(co)
                prev=h
    check(prev==Q(3,8),"right endpoint")
    print("Six-case ceiling: 9 contiguous intervals, all",terms,"homogeneous coefficients positive; 1/2+123/2000 =",Q(1,2)+k)
if __name__=='__main__':
    verify()
