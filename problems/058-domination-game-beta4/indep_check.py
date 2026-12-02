"""Independent review: exact closed-neighborhood games and finite certificates.

Written from Definition 4 of paper.txt and the specifications in PROOF.md.
No project module is imported. All cutoffs are strict integer comparisons.
The finite searches are NOT an enumeration of all graphs on 35 or 66 vertices.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, product, permutations
import sys
sys.dont_write_bytecode = True


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def members(mask):
    while mask:
        i = mask.bit_length() - 1
        yield i
        mask ^= 1 << i


def submasks(mask):
    a = mask
    while True:
        yield a
        if a == 0:
            break
        a = (a - 1) & mask


def power(k):
    return Q(2) ** k


def graph(n, edges):
    g = [0] * n
    for u, v in edges:
        need(0 <= u < n and 0 <= v < n and u != v, ('invalid edge', u, v))
        need(not (g[u] >> v & 1), ('duplicate edge', u, v))
        g[u] |= 1 << v
        g[v] |= 1 << u
    return tuple(g)


def bipartite(masks, receivers):
    return graph(len(masks) + receivers,
                 ((i, len(masks) + j) for i, mask in enumerate(masks) for j in members(mask)))


def closed(g):
    return tuple(a | (1 << i) for i, a in enumerate(g))


def exact_game(g, second=False, cutoff=True, initial_d=0, initial_s=0):
    """Definition 4, in residual-hypergraph coordinates. D existential, S universal.

    Two free vertices with identical incidence in every remaining target are
    interchangeable. Duplicate targets can be removed (the winning condition
    is a conjunction). No heuristic or numerical tolerance decides a node.
    """
    n = len(g)
    scale = 1 << n
    initial = tuple(sorted({t & ~initial_s for t in closed(g) if not t & initial_d}))

    @lru_cache(None)
    def visit(free, targets, dom_turn):
        if not targets:
            return True
        if not targets[0]:
            return False
        weights = [scale >> t.bit_count() for t in targets]
        if cutoff and sum(weights) * (1 if dom_turn else 2) < scale:
            return True
        choices = {}
        for v in members(free):
            signature = tuple(i for i, t in enumerate(targets) if t >> v & 1)
            if signature not in choices:
                choices[signature] = v
        ordered = sorted(choices.items(), key=lambda kv: sum(weights[i] for i in kv[0]), reverse=True)
        for signature, v in ordered:
            bit = 1 << v
            if dom_turn:
                nxt = tuple(t for t in targets if not t & bit)
            else:
                nxt = tuple(sorted({t & ~bit for t in targets}))
            result = visit(free ^ bit, nxt, not dom_turn)
            if result == dom_turn:
                return dom_turn
        return not dom_turn

    answer = visit(((1 << n) - 1) & ~(initial_d | initial_s), initial, not second)
    visit.cache_clear()
    return answer


def won(g, description, degrees=None, second=False, cutoff=True):
    if degrees is not None:
        need([a.bit_count() for a in g] == list(degrees), ('degrees', description))
    need(exact_game(g, second=second, cutoff=cutoff), ('Staller win', description))


def neighborhood(g, a):
    result = 0
    for i in members(a):
        result |= g[i]
    return result


def hall(g, board, loops=0):
    return all(((neighborhood(g, a) | (a & loops)) & board).bit_count() >= a.bit_count()
               for a in submasks(board))


def arithmetic_and_profiles():
    survivors = set()
    def lists(k, upper, budget, prefix=()):
        if not k:
            yield prefix
            return
        for e in range(1, upper + 1):
            cost = 1 - power(-e)
            if cost <= budget:
                yield from lists(k - 1, e, budget - cost, prefix + (e,))
    for k in range(3, 7):
        for es in lists(k, 31-k, Q(3)):
            if sum(es) % 2:
                continue
            h = es[0] + 4
            w = [power(-e) for e in es]
            after = 35-k-h+sum(w[1:])
            replies = [i for i in range(1, k) if after+4+es[i]+w[i] >= 32]
            if not replies and after+5 < 32:
                continue
            if h >= 8:
                need(after+5 < 32 and all(es[i] == es[0] and after+4+es[i]+w[i] < 33
                                         for i in replies), ('forced exchange', es))
            if sum(es[1:]) < 8:
                need(h <= 9, ('small surplus', es))
                continue
            need(k in (3,4), ('hub count', es))
            if k == 3 and es[-1] >= 6:
                need(32-(4+es[-1])+9+4*w[-1] < 32, ('private opening', es))
                continue
            need(es[:2] == (es[0], es[0]) and es[2:] in ((2,), (4,), (1,1)), es)
            if es != (4,4,4):
                slack = 33-2*h+sum(es[2:])-12
                if slack < 0 or slack == 1:
                    continue
            survivors.add(tuple(e+4 for e in es))
    expected = {(10,10,5,5),(10,10,6)} | {(h,h,8) for h in range(8,12)}
    need(survivors == expected, ('six profiles', survivors))
    # Independently optimize the capped-loss problem by integer DP.
    for d in range(4, 65):
        B = 1 << (d+1)
        cap = (d-1)//2
        dp = [0]
        for p in range(1, 4*d+1):
            dp.append(max(dp[p-i]+(1<<i)-1 for i in range(1,min(cap,p)+1)))
            need(dp[p] == (p//cap)*((1<<cap)-1)+(1<<(p%cap))-1, ('packing',d,p))
        if d in (4,5):
            hs = [h for h in range(2*d, (1<<d)-2*(d-1)) if h+2*dp[h-2*d] >= 1<<d]
            need(hs == ([] if d==4 else list(range(16,24))), ('H',d,hs))
        need(B >= 8*d and 40 < 1<<(5*d), ('scalar', d))
        need((2*d-2)*power(-d) < Q(1,2), ('small shore',d))
        need(Q(6*d,5)*power(-d)+2*d*power(-6*d) < Q(5*d,4)*power(-d), d)
        need(Q(B-1,B)+power(-2*d) < 1, ('split',d))
        for t in range(d, 6*d+1):
            need(power(-t) <= ((6*d-t)*power(-d)+(t-d)*power(-6*d))/(5*d), ('chord',d,t))
        for r in range(1,4):
            need(Q((1<<r)-1,2) <= 2*r, ('hub loss',r))
    for h in range(5,10):
        for loss in range(4):
            need(16+h-loss+2*(3-loss)+power(5-h+loss) <= Q(497,16) < 32, ('movable shore',h,loss))
    for s in range(5,18):
        for c in range(5):
            for j in range(c+1):
                w=s-1+10-j+2*(c-j)+power(5-10+j)
                if c<=3:
                    need(w-(Q(1,2) if (s,c,j)==(17,3,0) else 0)<32, ('isolation weight',s,c,j))
                elif j:
                    need(w<32, ('tight isolation',s,j))
    for h,E in ((10,2),(11,4),(10,4),(9,4)):
        slack=33-2*h+E-12
        for j in range(slack//2+1):
            for t in range(4 if j else 3,34):
                need(3*(t+2-j) > (3 if j<=1 else 2)*t, ('double charge',h,j,t))
    for es, want in (((6,6,2),set()),((6,6,1,1),{1,13})):
        sums={sum(es[i] for i in members(a)) for a in range(1<<len(es))}
        need({a for a in sums if (sum(es)-2*a)%8==4} == want, 'bipartition congruence')
    # Three-eights exchanges: enumerate the load possibilities separately for
    # neutral centers and centers incident with a hub.
    for overlap in range(9):
        base=(8+overlap)+2*(8-overlap)
        for neutral in (False,True):
            capacity=4 if neutral else 3
            for own in ((1,) if neutral else (0,2)):
                for private in range(capacity+1):
                    load=own+2*private+(capacity-private)
                    if base+load+Q(1,4)>=32:
                        need(overlap<=1 and private>=3,'three-eights load')
                        if overlap:
                            need(neutral and private==4,'three-eights unit overlap')
    for d in range(6,129):
        B=1<<(d+1)
        need(B>=13*d and 27*d < 1<<(9*d), ('extension',d))
        need(10*(d+1)+1 <= 9*(1<<(d-3)), ('C base',d))
        for t in range(1,d+1):
            L=B-2*d-t
            need(L>=10*d, ('large class',d,t))
            if 10*(d+t)+1<=9*power(d-t-2):
                # L is exponential in d. Bound the tail using L-d>=9d;
                # do not attempt to materialize an integer with 2^d bits.
                scaled=Q((d+t)*L,L-d)+(2*d+t)*power(-9*d)
                need(scaled < power(d-t-2), ('R from C',d,t))
    print('Exact scalars, cut-weight estimates, six profiles, (H), (C): passed', flush=True)


def partitions(total, cap=None):
    if total == 0:
        yield ()
    else:
        if cap is None:
            cap = total
        for first in range(1, min(total,cap)+1):
            for tail in partitions(total-first, first):
                yield (first,)+tail


def loss_certificates():
    for r in range(3,65):
        for sigma in range(1,r):
            if (1<<sigma)-1 >= r+Q(sigma,2):
                continue
            for j in range(sigma//2+1):
                for l in range(sigma-2*j+1):
                    extra=power(j-2) if j else 0
                    need((1<<l)-1+extra < r+Q(l+j,2), ('near equality',r,sigma,j,l))
    for k in range(2,9):
        for r in ([5,6] if k==2 else [2*((1<<k)-1)]):
            for j in range(k+1):
                a=power(j-2) if j else 0
                for l in range(2*k-2*j+1):
                    for losses in partitions(l):
                        first=sum((1<<v)-1 for v in losses)+a-r-Q(l+j,2)
                        if first < 0:
                            continue
                        need(bool(losses), 'preempt empty')
                        second=losses[0]-Q(l,2)+2+2*a+2*sum((1<<v)-1 for v in losses[1:])-r
                        need(second<=0, ('preemption',r,k,j,losses))
    print('Near-equality and largest-loss certificates: passed', flush=True)


def small_crowns_and_games():
    counts=[]
    for t in range(1,5):
        total=0
        allowed=[a for a in range(1<<t) if 2<=a.bit_count()<=4]
        for masks in combinations_with_replacement(allowed,t+1):
            if sum(a.bit_count()==2 for a in masks)>2:
                continue
            g=bipartite(masks,t)
            if not all(2<=g[i].bit_count()<=4 for i in range(t+1,len(g))):
                continue
            won(g, ('small crown',t,masks), second=True, cutoff=False)
            total+=1
        counts.append(total)
    need(counts==[0,0,10,386], ('crown counts',counts))
    small=0
    for m in (4,5):
        for L in range(m,8):
            for masks in combinations_with_replacement([a for a in range(1<<m) if a.bit_count()>=4],L):
                g=bipartite(masks,m)
                if min(a.bit_count() for a in g)<4:
                    continue
                won(g, ('small bipartite',m,L,masks),cutoff=False)
                edges=[(i,j) for i,a in enumerate(g) for j in members(a) if i<j]
                edges+=list(combinations(range(L,L+m),2))
                won(graph(m+L,edges), ('split completion',m,L,masks),cutoff=False)
                small+=1
    need(small==740, ('small games count',small))
    # Minimal deficiency-one crowns: verify every receiver opening via actual game.
    minimal=0
    for t in range(1,4):
        for masks in combinations_with_replacement(range(1,1<<t),t+1):
            g=bipartite(masks,t)
            if any(neighborhood(g,a).bit_count()<a.bit_count() for a in range((1<<(t+1))-1)):
                continue
            for v in range(t+1,len(g)):
                need(exact_game(g,second=True,initial_d=1<<v,cutoff=False), ('fixed crown opener',masks,v))
            minimal+=1
    print('Brute-force games: 396 small second-player crowns, 740 bipartite/split inputs;', minimal, 'minimal crowns', flush=True)


def small_structural_checks():
    tested=0
    for n in range(1,6):
        edges=list(combinations(range(n),2)); full=(1<<n)-1
        for code in range(1<<len(edges)):
            g=graph(n,[e for i,e in enumerate(edges) if code>>i&1])
            # All loop sets: two-copy Hall certificate checked against original game.
            for loops in range(1<<n):
                if hall(g,full,loops):
                    # Already dominated loop targets are omitted, not altered.
                    # Embed pre-dominated vertices with a new D vertex.
                    ext=list(g)+[loops]
                    for i in members(loops): ext[i]|=1<<n
                    need(exact_game(tuple(ext),second=True,initial_d=1<<n,cutoff=False), ('Hall/game',g,loops))
                    tested+=1
            if n==5:
                cuts=[sum((a & ~shore).bit_count() for i,a in enumerate(g) if shore>>i&1) for shore in range(1<<n)]
                for terminals in (3,7):
                    shores=[]
                    for terminal in members(terminals):
                        opts=[a for a in range(1<<n) if a&terminals == 1<<terminal]
                        value=min(cuts[a] for a in opts)
                        best=[a for a in opts if cuts[a]==value]
                        smallest=min(best,key=int.bit_count)
                        need(all(smallest & ~a == 0 for a in best), 'isolating containment')
                        need(all(smallest & a == 0 for a in shores), 'disjoint isolating shores')
                        shores.extend(best)
            # All domains, not just balanced degree colorings: minimal maximizers.
            ns=[neighborhood(g,a) for a in range(1<<n)]
            f=[a.bit_count()-ns[a].bit_count() for a in range(1<<n)]
            maximizers=[]
            for domain in range(1<<n):
                best=max(f[a] for a in submasks(domain))
                a=min((a for a in submasks(domain) if f[a]==best),key=int.bit_count)
                t=ns[a]; rem=full & ~(a|t)
                need(not a&t, ('independent maximizer',g,domain))
                need(all((g[v]&a).bit_count()>=2 for v in members(t)), 'receiver degree')
                need(hall(g,rem,full^domain), 'complementary matching')
                maximizers.append(a)
            for a in maximizers:
                for b in maximizers:
                    need(not ns[a]&b, 'no cross edges')
    # Two-opening common-vertex and minimum-cut certificates on every small
    # almost-regular residual graph, with every balanced assignment of colors.
    exchanges=0
    for n in range(2,6):
        pairs=list(combinations(range(n),2)); full=(1<<n)-1
        for code in range(1<<len(pairs)):
            g=graph(n,[e for i,e in enumerate(pairs) if code>>i&1])
            degrees=[a.bit_count() for a in g]; r=min(degrees)
            if not r or max(degrees)>r+1: continue
            z=sum(1<<i for i,d in enumerate(degrees) if d==r+1)
            colored=full^z
            if colored.bit_count()%2: continue
            for part in combinations(tuple(members(colored)),colored.bit_count()//2):
                u=sum(1<<i for i in part); v=colored^u
                if not v: continue
                def cut(shore):
                    return sum((g[i]&~shore).bit_count() for i in members(shore))+(v&shore).bit_count()+(u&~shore).bit_count()
                shore=min(range(1<<n),key=lambda a:(cut(a),min(a.bit_count(),n-a.bit_count())))
                small=min(shore.bit_count(),n-shore.bit_count())
                for piece,hood in ((shore,u),(full^shore,v)):
                    need(hall(g,piece,hood),'minimum-cut opening certificate')
                    if piece.bit_count()==small:
                        for i in members(piece):
                            loss=(g[i]&~piece).bit_count()+int(bool((1<<i)&colored&~hood))
                            need(2*loss<r+1,'minimum-cut smaller loss cap')
                domain=v|z
                f={a:a.bit_count()-neighborhood(g,a).bit_count() for a in submasks(domain)}
                best=max(f.values())
                if best>1: continue
                common=v
                if best:
                    for a,value in f.items():
                        if value==1: common &= a
                need(bool(common),'common colored vertex')
                for x in members(common):
                    need(hall(g,full^(1<<x),u|g[x]),'post-exchange matching')
                    edges=[(i,j) for i,a in enumerate(g) for j in members(a) if i<j]
                    edges += [(i,n) for i in members(u)]+[(i,n+1) for i in members(v)]
                    actual=graph(n+2,edges)
                    need(exact_game(actual,second=True,initial_d=(1<<n)|(1<<x),initial_s=1<<(n+1),cutoff=False),'actual exchanged game')
                    exchanges+=1
    # Transfer paths: all mutual graphs and initial loss patterns on four vertices.
    edges=list(combinations(range(4),2))
    for code in range(64):
        g=graph(4,[e for i,e in enumerate(edges) if code>>i&1])
        for loss in product(range(4),repeat=4):
            if sum(loss)>3 or any(g[i].bit_count()+loss[i]>4 for i in range(4)):
                continue
            def transfer(path,cut):
                used=sum(1<<i for i in path)
                for i in range(4):
                    j=loss[i]+(g[i]&used).bit_count()
                    if used>>i&1 or j<2: continue
                    need(not path or g[i]>>path[-1]&1, 'transfer path')
                    need(0<=cut+4-2*j<=cut, 'transfer cut')
                    transfer(path+(i,),cut+4-2*j)
            transfer((),sum(loss))
    print('All graphs through order five: Hall/game, minimal maximizers, cuts;',tested,'loop certificates;',exchanges,'actual exchanges; transfer paths passed',flush=True)


def local_arithmetic():
    # Enumerate actual receiver degree multisets rather than the proof's derived bound.
    for max_degree,limit in ((8,16),(4,19)):
        for t in range(3,9):
            for ds in combinations_with_replacement(range(2,max_degree+1),t):
                if sum(d>4 for d in ds)>1: continue
                for a in range(t+2,limit-t+1):
                    p=sum(ds)-3*a
                    if p<0 or max(ds)>a: continue
                    need(a+t!=19,'order 19')
                    for j in range(min(p,a)+1):
                        if j and (t<4 or a-j<a-t): continue
                        extra=16*power(j-a) if j else 0
                        need(extra<=j, ('extra hub target',a,j))
                        w=a-Q(j,2)+sum(16*power(-d-1) for d in ds)+extra
                        need(w<16, ('local potential',max_degree,a,ds,j,w))
                        if max_degree==8:
                            need(w<=a+t-Q(15,32), 'order35 margin')
    for L,cap in [(33,19)]+[(32+b,20) for b in range(2,6)]:
        for d,e,z,k in product(range(2,8),range(2,8),range(5),range(10)):
            if k<max(z,4 if z else 0) or 3*(d+e+k-z)+2*z>cap: continue
            if z:
                need(L!=33 and z==k==4,'neutral overlap')
                continue
            for s in range(d,L+1,2):
                for u in range(e,L+1,2):
                    if s+u<=L+k:
                        need(min(s,u)<=(16 if L==33 else 19), 'small local board')
    print('Degree-four local receiver degree tables and board sizes: passed',flush=True)


def degree_five_tables():
    records=[]
    for h in range(16,23):
        p=64-2*h; bad=[]
        for D in range(2,p//4-1):
            for j in range((p-16)//2+1):
                for t in range(4,h+j-D+1):
                    a=t+D
                    if a-j<D: continue
                    for n in range(t+1):
                        for m in range(t-n+1):
                            fives=4*D+j+2*n+m
                            fours=t-n-m-fives
                            if fours<0: continue
                            # Sum the degrees and weights directly, independent of simplified formula.
                            need(4*(a-j)+5*j == 2*n+3*m+4*fours+5*fives,'degree-five stubs')
                            weight=(a-j)+Q(j,2)+4*n+2*m+fours+Q(fives,2)
                            if j: weight+=32*power(j-a)
                            need(weight==2*t-D-j+2*n+Q(m,2)+(32*power(j-a) if j else 0),'weight formula')
                            if weight<32 or (a,t,D,j,n,m)==(17,15,2,0,2,0): continue
                            bad.append((a,t,D,j,n,m))
        results=set()
        for left,right in combinations_with_replacement(bad,2):
            a,t,D,j,n,m=left; aa,tt,DD,jj,nn,mm=right
            for z in range(min(j,jj)+1):
                for k in range(max(z,5 if z else 0,a+t+aa+tt-z-64),min(t,tt)+1):
                    F=p-2*(j+jj-z)-4*(D+DD+k-z)
                    if F<0 or 2*(n+nn)+m+mm>F+4*k: continue
                    results.add((z,k,n,m,nn,mm,F))
                    need(j==jj==z and k==5 and z in (2,3),'common-neutral record')
                    shared_twos=1 if z==2 else 0
                    need(2*(max(0,n-shared_twos)+max(0,nn-shared_twos))>F,'exclusive loss contradiction')
        records.append(results)
    want=[{(2,5,2,0,2,0,0),(3,5,2,0,2,0,2)}, {(3,5,2,0,2,0,0)}]+[set() for _ in range(5)]
    need(records==want, ('degree-five records',records))
    # Exceptional weight-32 boards: different circular placements of the two heavies.
    for pos in range(1,15):
        degrees=[2,4]+[5]*12; degrees.insert(pos,2)
        cursor=0; edges=[]
        for i,d in enumerate(degrees):
            for b in range(d): edges.append(((cursor+b)%17,17+i))
            cursor+=d
        g=graph(32,edges)
        need(all(g[i].bit_count()==4 for i in range(17)), 'exceptional rows')
        targets=closed(g)
        def state(d,s):
            weights=[(t & ~s,64 >> (t & ~s).bit_count()) for t in targets if not t&d]
            loads={v:sum(w for t,w in weights if t>>v&1) for v in members(((1<<32)-1)&~(d|s))}
            return sum(w for t,w in weights),loads
        w,loads=state(0,0)
        need(w==64,'exceptional weight')
        # Test every maximum-load opening, not a selected tie-break.
        for opener in [v for v in loads if loads[v]==max(loads.values())]:
            need(opener<17,'exceptional opening in A')
            d=1<<opener
            for st in members(((1<<32)-1)^d):
                w,_=state(d,1<<st)
                need(w<=64,'first greedy pair')
                if w<64: continue
                heavy=[17+i for i,x in enumerate(degrees) if x==2 and targets[17+i]>>st&1 and not targets[17+i]&d]
                need(len(heavy)==1,'remaining heavy')
                v=heavy[0]
                answers=list(members(g[v])) if st==v else [v]
                for answer in answers:
                    w,ls=state(d|(1<<answer),1<<st)
                    need(w+max(ls.values(),default=0)<64,('exceptional two-round',pos,opener,st,answer))
        won(g,('exceptional board',pos))
    print('Degree-five complete row/pair enumeration:',[sorted(x) for x in records],'; exceptional replies passed',flush=True)


def decomposition_examples():
    # Bipartite degree realization, independently choosing the most constrained
    # sender first. These are witnesses for testing certificates, not a graph
    # enumeration used in the unrestricted proof.
    def realize(left_degrees,right_degrees,offset):
        demand=list(right_degrees); edges=[]
        for i in sorted(range(len(left_degrees)),key=lambda i:(left_degrees[i],i),reverse=True):
            chosen=sorted(range(len(demand)),key=lambda j:(demand[j],j),reverse=True)[:left_degrees[i]]
            need(all(demand[j]>0 for j in chosen),'degree realization')
            for j in chosen:
                edges.append((offset+i,offset+len(left_degrees)+j)); demand[j]-=1
        need(not any(demand),'degree realization remainder')
        return edges
    count=0
    # Equality t=4(d-1), at both orders 34 and 35.
    for common in (0,1):
        edges=realize([3]*8,[4]*6,0)+realize([3]*8,[4]*6,14)
        rest=list(combinations(range(28,32+common),2))
        if common:
            removed={(28,29),(30,32),(31,32)}
            rest=[e for e in rest if e not in removed]
        edges+=rest
        U=list(range(8))+[28,29]; V=list(range(14,22))+[30,31]
        C=[32] if common else []
        H=graph(32+common,edges)
        for off in (0,14):
            a=sum(1<<i for i in range(off,off+8)); t=sum(1<<i for i in range(off+8,off+14))
            need(neighborhood(H,a)==t and all((neighborhood(H,ss)&a).bit_count()>=ss.bit_count() for ss in submasks(t)),'equality matching')
            local=bipartite([((1<<6)-1) & (H[i]>>(off+8)) for i in range(off,off+8)],6)
            need(sum(power(-x.bit_count()) for x in closed(local))<1,'equality local potential')
            won(local,('equality local',common,off),cutoff=False)
        n=len(H)
        edges += [(i,n) for i in U+C]+[(i,n+1) for i in V+C]
        actual=graph(n+2,edges)
        need(min(x.bit_count() for x in actual)==4,'equality original degrees')
        won(actual,('equality full',common)); count+=1
    # One spare incidence, including a possible boundary incidence.
    for prefix in ((5,),(3,),(2,2)):
        for loss in (0,1):
            p=list(prefix)+[1]*(6+loss-sum(prefix))
            p += [0]*(6-len(p))
            rd=[3+x for x in p]; rd[-1]-=loss
            edges=realize([3]*8,rd,0)+realize([3]*8,[4]*6,14)
            removed={(28,29),(30,31)} | ({(31,32)} if loss else set())
            edges += [e for e in combinations(range(28,33),2) if e not in removed]
            if loss: edges.append((13,31))
            H=graph(33,edges)
            U=list(range(8)); V=list(range(14,22))
            for i in range(33):
                if i not in U+V and H[i].bit_count()==3:
                    (U if len(U)<=len(V) else V).append(i)
            need(len(U)==len(V),'balanced slack colors')
            for off in (0,14):
                a=sum(1<<i for i in range(off,off+8)); t=sum(1<<i for i in range(off+8,off+14))
                need(all((neighborhood(H,ss)&a).bit_count()>=ss.bit_count() for ss in submasks(t)),'slack matching')
                local=graph(14,[(i-off,j-off) for i,j in edges if off<=i<j<off+14])
                need(sum(power(-x.bit_count()) for x in closed(local))<1,'slack local potential')
                won(local,('slack local',prefix,loss,off),cutoff=False)
            full=graph(35,edges+[(i,33) for i in U]+[(i,34) for i in V])
            expected=sorted([len(U),len(V)]+[3+x for x in prefix]+[4]*(33-len(prefix)))
            need(sorted(x.bit_count() for x in full)==expected,'slack original degrees')
            won(full,('slack full',prefix,loss)); count+=1
    # Two spare incidences with an undominated neutral on a deficient side.
    edges=realize([4]+[3]*8,[4]*7,0)+realize([3]*9,[4]*6+[3],16)
    H=graph(32,edges)
    U=list(range(1,9))+[31]; V=list(range(16,25))
    for off,colors in ((0,U),(16,V)):
        local=graph(16,[(i-off,j-off) for i,j in edges if off<=i<j<off+16])
        potential=sum(power(-x.bit_count()) for x in closed(local))
        if off==0: potential+=power(-8)
        need(potential<1,'neutral deficient-side extra target')
        won(local,('two spare local',off),cutoff=False)
    won(graph(34,edges+[(i,32) for i in U]+[(i,33) for i in V]),'two spare full')
    count+=1
    print('Concrete equality/one-spare/two-spare decompositions:',count,'full games and local matching/potential checks passed',flush=True)


def gledel_and_sharp_classes():
    for d in range(1,7):
        masks=[]
        for choice in product((0,1),repeat=d):
            mask=sum(1<<(2*i+b) for i,b in enumerate(choice))
            masks.extend((mask,mask))
        g=bipartite(masks,2*d)
        need(len(g)==(1<<(d+1))+2*d and min(x.bit_count() for x in g)==d,'Gledel degree/order')
        # For fixed X-transversal only the indexed Y pair matters: enumerate
        # both choices on that pair. All other Y choices are irrelevant.
        targets=closed(g)
        for choice in product((0,1),repeat=d):
            x=sum(1<<(len(masks)+2*i+b) for i,b in enumerate(choice))
            index=sum(b<<(d-1-i) for i,b in enumerate(choice))
            for y in (2*index,2*index+1):
                need(targets[y] & (x|(1<<y)) == targets[y], 'pairing trap')
        if d==4:
            split_edges=[(i,j) for i,a in enumerate(g) for j in members(a) if i<j]
            split_edges+=list(combinations(range(len(masks),len(g)),2))
            split=graph(len(g),split_edges)
            need(min(a.bit_count() for a in split)==4 and closed(split)[:32]==targets[:32], 'split attainment')
            # Literal exhaustive enumeration of all 2^20 terminal transversals.
            traps=0
            for selection in range(1<<20):
                s=sum(1<<(2*i+((selection>>i)&1)) for i in range(20))
                need(any(t&s==t for t in targets[:32]),'40-vertex transversal')
                traps+=1
            need(traps==1048576,'transversal count')
    # The 39-vertex deletion: enumerate all core continuations and every first deviation.
    cols=[]
    for choice in product((0,1),repeat=4):
        c=sum(1<<(2*i+b) for i,b in enumerate(choice)); cols.extend((c,c))
    cols.pop(); m=8
    rows=[sum(1<<i for i,c in enumerate(cols) if c>>v&1) for v in range(m)]
    finished=switched=0
    def phase(d,s):
        nonlocal finished,switched
        free=((1<<m)-1)&~(d|s)
        if not free:
            missed=[i for i,c in enumerate(cols) if not c&d]
            need(len(missed)<=1,'deletion miss')
            y=missed[0] if missed else 0
            need(sum(power(-r.bit_count()) for i,r in enumerate(rows) if not d>>i&1 and not r>>y&1)<Q(1,2),'repair potential')
            finished+=1; return
        weights=[(c,1<<(m-(c&~s).bit_count())) for c in cols if not c&d]
        # Match the specified least-labelled tie break, independently calculated.
        v=min(members(free),key=lambda v:(-sum(w for c,w in weights if c>>v&1),v))
        d |= 1<<v; free ^= 1<<v
        for w in members(free): phase(d,s|(1<<w))
        extra=min(members(free),key=lambda v:(rows[v].bit_count(),v))
        remaining=list(sorted(members(free^(1<<extra))))
        pairs=[remaining[i:i+2] for i in range(0,len(remaining),2)]
        for choices in product(*pairs):
            ss=s|sum(1<<v for v in choices)
            need(ss.bit_count()<=3 and all(c&~ss for c in cols),'deletion pairing')
        for y in range(len(cols)):
            q=sum(power(-(r&~(1<<y)).bit_count()) for i,r in enumerate(rows) if not (d|(1<<extra))>>i&1)
            need(q<Q(1,2),'deletion switched open targets')
            switched+=1
    phase(0,0)
    need((finished,switched)==(105,4588), ('39-vertex phase counts',finished,switched))
    # Nine-core paired twins: independently verify greedy projection for every S reply.
    cols=cols[:-1]
    cols=[c|(((c>>0)&1)<<8) for c in cols]
    twin_graph=bipartite(cols,9)
    need(len(twin_graph)==39 and min(a.bit_count() for a in twin_graph)==4,'twin degrees/order')
    need(all(cols[i]==cols[i+1] for i in range(0,len(cols),2)),'twin pairs')
    def twin(d,s):
        alive=[c for c in cols[::2] if not c&d]
        free=511&~(d|s)
        if not alive: return
        need(bool(free),'unhit twin target')
        load={v:sum(power(-(c&~s).bit_count()) for c in alive if c>>v&1) for v in members(free)}
        v=max(load,key=load.get); d|=1<<v; free^=1<<v
        if not free: need(all(c&d for c in cols),'twin exhaustion')
        for w in members(free): twin(d,s|1<<w)
    twin(0,0)
    print('Gledel d=1..6; 1,048,576 literal d=4 transversals; deletion phase 105/4588; twin projection: passed',flush=True)


def compositions(n,k):
    if k==1:
        yield (n,)
    else:
        for i in range(n+1):
            for rest in compositions(n-i,k-1): yield (i,)+rest


def perfect_matchings(items):
    if not items:
        yield ()
    else:
        for j in range(1,len(items)):
            rest=items[1:j]+items[j+1:]
            for matching in perfect_matchings(rest): yield ((items[0],items[j]),)+matching


def search_families():
    cubes=[]
    for hubs in ((8,8,8),(9,9,8),(10,10,8),(11,11,8),(10,10,6),(8,8,8,8),(9,9,6,6),(10,10,6,6)):
        colors=[32+i for i,h in enumerate(hubs) for _ in range(h)]
        released=len(colors)//2; count=0
        for a in range(max(0,released-8),9):
            if not 0<=released-a<=8: continue
            deleted=list(range(a))+list(range(8,8+released-a))
            for shift in range(len(colors)):
                edges=[(v,v^(1<<b)) for v in range(32) for b in range(4)
                       if not v>>b&1 and not (b==0 and v//2 in deleted)]
                endpoints=[2*e+bit for bit in (0,1) for e in deleted]
                edges += [(v,colors[(j+shift)%len(colors)]) for j,v in enumerate(endpoints)]
                won(graph(32+len(hubs),edges), ('cube',hubs,a,shift),[4]*32+list(hubs))
                count+=1
        cubes.append(count)
    need(cubes==[120,104,84,60,104,32,60,32],('cube counts',cubes))
    print('Cube-spoke searches:',cubes,flush=True)
    crowns=0
    for patterns in combinations_with_replacement(list(product(range(3),repeat=2)),4):
        edges=[]
        for b,(x,y) in enumerate(patterns):
            off=3+7*b
            edges += [(off+i,off+j) for i in range(4) for j in range(4,7)]
            edges += [(off+i,x if i<3 else y) for i in range(4)]
        edges+=list(combinations(range(31,35),2))+[(0,v) for v in range(31,35)]
        g=graph(35,edges)
        if min(g[i].bit_count() for i in range(3))<=4: continue
        need(all(g[i].bit_count()==4 for i in range(3,35)),'four-block low degrees')
        won(g,('four-block',patterns)); crowns+=1
    need(crowns==89,('four-block count',crowns))
    cycles=[]
    for hubs in ((8,8,8),(9,9,8),(10,10,8),(11,11,8),(10,10,6),(10,10,5,5),(10,5,10,5)):
        k=len(hubs); L=35-k; count=0
        for gaps in compositions(L-sum(hubs),k):
            color=[c for i,(h,z) in enumerate(zip(hubs,gaps)) for c in [i]*h+[-1]*z]
            neutral=tuple(i for i,c in enumerate(color) if c<0)
            edges=[(i,(i+1)%L) for i in range(L)]+[(i,L+c) for i,c in enumerate(color) if c>=0]
            if k==3:
                additions=[tuple((i,i+L//2) for i in range(L//2))+p for p in perfect_matchings(neutral)]
            else:
                run=[i for i in range(L) if i not in neutral]
                pairs=list(zip(run[:15],run[15:])); x=neutral[0]
                additions=[tuple(pairs[:j]+pairs[j+1:]+[(u,x),(v,x)]) for j,(u,v) in enumerate(pairs)]
            for extra in additions:
                all_edges=edges+list(extra)
                normalized=[tuple(sorted(e)) for e in all_edges]
                if any(u==v for u,v in normalized) or len(set(normalized))!=len(normalized): continue
                won(graph(35,all_edges),('run/chord',hubs,gaps),[4]*L+list(hubs)); count+=1
        cycles.append(count)
    need(cycles==[2010,185,21,3,185,52,52],('cycle counts',cycles))
    print('Four-block search:',crowns,'; run/chord searches:',cycles,flush=True)


def dihedral_min(a):
    return min(b[i:]+b[:i] for b in (a,a[::-1]) for i in range(len(a))) == a


def bag_graph(sizes):
    bags=[]; offset=0
    for size in sizes:
        bags.append(tuple(range(offset,offset+size))); offset+=size
    edges=[]
    for i,bag in enumerate(bags):
        edges.extend((u,v) for u in bag for v in bags[(i+1)%len(bags)])
    return bags,edges


def bag_searches():
    c5=0
    for nonnegative in compositions(29,5):
        a=tuple(x+1 for x in nonnegative)
        if not dihedral_min(a) or min(a[i-1]+a[(i+1)%5] for i in range(5))!=4: continue
        _,edges=bag_graph(a)
        won(graph(34,edges),('C5 bags',a),cutoff=False); c5+=1
    need(c5==491,('C5 count',c5))
    counts=Counter()
    for a in product((1,2,3),repeat=10):
        if sum(a)!=16 or not dihedral_min(a): continue
        ds=[a[i-1]+a[(i+1)%10] for i in range(10)]
        if any(d not in (3,4) for d in ds): continue
        bags,base=bag_graph(a+a)
        choices=[range(a[i]+1) if ds[i]==3 else (0,) for i in range(10)]
        for numbers in product(*choices):
            edges=list(base); hs=[0,0]
            for i in range(10):
                if ds[i]!=3: continue
                for j,v in enumerate(bags[i]):
                    c=int(j>=numbers[i]); edges.extend(((v,32+c),(v+16,33-c)))
                    hs[c]+=1; hs[1-c]+=1
            need(hs[0]==hs[1] and hs[0] in (12,14),'two-hub bag degrees')
            won(graph(34,edges),('two-hub bags',a,numbers),[4]*32+hs); counts[hs[0]]+=1
        places=[i for i in range(10) if ds[i]==3]
        for tail in product(range(3),repeat=len(places)-1):
            cs=(0,)+tail; edges=list(base); hs=[0]*3
            for i,c in zip(places,cs):
                for v in bags[i]:
                    edges.extend(((v,32+c),(v+16,32+(c+1)%3)))
                    hs[c]+=1; hs[(c+1)%3]+=1
            if min(hs)<=4: continue
            won(graph(35,edges),('three-hub bags',a,cs),[4]*32+hs); counts['three']+=1
    need(dict(counts)=={12:2592,14:2916,'three':5646},('bag counts',counts))
    print('Plain-minimax C5 bags:',c5,'; hub-bag games:',dict(counts),flush=True)


def repair_phases():
    stats=Counter()
    def test(m,cols,d):
        t=m-2*d; X=(1<<m)-1; Y=(1<<len(cols))-1
        need(t>=1 and sum(power(-c.bit_count()) for c in cols)<2,'repair input')
        rows=[sum(1<<i for i,c in enumerate(cols) if c>>v&1) for v in range(m)]
        initial=sum(power(-r.bit_count()) for r in rows)
        def end(dx,sx,dy,sy,pairs=()):
            need(sy.bit_count()<=t+1,'deviation budget')
            for choice in product(*pairs):
                ss=sx|sum(1<<i for i in choice)
                need(all(c&~ss or dy>>i&1 for i,c in enumerate(cols)),'core domination at end')
            q=sum(power(-(r&~sy).bit_count()) for i,r in enumerate(rows) if not dx>>i&1 and not r&dy)
            need(q<=power(t+1)*initial,'R residual')
            stats['end']+=1
            if q<Q(1,2): stats['certified']+=1
        @lru_cache(None)
        def turn(dx,sx,dy,sy,last):
            free=X&~(dx|sx)
            live=[(i,c,power(-(c&~sx).bit_count())) for i,c in enumerate(cols) if not dy>>i&1 and not c&dx]
            need(sum(w for i,c,w in live)<2,'core potential invariant')
            misses=[i for i,c,w in live if not c&~sx]
            need(len(misses)<=1 and all(not sy>>i&1 for i in misses),'free unique miss')
            if misses:
                dy|=1<<misses[0]; stats['repair']+=1
            elif free:
                if last>=0 and not dy and sy.bit_count()==t+1:
                    v=min(members(free)); dx|=1<<v; free^=1<<v
                    remaining=sorted(members(free)); pairs=tuple(tuple(remaining[i:i+2]) for i in range(0,len(remaining),2))
                    need(sx.bit_count()+len(pairs)<=d-1,'core switch pairing')
                    stats['switch']+=1; end(dx,sx,dy,sy,pairs); return
                if last>=0:
                    allowed=free if cols[last]&dx else free&cols[last]
                    need(bool(allowed),'available deviation reply')
                    v=min(members(allowed))
                else:
                    v=min(members(free),key=lambda v:(-sum(w for i,c,w in live if c>>v&1),v))
                dx|=1<<v; free^=1<<v
            need(all(c&dx or dy>>i&1 for i,c in enumerate(cols) if sy>>i&1 or not c&free),'secured centers')
            if not free:
                end(dx,sx,dy,sy); return
            for v in members(free): turn(dx,sx|1<<v,dy,sy,-1)
            for v in members(Y&~(dy|sy)): turn(dx,sx,dy,sy|1<<v,v)
        turn(0,0,0,0,-1)
        if power(t+1)*initial<Q(1,2): won(bipartite(cols,m),('R full game',m,cols))
    # Independently generated incidence families: up to two (possibly equal)
    # rank-two columns plus dense columns; all four-vertex complete edge
    # systems inside a five-core; and a six-core cycle with a dense column.
    rank_two=[sum(1<<i for i in p) for p in combinations(range(5),2)]
    for sparse_count in range(3):
        for sparse in combinations_with_replacement(rank_two,sparse_count):
            test(5,list(sparse)+[(1<<5)-1]*(4-sparse_count),2)
    for four in combinations(range(5),4):
        test(5,[sum(1<<i for i in edge) for edge in combinations(four,2)],2)
    test(6,[(1<<i)|(1<<((i+1)%6)) for i in range(6)]+[(1<<6)-1],2)
    for sparse in rank_two:
        test(5,[sparse]+[(1<<5)-1]*6,2)
    need(all(stats[k]>0 for k in ('switch','repair','end','certified')),'repair coverage')
    print('Every Staller continuation on small core/repair inputs:',dict(stats),flush=True)


def main():
    arithmetic_and_profiles()
    loss_certificates()
    small_crowns_and_games()
    small_structural_checks()
    local_arithmetic()
    degree_five_tables()
    decomposition_examples()
    gledel_and_sharp_classes()
    repair_phases()
    search_families()
    bag_searches()
    print('PASS: all independent finite checks passed. The unrestricted bounds remain analytic; the exact open minima are NOT determined.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print('FAIL:',repr(exc),file=sys.stderr,flush=True)
        raise
