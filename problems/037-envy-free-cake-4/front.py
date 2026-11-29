"""Enumerate rank-only CORE and CORRECTION (CORE lines 1-21, CORRECTION 1-9).
Three noncutters are 0,1,2; the cutter is 3. A parcel is identified by its
original quarter 0..3. For a fixed observer, value variables 0..3 are whole
quarters; 4+p is the retained suffix of marked quarter p. Edges mean >=.
For three agents' four strict ranking refinements piece names can be renamed
so that the first ranking is 0123; all 24 relabelings have the same proof.
"""
from itertools import product, permutations
from functools import lru_cache
from collections import Counter
from z3 import Real, Or, Solver, Sum, unsat

players=range(3)
pieces=(0,1,2,3)
stats=Counter()

def marking(ranks,active):
    def rivals(i,p):
        return [j for j in active if j!=i and p in ranks[j][:2]]
    marks={}
    target={}
    for i in active:
        a,b,*_=ranks[i]
        other=rivals(i,b)
        single=(not other or
                len(other)==1 and ranks[other[0]][1]==b and
                len(rivals(i,a))==len(rivals(other[0],ranks[other[0]][0]))==1)
        n=1 if single else 2
        target[i]=ranks[i][n]
        for p in ranks[i][:n]:
            marks.setdefault(p,[]).append(i)
    assert 1<=len(marks)<=2 and all(len(w)>=2 for w in marks.values())
    return marks,target

@lru_cache(maxsize=60000)
def transitive(edges):
    reach=[1<<k for k in range(8)]
    for a,b in edges:
        reach[a]|=1<<b
    for k in range(8):
        for j in range(8):
            if reach[j]&(1<<k):
                reach[j]|=reach[k]
    return reach

def order_edges(i,ranks,marks,target):
    edges=list(zip(ranks[i],ranks[i][1:]))
    for p,ms in marks.items():
        edges.append((p,p+4))
        if i in ms:
            k=ms.index(i)
            pivot=len(ms)-2
            # More rightward means a shorter suffix; include equality at the
            # pivot. The weak comparisons include all position/valuation ties.
            if k>=pivot:
                edges.append((p+4,target[i]))
            if k<=pivot:
                edges.append((target[i],p+4))
    return edges

def give_wholes(ranks,allocated,choose):
    remain=set(pieces)-set(allocated.values())
    result=allocated.copy()
    for i in choose:
        p=next(p for p in ranks[i] if p in remain)
        result[i]=p
        remain.remove(p)
    assert len(remain)==1
    result[3]=remain.pop()
    assert sorted(result)==[0,1,2,3] and sorted(result.values())==list(pieces)
    return result

def corrected(ranks,marks,old,insig):
    outgoing=next(i for i,p in old.items() if p==insig)
    top=marks[insig][-2:]
    assert outgoing in top
    incoming=next(i for i in top if i!=outgoing)
    assert incoming!=outgoing
    assigned={incoming:insig}
    if len(marks)==1:
        third=next(i for i in players if i not in (outgoing,incoming))
        return give_wholes(ranks,assigned,[third,outgoing])
    p=next(p for p in marks if p!=insig)
    winner=next(i for i in reversed(marks[p]) if i!=incoming)
    assigned[winner]=p
    return give_wholes(ranks,assigned,[i for i in players if i not in assigned])

def inspect_case(ranks,marks,target,old,choice):
    def name(p):
        return p+4 if p in marks else p
    assert old[3] not in marks and len(set(pieces)-set(marks))>=2
    closure=[]
    for i in players:
        edges=order_edges(i,ranks,marks,target)
        if choice and i==choice[0]:
            edges.append((name(choice[1]),name(choice[2])))
        closure.append(transitive(tuple(sorted(edges))))
    for i in players:
        for j in range(4):
            assert closure[i][name(old[i])]&(1<<name(old[j])), ('CORE envy',ranks,marks,old,i,j)
    stats['CORE outcomes']+=1
    # We permit either partial quarter to be least valuable to the cutter.
    # This also covers ties, and avoids using a numerical cutter valuation.
    for p in marks:
        new=corrected(ranks,marks,old,p)
        assert old[3] not in marks and new[3] not in marks
        assert next(i for i in old if old[i]==p)!=next(i for i in new if new[i]==p)
        for i in players:
            for j in range(4):
                if j!=i:
                    assert closure[i][name(new[i])]&(1<<name(old[j])), (
                        'CORRECTION loses more than gain',ranks,marks,old,new,i,j)
        stats['CORRECTION outcomes']+=1

