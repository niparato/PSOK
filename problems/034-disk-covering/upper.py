"""Integer bisection of the closed square [-1,1]^2. Run with python upper.py."""
from pathlib import Path
from collections import Counter
import csv
import json

here = Path(__file__).resolve().parent
D = 10**24 * 2**112
assert D % 10**24 == 0


def distance_range(x, left, right):
    # Min and max coordinate distances from x to the entire closed interval.
    return max(0,left-x,x-right), max(abs(x-left),abs(x-right))


def cover(n, radius):
    with (here/'results'/f'centers{n}.csv').open() as stream:
        centers = [(int(row['X'])*(D//10**12),int(row['Y'])*(D//10**12))
                   for row in csv.DictReader(stream)]
    assert len(set(centers))==len(centers)==n
    r2 = (radius*(D//10**24))**2
    counts = Counter()
    deepest = 0
    def box(x0,x1,y0,y1,possible,depth):
        nonlocal deepest
        deepest = max(deepest,depth)
        ux = distance_range(0,x0,x1)[0]
        uy = distance_range(0,y0,y1)[0]
        if ux*ux+uy*uy>D*D:
            counts['outside']+=1
            return
        survivors=[]
        for p in possible:
            cx,cy=p
            near_x,far_x=distance_range(cx,x0,x1)
            near_y,far_y=distance_range(cy,y0,y1)
            if far_x**2+far_y**2<=r2:
                counts['inside']+=1
                return
            if near_x**2+near_y**2<=r2:
                survivors.append(p)
        assert survivors, ('uncovered',n,x0,x1,y0,y1)
        horizontal=(x1-x0>=y1-y0)
        lo,hi=(x0,x1) if horizontal else (y0,y1)
        assert (lo+hi)%2==0 and hi-lo>1,(n,depth,'subdivision exhausted')
        mid=(lo+hi)//2
        children=([(x0,mid,y0,y1),(mid,x1,y0,y1)] if horizontal
                  else [(x0,x1,y0,mid),(x0,x1,mid,y1)])
        counts['split']+=1
        for child in children:
            box(*child,survivors,depth+1)
    box(-D,D,-D,D,centers,0)
    assert counts['outside']+counts['inside']==counts['split']+1
    return dict(n=n, radius=f'{radius}/1000000000000000000000000',depth=deepest,**counts)

if __name__=='__main__':
    for n,R in [(57,155328568064343211212451),(45,175675624315663134838443)]:
        print(json.dumps(cover(n,R)),flush=True)
