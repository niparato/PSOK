"""Exhaustive finite-grid checks; run from the repository root."""
from itertools import combinations_with_replacement, product
from eig import eig, innerchoice, feasible, costs

print('Grid: sorted reports in {0,1,2,3,4}; ordered capacities in [floor(n/2), n-1], sum >= n.')
print('n instances agent_violations distinct_violations IC_cases agent_IC_diff distinct_IC_diff')
first = {'agents': None, 'positions': None}
for n in range(2,10):
    total = av = dv = cases = aid = did = 0
    for x in combinations_with_replacement(range(5),n):
        for c in product(range(n//2,n), repeat=2):
            if sum(c) < n:
                continue
            total += 1
            fixed = eig(x,c,'index')
            assert feasible(fixed), (x,c,fixed)
            originals = [eig(x,c,r) for r in ('agents','positions')]
            for name, original in zip(('agents','positions'),originals):
                assert original[0] == fixed[0] and costs(x,original) == costs(x,fixed), (x,c,name)
                if not feasible(original) and first[name] is None:
                    first[name] = (n,x,c,original)
            av += not feasible(originals[0])
            dv += not feasible(originals[1])
            if n % 2 and c == (n//2+1,n//2):
                cases += 1
                ic = innerchoice(x,c)
                assert fixed == ic, (x,c,fixed,ic)
                aid += originals[0] != ic
                did += originals[1] != ic
    print(n,total,av,dv,cases,aid,did,flush=True)
for name in first:
    print('smallest',name,first[name])
print('All repaired outputs feasible; all positions and agent costs agree with both literal readings; repaired equals IC in every IC case.')
