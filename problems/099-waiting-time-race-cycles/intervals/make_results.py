#!/usr/bin/env python3
"""Build and verify interval certificates from saved heuristic search outputs."""
import argparse,csv
from pathlib import Path
from functools import lru_cache
from verify_psok099 import *

D=10**9
ROOT=Path(__file__).parent
def encode(w):
    if set(w)=={'H'}:return 'R:'+str(len(w))
    if w.count('T')==1:
        i=w.index('T');return f'S:{i}:{len(w)-i-1}'
    return w
def decode(w):
    a=w.split(':')
    if a[0]=='R':return word(int(a[1]))
    if a[0]=='S':return word(int(a[1]),int(a[2]))
    return w

def expand(words,p0):
    """Heuristic interval proposal; subsequently checked exactly."""
    @lru_cache(None)
    def value(k):return point(words,F(k,D))
    def good(k):return min(value(k))>F(1,2)
    k=int(p0*D)
    if not good(k):return None
    step=max(1,int((D-k)*F(2,1000)))
    ends=[]
    for direction in (-1,1):
        g=k; x=step
        while True:
            f=max(D//2+1,min(D-1,k+direction*x))
            if not good(f):break
            g=f;x*=2
            if f in (D//2+1,D-1):break
        # Find a near boundary inside the apparent component.
        while abs(f-g)>max(1,step//1024):
            mid=(f+g)//2
            if good(mid):g=mid
            else:f=mid
        ends.append(g)
    a,b=ends
    for _ in range(8):
        if a>=b:return None
        result=certify(words,F(a,D),F(b,D))
        if result is not None:return a,b,result
        a=(a+k)//2;b=(b+k+1)//2
    return None

def candidates(paths):
    seen=set()
    for path in paths:
        with path.open() as f:
            for row in csv.reader(f):
                try:
                    if 'family' in path.name:
                        if float(row[-1])<=0:continue
                        n,h,k,l,j=map(int,row[1:6]);ws=(word(n),word(k,h-k),word(j,l-j))
                    else:
                        if float(row[2])<=0:continue
                        ws=tuple(row[3:6])
                        assert len(ws)==3
                except (ValueError,IndexError,AssertionError):continue
                # Include each distinct triple once. A distinct component of the same
                # witness is not asserted absent; this is a non-exhaustive search.
                if ws in seen:continue
                seen.add(ws)
                yield F(row[0]),ws

def serialize(a,b,ws,cert,source):
    bounds,count=cert
    return [f'{a//D}.{a%D:09d}',f'{b//D}.{b%D:09d}',*map(encode,ws),
        *[fmt(x.numerator,x.denominator,12) for x in bounds],count,source]

def build_one(candidate):
    p,ws=candidate
    result=expand(ws,p)
    if result:
        a,b,cert=result
        return serialize(a,b,ws,cert,f'search@{p}')
    return None

def verify_one(r):
    a,b=F(r['lo']),F(r['hi']);ws=tuple(decode(r[x]) for x in 'ABC')
    cert=certify(ws,a,b)
    assert cert is not None,r
    for x,y in zip(cert[0],[r['W_AB_lower'],r['W_BC_lower'],r['W_CA_lower']]):
        assert x>=F(y)>F(1,2),r
    assert cert[1]==int(r['cells'])
    return a,b

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--build',nargs='*',type=Path,help='heuristic CSV files')
    parser.add_argument('--verify',type=Path)
    parser.add_argument('--jobs',type=int,default=1)
    parser.add_argument('--out',type=Path,default=ROOT/'certified_intervals.csv')
    args=parser.parse_args()
    if args.verify:
        with args.verify.open() as f:
            rows=list(csv.DictReader(f))
            if args.jobs==1:
                intervals=list(map(verify_one,rows))
            else:
                from concurrent.futures import ProcessPoolExecutor
                with ProcessPoolExecutor(max_workers=args.jobs) as pool:
                    intervals=list(pool.map(verify_one,rows,chunksize=1))
            u=merge(intervals)
            print('verified rows:',len(intervals))
            print('merged components:',len(u))
            print('total width:',sum(b-a for a,b in u))
            print('longest:',max(u,key=lambda z:z[1]-z[0]))
        return
    paths=args.build or []
    with args.out.open('w',newline='') as f:
        wr=csv.writer(f)
        wr.writerow(['lo','hi','A','B','C','W_AB_lower','W_BC_lower','W_CA_lower','cells','source'])
        a,b=969959755,970165452
        wr.writerow(serialize(a,b,(A,B,C),certify((A,B,C),F(a,D),F(b,D)),'requested'))
        items=list(candidates(paths))
        if args.jobs==1:
            rows=map(build_one,items)
            for row in rows:
                if row:wr.writerow(row);f.flush()
        else:
            from concurrent.futures import ProcessPoolExecutor
            with ProcessPoolExecutor(max_workers=args.jobs) as pool:
                for row in pool.map(build_one,items,chunksize=1):
                    if row:wr.writerow(row);f.flush()

def merge(intervals):
    out=[]
    for a,b in sorted(intervals):
        if out and a<=out[-1][1]:out[-1]=(out[-1][0],max(b,out[-1][1]))
        else:out.append((a,b))
    return out
if __name__=='__main__':main()
