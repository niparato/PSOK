"""Arb outward-rounded checks of the finite conditions in SOLUTION.md.
Usage: python lower.py (python-flint 0.9.0). Angles used as box boundaries are rational.
"""
from fractions import Fraction as F
from functools import lru_cache
from collections import Counter
from pathlib import Path
import json
from flint import arb, ctx, fmpq

ctx.prec = 192
here = Path(__file__).resolve().parent

def ball(q):
    q=F(q)
    return arb(fmpq(q.numerator,q.denominator))

pi=arb.pi()
A=3*arb(3).sqrt()/4
kappa=ball('0.461134488')
R=ball('0.171120001')
Q=(9+6*arb(3).sqrt()).sqrt()/2
max_one=((207+33*arb(33).sqrt())/128).sqrt()
assert max_one < A+kappa and Q < A+2*kappa and 2*A < A+3*kappa

def basic(n,b,r):
    angle = pi/b
    s,c = angle.sin(),angle.cos()
    if s>r:
        return 'arc length'
    assert s<r
    E=((ball(F(2*n-2,b)-1)*A+kappa)*r**2
       +s*(r**2-s**2).sqrt()-s*c)
    if E<0:
        return 'area'
    return None

@lru_cache(maxsize=None)
def arc(t):
    angle=ball(t)
    s,c=angle.sin(),angle.cos()
    assert s>0 and s<R
    h=(R**2-s**2).sqrt()
    a=c-h
    return s,a,angle-s*a,2*s**2+c*(R**2-2*s**2)/h

def marked_edge(b,d,eps,lo,hi):
    # When a cell has one marked edge, z is its length divided by R.
    # The normalized sum of its two triangle areas is at most f(z).
    e=ball(eps)
    assert 0 < lo < d < hi and ball(hi).sin() < R
    assert 2<A+2*(kappa-e) and Q<A+2*(kappa-e) and 2*A<A+3*(kappa-e)
    sd,ad,gd,slope=arc(d)
    def tangent(t):
        return gd+slope*(t-ball(d))
    @lru_cache(maxsize=None)
    def loss(t):
        return tangent(ball(t))-arc(t)[2]
    budget=2*e*R**2
    assert loss(lo)>budget and loss(hi)>budget
    area=(88-b)*A*R**2+b*(kappa-e)*R**2+b*tangent(pi/b)
    assert area<pi,(b,'total area')
    lines=[]
    # For f(z)=z/2+z*sqrt(1-z²/4), all these tangents have positive slope.
    for i in range(125,161):
        z=ball(F(i,100))
        h=(1-z*z/4).sqrt()
        f=z/2+z*h
        m=arb(1)/2+2*h-1/h
        assert m>0
        lines.append((f-m*z,m))
    def interval_loss(x,y):
        if x<=d<=y:
            return arb(0)
        return (loss(y) if y<d else loss(x)).max(0).lower()
    def classify(x,y,u,v):
        j=(interval_loss(x,y)+interval_loss(u,v)).lower()
        if j>=budget:
            return 'J'
        wmax=(budget-j).upper()
        assert wmax>=0
        sx,ax,*_=arc(x)
        sy,ay,*_=arc(y)
        su,au,*_=arc(u)
        sv,av,*_=arc(v)
        # Components of the difference of the two radial reference points
        # in the bisector frame. a(t) and sin(t) are increasing in this window.
        dx=(ay-au).max(av-ax).max(0).upper()
        dy=(ay+av)*ball((y+v)/2).sin()
        B=((dx**2+dy**2).sqrt()/R).upper()
        sigma=sx.min(su).lower()
        assert sigma>0
        zmax=(B+wmax/sigma**2).upper()
        target=(A+kappa-e+j/(2*R**2)).lower()
        if zmax<=ball(F(8,5)):
            if zmax/2+zmax*(1-zmax**2/4).sqrt()<=target:
                return 'monotone'
        for intercept,m in lines:
            # f(z)-w/(2R²) is dominated by this affine function of w.
            if (intercept+m*B<=target and
                intercept+m*zmax-wmax/(2*R**2)<=target):
                return 'tangent'
        return None
    stats=Counter()
    deepest=0
    stack=[(lo,hi,lo,hi,0)]
    with (here/'results'/f'angle-boxes-{b}.jsonl').open('w') as logfile:
        while stack:
            x,y,u,v,depth=stack.pop()
            deepest=max(deepest,depth)
            reason=classify(x,y,u,v)
            if reason:
                print(json.dumps([str(x),str(y),str(u),str(v),reason]),file=logfile)
                stats[reason]+=1
                continue
            assert depth < 36, ('unresolved',b,x,y,u,v)
            # Four closed children share a midpoint with their neighbors.
            h,k=(x+y)/2,(u+v)/2
            for i,j in [(x,h),(h,y)]:
                for l,m in [(u,k),(k,v)]:
                    stack.append((i,j,l,m,depth+1))
            stats['split']+=1
    assert sum(v for k,v in stats.items() if k!='split') == 3*stats['split']+1
    return {'reason':'coupled arcs','max_depth':deepest,'counts':dict(stats),
            'total_area_gap_lower':str((pi-area).lower())}

def verify():
    rows={21:('0.146','0.002527'),22:('0.1415','0.009582'),23:('0.1335','0.008241')}
    for n,r in [(45,R),(57,ball('0.151115615647101'))]:
        for b in range(3,n):
            basic_reason=basic(n,b,r)
            if basic_reason:
                result={'reason':basic_reason}
            else:
                assert n==45 and b in rows
                d,e=map(F,rows[b])
                result=marked_edge(b,d,e,F('0.100'),F('0.1695'))
            print(json.dumps({'n':n,'b':b,**result}),flush=True)

if __name__=='__main__':
    verify()