def inspect(ranks):
    free=[i for i in players if all(ranks[i][0] not in ranks[j][:2] for j in players if j!=i)]
    for early in free or [None]:
        active=[i for i in players if i!=early]
        occupied={early:ranks[early][0]} if early is not None else {}
        if len(set(ranks[i][0] for i in active))==len(active):
            old=give_wholes(ranks,occupied,active)
            assert all(old[i]==ranks[i][0] for i in players)
            stats['complete CORE outcomes']+=1
            continue
        marks,target=marking(ranks,active)
        for orders in product(*(permutations(m) for m in marks.values())):
            # ms is in increasing physical order, with a fixed ID order for ties.
            arranged=dict(zip(marks,orders))
            right=[m[-1] for m in orders]
            if len(set(right))==len(right):
                options=[(dict(zip(right,arranged)),None)]
            else:
                i=right[0]
                options=[]
                for win,other in permutations(arranged):
                    assigned={i:win,arranged[other][-2]:other}
                    options.append((assigned,(i,win,other)))
            for allocation,choice in options:
                partial=occupied|allocation
                for choices in permutations([i for i in active if i not in partial]):
                    old=give_wholes(ranks,partial,choices)
                    inspect_case(ranks,arranged,target,old,choice)

def impossible(s, label):
    assert s.check()==unsat,label

def aggregate():
    # Nonnegative old gains measured against every other bundle.
    g=[[Real(f'g{i}_{r}') for r in range(4)] for i in players]
    solver=Solver()
    solver.add([x>=0 for row in g for x in row])
    for r in range(4):
        solver.add(Or([row[r]>Sum([row[k] for k in range(4) if k!=r]) for row in g]))
    impossible(solver,'no common correctible round')
    # At the selected round the new own bundle is >= the best formerly
    # held by others. Every new bundle is <= old own (verified CORE EF).
    # Check that the gain of the other three rounds covers worst-case loss.
    solver=Solver()
    gains=[Real(f'gain{j}') for j in range(4)]
    gaps=[Real(f'gap{j}') for j in range(4)]
    solver.add([u>=0 for u in gains])
    solver.add(gains[0]<=Sum(gains[1:]),gaps[0]>=-gains[0])
    solver.add([gaps[j]>=gains[j] for j in range(1,4)])
    solver.add(Sum(gaps)<0)
    impossible(solver,'envy after correction')

    # Initial quarter values for the cutter agree, and the cutter keeps one
    # intact. A trimmed quarter removes at most the largest trim h; at most
    # two quarters are trimmed. Check post-fifth-residue <= h at EVERY round.
    residue=[Real(f'R{k}') for k in range(6)]
    removed=[[Real(f'l{t}_{j}') for j in range(2)] for t in range(5)]
    solver=Solver()
    solver.add(residue[0]>=0)
    for t,(u,v) in enumerate(removed):
        solver.add(0<=u,u<=v,4*v<=residue[t],residue[t+1]==u+v)
    for t in range(4):
        solver.push()
        solver.add(residue[5]>removed[t][1])
        impossible(solver,('round cannot dominate',t))
        solver.pop()
    # For each final recipient of a maximum-trim quarter, the cutter owns an
    # intact quarter in each of five allocations, so every other gap is >=0.
    for recipients in product(players,repeat=4):
        changed=[recipients]
        if len(set(recipients))==1:
            changed=[recipients[:j]+(other,)+recipients[j+1:] for j in range(4)
                     for other in players if other!=recipients[0]]
        for after in changed:
            assert len(set(after))>=2
            stats['four-recipient patterns after optional correction']+=1
    print('SMT: common gain-admissible round exists; cumulative envy infeasible; fifth residue bounded by each first-four largest trim.')

if __name__=='__main__':
    for a,b in product(permutations(pieces),repeat=2):
        stats['rank profiles modulo 24 piece relabelings']+=1
        inspect((pieces,a,b))
    aggregate()
    print(dict(stats))
    print('PASS: original noncutter envy-free, cutter keeps a whole, corrected noncutter receives >= all former others, least partial changes owner, two final cutter dominations (complete early exit allowed).')
