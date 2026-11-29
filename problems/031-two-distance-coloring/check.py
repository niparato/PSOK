"""Independent enumeration of square neighbourhoods, list-size bounds and discharge rows."""
from itertools import combinations, product
from fractions import Fraction

def pieces(rem, groups, pos=0):
    """All unordered multisets of shared neighbours. Singleton neighbours then fill deficits."""
    if pos==len(groups):
        yield tuple((i,) for i,size in enumerate(rem) for j in range(size))
        return
    g=groups[pos]
    for copies in range(1+min(rem[i] for i in g)):
        new=tuple(v-(copies if i in g else 0) for i,v in enumerate(rem))
        for suffix in pieces(new,groups,pos+1):
            yield (g,)*copies+suffix

def square(graph,v):
    return (graph[v] | set().union(*(graph[u] for u in graph[v])))-{v}

def graph_from_edges(n,edges):
    graph=[set() for i in range(n)]
    for a,b in edges:
        assert a!=b and b not in graph[a]
        graph[a].add(b)
        graph[b].add(a)
    return graph

def completions(base,ports,degrees):
    gr=graph_from_edges(max(ports)+1,base)
    holes=tuple(deg-len(gr[p]) for p,deg in zip(ports,degrees))
    pairs=list(combinations(range(len(ports)),2))
    groups=[g for k in range(len(ports),1,-1) for g in combinations(range(len(ports)),k)]
    for selected in product((0,1),repeat=len(pairs)):
        links=[pair for pair,present in zip(pairs,selected) if present]
        rem=tuple(h-sum(i in pair for pair in links) for i,h in enumerate(holes))
        if min(rem)<0: continue
        for groups_outside in pieces(rem,groups):
            edges=base+[(ports[i],ports[j]) for i,j in links]
            new=max(ports)+1
            edges += [(new+j,ports[i]) for j,part in enumerate(groups_outside) for i in part]
            yield graph_from_edges(new+len(groups_outside),edges)

def partition_strings(degrees,t):
    # Restricted-growth labels produce all and only partitions consistent with endpoint degrees.
    for p in product(range(4),repeat=4):
        if p[0]!=0 or any(p[i]>1+max(p[:i]) for i in range(1,4)): continue
        if len(set(p[:t]))!=t: continue
        if all(p[i]!=p[j] or degrees[i]==degrees[j] for i,j in combinations(range(4),2)):
            yield p

counts={}
for t,h in [(2,0),(3,0),(4,0),(3,1)]:
    degrees=[4]*t+[4]*h+[3]*(4-t-h)
    for p in partition_strings(degrees,t):
        # v=0, near vertices 1..4, far internal vertices of long arms 5..4+t.
        K=set(range(5))
        interior=set(range(5+t))
        ports=list(range(5+t,5+t+1+max(p)))
        endpoints=[ports[u] for u in p]
        deg=[degrees[p.index(i)] for i in range(len(ports))]
        edges=[(0,i+1) for i in range(4)]
        for i,endpoint in enumerate(endpoints):
            if i<t: edges.extend([(i+1,i+5),(i+5,endpoint)])
            else: edges.append((i+1,endpoint))
        count=0
        for G in completions(edges,ports,deg):
            count+=1
            assert all(len(G[v]-interior)<=1 for v in interior)
            assert all(len(G[v])==d for v,d in zip(ports,deg))
            neighbourhood=[square(G,v) for v in range(5+t)]
            assert neighbourhood[0]==(interior-{0}) | set(endpoints[t:])
            repeat=[i for i in range(t) if endpoints[i] in endpoints[t:]]
            first=repeat[0] if repeat else 0
            reserved=3 if repeat else 2
            assert 6-len(neighbourhood[0]-interior)>reserved
            sizes=[]
            for i,endpoint in enumerate(endpoints):
                outside={endpoint}|(G[endpoint]-interior)
                if i<t:
                    assert neighbourhood[i+1]==(K-{i+1}) | {i+5,endpoint}
                    short={j+1 for j in range(t,4) if endpoints[j]==endpoint}
                    assert neighbourhood[i+5]=={0,i+1}|short|outside
                    T=reserved if i==first else 2
                    assert 6-len(outside)>=T
                    assert T>1+len(short) if i==first else not short
                    sizes.append(6-len(neighbourhood[i+1]-interior)-1-(i!=first))
                else:
                    long={j+5 for j in range(t) if endpoints[j]==endpoint}
                    assert neighbourhood[i+1]==(K-{i+1}) | long | outside
                    sizes.append(6-len(outside)-1)
            assert all(a>=b for a,b in zip(sorted(sizes),range(1,5)))
        counts[t,h,''.join(map(str,p))]=count
assert counts=={(2,0,'0122'):32,(2,0,'0123'):1320,(3,0,'0123'):2424,(4,0,'0123'):4777,
                (3,1,'0120'):79,(3,1,'0121'):79,(3,1,'0122'):79,(3,1,'0123'):4777}
print('PASS squared four-arm boundaries (all endpoint partitions, all port edges and neighbour-sharing patterns):',counts)
print('boundary completions:',sum(counts.values()))

