"""Recompute three finite input distributions in the finite stopping problem."""
from bisect import bisect_right
from fractions import Fraction as Q
from itertools import accumulate
from math import lcm

def require(condition, detail):
    if not condition:
        raise ValueError(detail)

def ceiling(a, b):
    return -((-a) // b)

def check(n, a, prizes, rate, decimal_places, cells, wanted_switches=None):
    prizes = [Q(0), *prizes, Q(n)]
    j = len(prizes)-2
    probs = [1-rate/n-Q(1,n*n), *([rate/(n*j)]*j), Q(1,n*n)]
    require(all(u<v for u,v in zip(prizes,prizes[1:])) and 0<a<prizes[1], "support")
    require(min(probs)>0 and sum(probs)==1, "probabilities")
    scale = lcm(10**32, a.denominator, *(v.denominator for v in prizes))
    grid = [int(v*scale) for v in prizes]
    den = lcm(*(p.denominator for p in probs))
    masses = [int(den*p) for p in probs]
    cumulative = [0,*accumulate(masses)]
    rewards = [sum(p*v for p,v in zip(masses[i:],grid[i:])) for i in range(len(grid)+1)]
    def numerator(x):
        split = bisect_right(grid, x)
        return x*cumulative[split] + rewards[split]

    # Maintain both Bellman states in units of 1/scale. The operators are
    # nondecreasing, so each endpoint can be advanced separately.
    sure = int(scale*a)
    lo_a = hi_a = 0
    lo_b = hi_b = sure
    last = None
    changes = []
    for k in range(1,n+1):
        if wanted_switches is not None:
            sides = [(bisect_right(grid,x)-1,bisect_right(grid,y)-1)
                     for x,y in [(lo_a,hi_a),(lo_b,hi_b)]]
            require(all(i==j for i,j in sides), ("ambiguous support",k))
        lo_a, hi_a = numerator(lo_a)//den, ceiling(numerator(hi_a),den)
        if wanted_switches is not None:
            require((lo_a>=sure)==(hi_a>=sure), ("ambiguous sure reward",k))
            branches = (sides[0][0],sides[1][0],int(lo_a>=sure))
            if branches != last:
                changes.append((k,*branches))
                last = branches
        d = den*(k+1)
        lo_b = (k*numerator(lo_b)+den*max(sure,lo_a))//d
        hi_b = ceiling(k*numerator(hi_b)+den*max(sure,hi_a),d)
        if k % (1<<20) == 0:
            print(f"N={n} Bellman k={k}: [{lo_b},{hi_b}] / {scale}",flush=True)
    if wanted_switches is not None:
        require(changes==wanted_switches, ("threshold transitions",changes))
    # Tail integral of maximum. Each power F(value)^n is evaluated with
    # outward rounding by integer squaring; all three n are powers of two.
    require(n & (n-1) == 0, n)
    plo = phi = a
    prev = a
    for i,v in enumerate(prizes[1:],start=1):
        low = cumulative[i]*scale//den
        high = ceiling(cumulative[i]*scale,den)
        for _ in range(n.bit_length()-1):
            low,high = low*low//scale,ceiling(high*high,scale)
        plo += (v-prev)*Q(scale-high,scale)
        phi += (v-prev)*Q(scale-low,scale)
        prev = v
    online = (Q(lo_b,scale),Q(hi_b,scale))
    ratio = (online[0]/phi,online[1]/plo)
    for name,interval,cell in zip(["online","prophet","ratio"],[online,(plo,phi),ratio],cells):
        require(Q(cell,10**decimal_places)<interval[0]<=interval[1]<Q(cell+1,10**decimal_places),(name,interval,cell))
        print(f"{n} {name} in [{interval[0]}, {interval[1]}] in decimal cell {cell}/10^{decimal_places}",flush=True)
    if wanted_switches is not None:
        print("verified switches:", changes,flush=True)

def unit_switches(events):
    state = [0,0,0]
    events = sorted((k,index) for index,group in enumerate(events) for k in group)
    states = [(1,*state)]
    for k,index in events:
        state[index] += 1
        states.append((k,*state))
    return states

check(2048,Q(4,5),[Q(5,4),Q(11,8)],Q(2,5),12,
      (1424457214748,1970309452001,722961163943),
      unit_switches(([2036],[1595,1926],[1206])))
check(262144,Q(411,500),[Q(19643+214*i,16000) for i in range(16)],Q(81,200),12,
      (1440142181944,1992893453301,722638824247),
      unit_switches(([252797,256174,259568],[188728,193899,198948,203895,208752,213531,218240,222887,227479,232019,236511,240961,245369,249739,254072,258371],[157907])))
u = [Q(2*i+1,256) for i in range(128)]
check(4194304,Q(411,500),[(1224+192*x+25*x*x)/1000 for x in u],Q(407,1000),15,
      (1440756556923018,1993752842706145,722635487238960))
print("PASS")
