"""Exact scalar dual checks, from edge types and the three time windows."""
from fractions import Fraction as Q
from itertools import combinations_with_replacement
from pathlib import Path
import csv

def test(ok, detail):
    if not ok:
        raise ValueError(detail)

def evaluate(name,s,p,a,b,A,rho,listed):
    half=Q(1,2)
    w=1-s
    B=1-A
    C=A-B
    # Budget inequalities and the one- and two-designation induction use
    # affine functions of the retention probability. Check both extremes.
    test(0<=B<=A and 0<=C<=A and A+B<=1 and 2*B<=1 and B+C==A and p*C<=(1-p)*B,"weights")
    for q in (1-b,Q(1)):
        test(q*(A+B)>=A and 2*q*(A+B)>=2*A,"isolated designations")
        for K in (0,1):
            test(2*A+C*K>=2*A and A+q*(A+B)+C*K>=2*A,("induction",q,K))
    first_price=(1-w*p)/2
    c=first_price+w*p*A
    d=c-half
    e=w*(A-half)
    bonus=[1-w*p-c,half,s/2]
    test(min(d,e,*bonus)>=0,"loss or gain sign")
    cases=0
    for i,j in combinations_with_replacement(range(3),2):
        for chosen in ([False,True] if i==j else [False]):
            categories=[first_price,half,Q(0)]
            available=categories[i]+categories[j]
            if (i,j)==(0,2):
                available+=w*p*A
            if i==2:
                available+=w*B+s*(1+int(chosen))/2
            lower=c-d*(i>=1)-e*(i==2)+(bonus[i] if chosen else 0)
            test(available>=lower,("edge type",i,j,chosen,available,lower))
            cases+=1

    # Survival term (1-t)^(n-1): integrate each window directly and add
    # the losses for both endpoints being free at a threshold.
    u,v=1-a,1-b
    def basis(n):
        limits=[Q(1),u**n,v**n,Q(0)]
        integrals=[(x-y)/n for x,y in zip(limits,limits[1:])]
        return c-d*limits[1]-e*limits[2]+sum(x*y for x,y in zip(bonus,integrals))
    file=Path(__file__).resolve().parent / 'results' / (name+'.csv')
    with file.open("w",newline='') as out:
        writer=csv.writer(out)
        writer.writerow(['n','L_n','margin','tabulated floor'])
        for n,h in enumerate(listed,1):
            L=basis(n)
            scale=180000 if name=='original' else 1480000
            shifted=(L-rho)*n*scale
            test(shifted//1==h and L>=rho,("degree",n,L,rho,h))
            writer.writerow([n,L,L-rho,shifted//1])
    # n(L_n-c) = gain_1 minus the following two terms (slope*n+offset)*base^n.
    # Their forward drops have the sign of an affine expression in n; record
    # its value at 14 and its slope. Thus this covers infinitely many degrees.
    for slope,offset,base in [(d,bonus[0]-bonus[1],u),(e,bonus[1]-bonus[2],v)]:
        drop14=(14*slope+offset)-base*(15*slope+offset)
        grow=(1-base)*slope
        test(0<base<1 and drop14>0 and grow>=0,"monotone tail")
        print(name,"tail decrease factors",base,drop14,grow)
    test(basis(14)>c>=rho,"positive tail")
    if name=="revised":
        test(basis(6)==rho and c>rho and rho>Q('0.55351918094'),"tight degree and claim")
    print(name,"edge cases",cases,"first 14 degrees verified, tail n>=14; c =",c,"rho =",rho)

evaluate('original',Q(4,15),Q(1,2),Q(2,15),Q(1,3),Q(2,3),Q(101,180),
         [11533,5422,2531,1197,579,278,123,56,64,151,322,580,920,1333])
evaluate('revised',Q(10,37),Q(13,27),Q(1,8),Q(13,40),Q(27,40),Q(20421985367039,36372480000000),
         [91952,39243,15061,4854,1063,0,37,584,1519,2899,4813,7324,10447,14154])
from envelope import verify as verify_ceiling
verify_ceiling()
from small_graphs import verify as verify_small_graphs
verify_small_graphs()
print('PASS')
