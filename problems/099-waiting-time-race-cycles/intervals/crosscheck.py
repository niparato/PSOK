#!/usr/bin/env python3
"""Compare independent prefix-chain bounds, border/determinant scores and fast laws."""
from verify_psok099 import *
def check_edge(u,v,p,L):
    U,V=prefix_lower(u,p,p,L),prefix_lower(v,p,p,L)
    x=F(twice_score(U,V),2*G**2)
    y=1-F(twice_score(V,U),2*G**2)
    z=exact_edge(u,v,p)
    assert x<=z<=y
    return x,y,z
def main():
    for p,ws,L in [(F('0.969959755'),(A,B,C),1500),
                   (F('0.970165452'),(A,B,C),1500),
                   (F('0.716'),('THHHHHHHHHH','THTHT','HTHHHTHH'),1500),
                   (F('0.855'),('H'*17,'HHT'+'H'*14,'THHTHH'),4000)]:
        for i in range(3):
            u,v=ws[i],ws[(i+1)%3]
            x,y,z=check_edge(u,v,p,L)
            a=fmt(x.numerator,x.denominator,12)
            b=fmt(y.numerator,y.denominator,12)
            c=fmt(z.numerator,z.denominator,12)
            print(str(p),i,a,b,c)
    print('All 12 cross-checks passed.')
if __name__=='__main__':main()
