"""Audits of the corrected rank-only CORE budget and the two-stage endgame."""
from collections import Counter
from itertools import permutations, product
from z3 import Real, Solver, If, Or, Sum, unsat

def core_markings(ranks):
    players=range(3)
    def conflicts(i,piece,group):
        return [j for j in group if j!=i and piece in ranks[j][:2]]
    free=[i for i in players if not conflicts(i,ranks[i][0],players)]
    for removed in free or [None]:
        group=[i for i in players if i!=removed]
        if len({ranks[i][0] for i in group})==len(group):
            yield 0,0
            continue
        marks=Counter()
        for i in group:
            first,second=ranks[i][:2]
            rivals=conflicts(i,second,group)
            one=len(rivals)==1 and ranks[rivals[0]][1]==second and all(
                len(conflicts(j,ranks[j][0],group))==1 for j in (i,rivals[0]))
            marks[first]+=1
            if rivals and not one:
                marks[second]+=1
        assert all(n>=2 for n in marks.values()) and len(marks)<=2
        yield sum(marks.values()),len(marks)

# A fixed tie-breaking priority turns weak rankings into one of these orders.
hist=Counter()
for profile in product(permutations(range(4)),repeat=3):
    hist.update(core_markings(profile))
assert sum(hist.values())>=24**3
core=max(3+marks for marks,k in hist),max(9+3*k for marks,k in hist),max(3+k for marks,k in hist)
assert core==(9,15,5)
print('CORE: 13824 rankings, including all eligible early removals; (marks,pieces):',dict(sorted(hist.items())))

# Each line counts all cut requests, all single-component evaluations, and
# adopted boundaries. Each new boundary costs one Eval per observer queried:
# previous component values are carried forward, the cutter knows its prefix.
first=(3+2,3*3+3,3+1)
second=(3+1,3*3+1,3+1)
total=tuple(5*x+y+z for x,y,z in zip(core,first,second))
assert total==(54,97,33) and total[0]+total[1]==151
print('5 CORE + cost-free redistribution + two stages:',total)

def maximum(seq):
    value=seq[0]
    for x in seq[1:]:
        value=If(value>=x,value,x)
    return value


def verify_assignment(name,bundles,assumptions):
    """Search for an envious ordered pair over all nonnegative additive values.

    Final agents are A, D, U, V. In the hard branch U receives trimmed piece
    M and V receives S. In every branch the two non-dominated choosers B,C
    can be relabeled. Atom order within the parcels is irrelevant to value.
    """
    all_atoms=[i for bundle in bundles for i in bundle]
    n=len(all_atoms)
    assert sorted(all_atoms)==list(range(n))  # exact disjoint partition
    for agent in range(4):
        v=[Real(f'x{k}') for k in range(n)]
        old=[Real(f'b{k}') for k in range(4)]
        solver=Solver()
        solver.add([x>=0 for x in v+old])
        # For this observer, its previous bundle is weakly best, and A
        # dominates the last two agents even if either receives all residue.
        solver.add([old[agent]>=x for x in old])
        if agent==0:
            solver.add([old[agent]>=old[j]+Sum(v) for j in (2,3)])
        solver.add(assumptions(agent,v))
        from z3 import sat
        assert solver.check()==sat
        new=[old[i]+sum(v[k] for k in b) for i,b in enumerate(bundles)]
        solver.add(Or([new[j]>new[agent] for j in range(4) if j!=agent]))
        verdict=solver.check()
        assert verdict==unsat,(name,agent,verdict,solver.model())
    print(name,'partition verified; all 12 strict envy violations infeasible')


# Early finish. Name the four whole first-round pieces by who receives them.
def distinct(i,v):
    if i==0: return [v[0]>=v[1]]
    if i==1: return [x==v[1] for x in v]
    return [v[i]>=x for x in v]

verify_assignment('distinct favorites',[[0],[1],[2],[3]],distinct)

def no_trim(i,v):
    # U is W and takes M=the whole favorite; V is L and takes a best alternative.
    cond=distinct(i,v)
    if i==3: cond=[v[2]==v[3],v[3]>=v[0],v[3]>=v[1]]
    return cond

verify_assignment('empty first trimming',[[0],[1],[2],[3]],no_trim)

# Atoms: M, three whole first-stage alternatives, J, S, three whole second-stage alternatives.
# Label stage-1 alternatives by their recipients V,A,D; stage-2 alternatives by U,A,D.
bundles=[[2,7],[3,8],[0,4,6],[1,5]]
def second_stage(i,v,indifferent):
    m=v[0]
    f2=v[4]+v[5]
    f1=m+f2+sum(v[6:9])
    if i==0: return [v[2]>=v[3],v[7]>=v[8]]
    if i==1: return [x==f1 for x in v[1:4]]+[x==f2 for x in v[6:9]]
    q1=maximum(v[1:4])
    q2=maximum(v[6:9])
    role_u=m+q2+v[4]
    role_v=q1+v[5]
    conditions=[f1>=q1,m>=q1]
    if i==indifferent:
        conditions+= [m==q1,f2>=q2,2*v[4]==f2-q2]
    if i==2:
        conditions+= [q2==v[6],role_u>=role_v]
    else:
        conditions+= [q1==v[1],role_v>=role_u]
    return conditions

for indifferent in (2,3):
    verify_assignment('L receives '+('U' if indifferent==2 else 'V'),bundles,
                      lambda i,v:second_stage(i,v,indifferent))

# Numerical witness in the addendum demonstrating why rank-only CORE was specified.
values=[[1,1,2,2,2],[10,5,19,21,18],[14,9,8,1,2],[10,8,8,1,2]]
recipients=[4,3,1,2]  # column index for each agent. Column 0 is residue.
dom={(i,j) for i,row in enumerate(values) for j,other in enumerate(recipients)
      if i!=j and row[recipients[i]]>=row[other]+row[0]}
assert dom=={(0,2),(1,2)}
assert [sum(s) for s in [(4,3,2,1),(6,4,3,1),(1,2,4,3)]]==[v[0] for v in values[1:]]
print('first-round witness, domination edges:',sorted(dom))
