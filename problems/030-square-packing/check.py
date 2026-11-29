"""Exact separating-axis test using the actual coordinate rows; python3 check.py.
All projections are stored in the same positive units 113^3*(1-T^4)*(1+T^2).
The four paired separating axes are x,y,u=(c,-b),v=(b,c).
"""
from pathlib import Path
from itertools import product
from collections import defaultdict, Counter
from fractions import Fraction as F
import csv
import json

here = Path(__file__).resolve().parent / 'results'
P = [5, -18, -148, 18, -113]
N = 10**18
L, H = 132913295147223604, 132913295147223605
assert F("0.13291") < F(L,N) < F(H,N) < F("0.13292")
assert sum(a*L**i*N**(4-i) for i,a in enumerate(P)) > 0
assert sum(a*H**i*N**(4-i) for i,a in enumerate(P)) < 0
# P'<=-18 + 54*(0.13292)^2 < 0 on the original isolating interval.
assert -18+54*F('0.13292')**2 < 0

def add(x,y):
    return tuple(a+b for a,b in zip(x,y))

def minus(x,y):
    return tuple(a-b for a,b in zip(x,y))

def times(a,x):
    return tuple(a*v for v in x)

def poly_product(x,y):
    p = [0]*(len(x)+len(y)-1)
    for i,a in enumerate(x):
        for j,b in enumerate(y):
            p[i+j] += a*b
    return p

def reduce_poly(x):
    # Degree <=6; pseudo-division by P with the SAME scaling in every output.
    p = list(x) + [0]*(7-len(x))
    assert len(p) == 7
    for i in (6,5,4):
        top = p[i]
        p = [113*a for a in p]
        for j,k in enumerate(P):
            p[i-4+j] += top*k
        assert p.pop() == 0
    return tuple(p)

def linear(weights,basis):
    return tuple(sum(a*b for a,b in zip(weights,col)) for col in zip(*basis))

upper = [H**i*N**(3-i) for i in range(4)]
lower = [L**i*N**(3-i) for i in range(4)]

def sign(poly):
    if not any(poly):
        return 0
    lo = sum(a*(l if a>0 else h) for a,l,h in zip(poly,lower,upper))
    if lo > 0:
        return 1
    hi = sum(a*(h if a>0 else l) for a,l,h in zip(poly,lower,upper))
    if hi < 0:
        return -1
    raise ArithmeticError(f"unresolved sign of polynomial {poly}")

# Twice a center coordinate has coefficients in 1,c,b,p.
E, C, B = [1,0,1], [1,0,-1], [0,2]
D = poly_product(C,E)
basis = [D, poly_product(C,C), poly_product(B,C), poly_product(E,E)]
axis_factors = [(E,[0]),([0],E),(C,[0,-2]),(B,C)]
projectors = [[([reduce_poly(poly_product(h,k)) for h in basis]) for k in pair]
              for pair in axis_factors]
ordinary = projectors[0][0]
one, cos, sin, _ = ordinary
diag = add(cos,sin)
box = linear((59,11,1,0),ordinary)
assert sign(minus(times(10**14,box),times(6987930796051680,one))) > 0
assert sign(minus(times(10**14,box),times(6987930796051681,one))) < 0
assert sign(minus(times(99862,one),times(1429,box))) > 0

def approx_at_left(x):
    return sum(w*l for w,l in zip(x,lower))

def floor_extent(twice_position):
    # The rational evaluation gives a seed only. The algebraic inequalities certify the bin.
    two = times(2,one)
    seed = approx_at_left(twice_position)//approx_at_left(two)
    while sign(minus(twice_position,times(seed,two))) < 0:
        seed -= 1
    while sign(minus(twice_position,times(seed+1,two))) >= 0:
        seed += 1
    return seed

def separated(current, previous):
    for (p,w),(q,v) in zip(current,previous):
        delta = minus(p,q)
        gap = add(w,v)
        if sign(minus(delta,gap))>=0 or sign(minus(times(-1,delta),gap))>=0:
            return True
    return False

def verify():
    bins = defaultdict(list)
    squares = []
    counts = Counter()
    two_s = times(2,box)
    block = Counter()
    summed = Counter()
    with (here/'coordinates.csv').open() as csvf, (here/'blocks.jsonl').open('w') as log:
        for i,row in enumerate(csv.DictReader(csvf)):
            assert int(row['id'])==i+1 and row['group'] in ('G','H','V')
            counts[row['group']]+=1
            xy = [[int(row[f'{axis}{j}']) for j in range(4)] for axis in 'xy']
            projections = []
            xybins = []
            for k,(ax,ay) in enumerate(projectors):
                center = add(linear(xy[0],ax),linear(xy[1],ay))
                width = one if ((k<2) == (row['group']=='G')) else diag
                projections.append((center,width))
                if k<2:
                    lo,hi = minus(center,width),add(center,width)
                    assert sign(lo)>=0 and sign(minus(two_s,hi))>=0, (i+1,k,'outside')
                    xybins.append(range(floor_extent(lo),floor_extent(hi)+1))
            cells = list(product(*xybins))
            candidates = set(j for cell in cells for j in bins[cell])
            for j in candidates:
                assert separated(projections,squares[j]), (i+1,j+1,'overlap')
            squares.append(projections)
            for cell in cells:
                bins[cell].append(i)
            block['separated_by_bins'] += i-len(candidates)
            block['separated_by_axis'] += len(candidates)
            if (i+1)%250==0 or i+1==4829:
                print(json.dumps({'last_id':i+1,**block}),file=log,flush=True)
                summed.update(block)
                block.clear()
    assert counts=={'G':3481,'H':616,'V':732}
    assert sum(summed.values())==4829*4828//2
    print(f"PASS; contained={len(squares)}, pairs={sum(summed.values())}, {dict(summed)}")
    print("69.87930796051680 < S < 69.87930796051681 < 99862/1429")

if __name__=='__main__':
    verify()
