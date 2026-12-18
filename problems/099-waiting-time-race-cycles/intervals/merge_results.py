#!/usr/bin/env python3
"""Merge exact certificate rows and calculate coverage (no floating-point arithmetic)."""
import csv
from pathlib import Path
from fractions import Fraction as F
from make_results import merge,decode
D=10**9
ROOT=Path(__file__).parent
def decimal(x,n=12):
    y=x*10**n
    return f'{y.numerator//y.denominator//10**n}.{y.numerator//y.denominator%10**n:0{n}d}'
def subtract(intervals,exclusions):
    # Length computations unaffected by shared endpoints. Output closed endpoints
    # is not used for claiming exclusion; only widths are reported.
    for l,r in exclusions:
        new=[]
        for a,b in intervals:
            if b<=l or a>=r:new.append((a,b));continue
            if a<l:new.append((a,l))
            if r<b:new.append((r,b))
        intervals=new
    return intervals
def main():
    import argparse
    p=argparse.ArgumentParser();p.add_argument('inputs',nargs='+',type=Path);p.add_argument('--out-dir',type=Path,default=ROOT)
    a=p.parse_args();rows={}
    for path in a.inputs:
        for r in csv.DictReader(path.open()):
            key=tuple(r[k] for k in ['lo','hi','A','B','C'])
            rows.setdefault(key,r)
    rr=sorted(rows.values(),key=lambda r:(F(r['lo']),F(r['hi']),r['A'],r['B'],r['C']))
    for r in rr:
        r['max_length']=str(max(len(decode(r[k])) for k in 'ABC'))
        r['paper_census']='yes' if int(r['max_length'])<=8 else 'no'
    with (a.out_dir/'certified_intervals.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(rr)
    bounds=[(F(r['lo']),F(r['hi'])) for r in rr];u=merge(bounds)
    # The Appendix E-C intervals ending below 0.78176 are conservatively
    # enveloped here by rounding their printed endpoints out by 0.00002.
    # This is a bookkeeping comparison, not needed for any existence proof.
    published=[
      ('0.72097','0.72283'),('0.74274','0.74448'),('0.72936','0.73069'),
      ('0.70653','0.70678'),('0.59244','0.59247'),('0.50739','0.50740'),
      ('0.73539','0.73621'),('0.62149','0.62150'),('0.67205','0.67251'),
      ('0.78023','0.78175'),('0.77126','0.77219'),('0.75959','0.76019'),
      ('0.62374','0.62376'),('0.61477','0.61477'),('0.62025','0.62025'),
      ('0.69639','0.69650')]
    ex=[(F(x)-F('0.00002'),F(y)+F('0.00002')) for x,y in published]
    baseline=[(F('0.7994'),F('0.7996')),(F(9999,10000)**5,F(1))]
    new=subtract(u,ex+baseline)
    with (a.out_dir/'coverage_union.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['lo','hi','width','witness_rows'])
        for l,r in u:
            w.writerow([decimal(l,9),decimal(r,9),decimal(r-l,9),sum(x<=r and y>=l for x,y in bounds)])
    longest=max(u,key=lambda z:z[1]-z[0])
    baseline_union=merge(u+baseline)
    end=next((z for z in baseline_union if z[1]==1),None)
    # Explicitly choose greedy witnesses for the longest component.
    selected=[];x=longest[0]
    while x<longest[1]:
        opts=[r for r in rr if F(r['lo'])<=x<F(r['hi'])]
        assert opts
        r=max(opts,key=lambda r:F(r['hi']));selected.append(r);x=F(r['hi'])
    with (a.out_dir/'longest_cover.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rr[0]));w.writeheader();w.writerows(selected)
    text=(
      f'certified rows: {len(rr)}\n'
      f'rows with maximum length <=8: {sum(r["paper_census"]=="yes" for r in rr)}\n'
      f'merged components: {len(u)}\n'
      f'total width on p>1/2: {decimal(sum(b-a for a,b in u),9)}\n'
      f'width outside prior PSOK bands and padded Appendix E-C printed windows: {decimal(sum(b-a for a,b in new),12)}\n'
      f'longest component: {decimal(longest[0],9)} {decimal(longest[1],9)}\n'
      f'longest length: {decimal(longest[1]-longest[0],9)}; greedy witness rows: {len(selected)}\n'
      f'endpoint component incl. earlier PSOK theorem: [{decimal(end[0],9)},1)\n')
    (a.out_dir/'coverage_summary.txt').write_text(text);print(text,end='')
if __name__=='__main__':main()