# Other bounded local reductions. Construct every completion of each labelled boundary;
# verify both the conflict graph on the erased points and the inequality on outside colours.
def check_reduction(edges,ports,degs,deleted,erased,kind):
    total=0
    for G in completions(edges,ports,degs):
        total+=1
        S=set(erased)
        sq={v:square(G,v) for v in S}
        # Detect lost two-step conflicts through a deleted point.
        for v in deleted:
            for a,b in combinations(G[v]-S,2):
                assert b in G[a] or (G[a]&G[b])-set(deleted)
        H={v:sq[v]&S for v in S}
        left={v:6-len(sq[v]-S) for v in S}
        if kind=='two':
            assert all(H[v]==S-{v} for v in S) and min(left.values())>=1 and max(left.values())>=2
        elif kind=='parallel-long':
            assert all(len(H[v])==2 and left[v]>=2 for v in S)
        elif kind=='parallel-short':
            assert min(left.values())>=1
        elif kind=='diamond':
            assert sorted(map(len,H.values()))==[2,2,3,3] and all(left[v]>=len(H[v]) for v in S)
    return total
small_counts={}
for da,db in [(2,3),(2,4),(3,3),(3,4)]:
    small_counts['chain',da,db]=check_reduction([(2,0),(0,1),(1,3)],[2,3],[da,db],(0,1),(0,1),'two')
for db in (3,4):
    small_counts['same-end',db]=check_reduction([(2,0),(0,1),(1,2)],[2],[db],(0,1),(0,1),'two')
small_counts['parallel-long']=check_reduction([(4,0),(0,1),(1,5),(4,2),(2,3),(3,5)],[4,5],[4,4],
                                             range(4),range(4),'parallel-long')
# In the parallel-short case the other middle point is a separate (saturated) boundary port.
small_counts['parallel-short']=check_reduction([(0,1),(0,2),(1,3),(2,3)],[1,2,3],[3,3,2],(0,),(0,),'parallel-short')
small_counts['two F endpoints']=check_reduction([(0,2),(1,2),(0,3),(0,4),(1,5),(1,6),(3,7)],
                                          [4,5,6,7],[2,2,2,3],(2,),range(4),'diamond')
print('PASS other finite reducible boundaries:',small_counts)

# Label both arms of a degree-two vertex and each incident arm of a branch vertex.
# On a short 3--3 thread only one endpoint has the extra payment for ownership.
two=[]
for a,b in product('FBQ',repeat=2):   # Q represents a degree-4 endpoint
    if 'Q' not in (a,b):
        if a==b=='F': two.append(('special',8))
        else:
            for owner in range(2):
                two.append(('BB' if a==b else 'FB',sum(2+(x=='B')+(3 if i==owner else 0) for i,x in enumerate((a,b)))))
    else:
        two.append(('44' if a==b else '34', 8))
two += [('long',8)]*2
assert len(two)==14 and len(set(two))==6 and all(x>=8 for _,x in two)
assert [a for a,x in set(two) if x>8]==['BB']
three=[]
for arms in product(('direct3','direct4','short4','F','B'),repeat=3):
    p=sum(not a.startswith('direct') for a in arms)
    J=[i for i,a in enumerate(arms) if a in ('F','B')]
    if p==3 and 'F' in arms: continue # F--F endpoints form their own component.
    for owner in [-1]+J:
        s=int(owner!=-1)
        paid=sum(2*(not a.startswith('direct'))+(p<3 and i in J)+3*(i==owner) for i,a in enumerate(arms))
        three.append(((p,len(J),s),paid))
three += [(('special',),8)]*3
assert len(three)==217 and len(set(three))==17 and max(paid for row,paid in three)<=9
assert {row for row,paid in three if paid==9}=={(2,2,1),(3,1,1),(3,2,1),(3,3,1)}
assert max(paid for row,paid in three if len(row)==3 and row[-1]==0)<=6
four=[]
for arms in product(('z3','z4','m','h','t'),repeat=4):
    z=sum(a in ('z3','z4') for a in arms)
    m,h,t=[arms.count(a) for a in ('m','h','t')]
    if t>1+3*z+h:
        assert (t,h) in {(k,l) for k,l,p in counts}
        continue
    paid=sum({'m':6,'h':4,'t':8}.get(a,0) for a in arms)
    four.append(((z,m,h,t),paid))
assert len(four)==610 and len(set(four))==31 and max(paid for row,paid in four)<=26
assert {row for row,val in four if val==26}=={(0,3,0,1),(0,1,1,2)}
assert max(val for row,val in four if row[1]==0)<=24
print('PASS degree-2,3,4 charge cases:',[(len(rows),len(set(rows))) for rows in (two,three,four)])
# Directly maximize the induced edge density over every nonempty vertex subset in §6.
edges=[]; next_id=3
for a,b,lens in [(0,1,[2,3]),(1,2,[2,3]),(0,2,[3,3])]:
    for length in lens:
        path=[a]+list(range(next_id,next_id+length-1))+[b]
        next_id+=length-1
        edges.extend(zip(path,path[1:]))
density=max(Fraction(2*sum((s>>a)&(s>>b)&1 for a,b in edges),s.bit_count()) for s in range(1,1<<next_id))
assert Fraction(22,9)<density==Fraction(32,13)<Fraction(42,17)
print('PASS density example mad=32/13;', (1<<next_id)-1,'subsets; closed threshold 42/17')
