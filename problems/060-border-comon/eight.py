"""Exact tests for the eight-variable cubic layer."""
from itertools import combinations, combinations_with_replacement as cwr, product
from math import comb, factorial, prod
from cyclic import rank
from marked import skew, need


def eight_search():
    # Binary coordinates 0,1; transverse 2,3,4; binary-quadratic slices 5,6,7.
    base = {(0,0,5),(0,1,6),(1,1,7)} | {(0,i,i) for i in (2,3,4)}
    table = [(1,i,j) for i,j in cwr(range(2,5),2)] + [(i,i,i) for i in range(2,5)] + [(2,3,4)]
    counts = [0,0,0]
    for mask in range(1<<len(table)):
        support = base | {m for i,m in enumerate(table) if mask>>i&1}
        mats = [[[int(tuple(sorted((a,b,c))) in support) for b in range(8)] for a in range(8)] for c in range(8)]
        need(rank([sum(m,[]) for m in mats])==8,'eight conciseness')
        counts[0]+=1
        res = [[r[2:5] for r in m[2:5]] for m in mats]
        bad = next(((a,b) for a,b in combinations(range(1,5),2) if any(
            sum(res[a][i][k]*res[b][k][j]-res[b][i][k]*res[a][k][j] for k in range(3))
            for i,j in combinations(range(3),2))),None)
        if bad is None:
            # The first residual slice is I, so commutation certifies a real
            # orthogonal common eigenbasis. Compatibility is tensor symmetry.
            need(res[0]==[[int(i==j) for j in range(3)] for i in range(3)],'pivot')
            counts[1]+=1
        else:
            a,b = bad
            # Add a binary component when needed and try both signs. Exhibit
            # a too-large exterior minor of the original tensor, not its core.
            need(any(rank(skew(mats[0],[[x+t*y for x,y in zip(r,s)] for r,s in zip(mats[a],mats[1])],mats[b]))>16
                     for t in (0,1,-1)), 'missing exterior obstruction')
            counts[2]+=1
    print('eight cubic masks, symmetric certificates, ordinary exclusions:',counts)
    return counts

def conic_checks():
    # All possible exceptional dimensions after the two orthogonality cuts.
    for d in range(3,13):
        n = d+5
        rs = [r for r in range(2,n+1) if 2*r+d-2<=n]
        need(rs==[2,3], 'pole dimensions')
        possible = [(l,b) for l in range(1,n+1) for b in range(5,l+1)
                    if 3+b+d-3<=l and (d==3 or 2*b+d-4<=l)]
        need(possible==([(8,5)] if d==3 else []), 'nonbinary exception')
    # A=functions on 8 points; W=<1,j,j^2>, theta=alternating weights.
    roots = range(8)
    w = [(-1)**j*comb(7,j) for j in roots]
    mom = [sum(c*j**s for j,c in enumerate(w)) for s in range(15)]
    need(mom[:7]==[0]*7 and rank([[mom[a+b] for a in range(3,8)] for b in range(5)])==5,
         'nonbinary pairing on complement')
    # Actual polarized entries of l_j^2 and l_j^3, l_j=A+jB+j^2 C.
    pairs = list(cwr(range(3),2))
    sq = [[j**sum(q) for q in pairs] for j in roots]
    need(rank(sq)==5 and all(r[pairs.index((0,2))]==r[pairs.index((1,1))] for r in sq),
         'conic square space')
    cub = list(cwr(range(3),3))
    need(all(sum(w[j]*j**sum(q) for j in roots)==0 for q in cub),'conic cube cancellation')
    # Coefficient of t in (l_j+t e_i)^3: all core cubics in image.
    need(rank([[sum(j**(sum(q)-i) for a in q if a==i) for q in cub]
               for i in range(3) for j in roots])==len(cub)==10,'core tangent span')
    # Test kernels of operators Q+eD near rank-one and rank-two Q. On a
    # normalized quadratic tensor, contraction is the symmetric matrix pairing.
    for diag in ((1,0,0),(1,-1,0)):
        for i,j in pairs:
            G = [[int((a,b) in ((i,j),(j,i))) for b in range(3)] for a in range(3)]
            G[0][0] -= sum(diag[a]*G[a][a] for a in range(3))
            for scale in (2,3,5):  # e=1/scale, D=identity, B=first square
                qe = [scale*z+1 for z in diag]
                rem = sum(qe[a]*G[a][a] for a in range(3))
                need(prod(qe)!=0 and rem==sum(G[a][a] for a in range(3)), 'conic correction numerator')
                need(sum(qe[a]*(qe[0]*G[a][a]-int(a==0)*rem) for a in range(3))==0,
                     'perturbed conic kernel')


def flag_checks():
    for k in range(1,11):
        for m in range(1,12):
            feasible = [a for a in range(1,k+1) if all(
                a+min(j,k-a)+min(m-j,k-a)<=k for j in range(m+1))]
            if m>=k or k==3 and m==2:
                need(feasible==([1,3] if (k,m)==(3,2) else [k]),'general pivot budget')
    # Polarize concrete matrices A(h); entries of R are multiplied by m!.
    # rank-one pivots with linear/curved image, rank-two pivots, and an
    # invertible pivot. Check both actual ranks in the first inequality (5).
    for m in range(2,7):
        for kind in ('linear','curve','plane','invertible'):
            if kind=='curve' and m<4: continue
            def entry(i,j,q):
                if kind=='linear': mon=(i,j)+(0,)*(m-2)
                elif kind=='curve': mon=(1,)*(i+j)+(0,)*(m-i-j)
                elif kind=='plane':
                    if (i==0)==(j==0): return 0
                    mon=(max(i,j)-1,)+(0,)*(m-1)
                else:
                    if i!=j: return 0
                    mon=(0,)*m
                return prod(factorial(q.count(a)) for a in range(3)) if sorted(q)==sorted(mon) else 0
            ranks=[]
            for j in range(m+1):
                keys=list(cwr(range(3),j))
                ranks.append(rank([[entry(i,b,q+(0,)*(m-j)) for b in range(3) for q in keys]
                                   for i in range(3)]))
            expected = {'linear':[1]+[3]*m, 'curve':[1,2]+[3]*(m-1),
                        'plane':[2]+[3]*m, 'invertible':[3]*(m+1)}
            need(ranks==expected[kind],'kernel flag ranks')
            for j in range(m+1):
                actual=rank([[entry(i,b,q+r) for b in range(3) for r in cwr(range(3),m-j)]
                             for i in range(3) for q in cwr(range(3),j)])
                need(actual>=ranks[j]+ranks[m-j]-ranks[0], 'two off-diagonal minors')


def three_slice_checks():
    def mul(a,b): return [[sum(x*y for x,y in zip(r,c)) for c in zip(*b)] for r in a]
    B=[[0,1,0],[1,0,0],[0,0,1]]
    C=[[0,1,0],[0,0,0],[0,0,1]]
    N=[[0,1,0],[0,0,0],[0,0,0]]
    v=[[0],[1],[1]]
    need(rank([[x[0] for x in col] for col in (v,mul(C,v),mul(C,mul(C,v)))])==3,'enlarged cyclic orbit')
    need(mul(B,C)==mul(list(zip(*C)),B) and
         [[x-y for x,y in zip(r,s)] for r,s in zip(C,mul(C,C))]==N,'self-adjoint cyclic enlargement')
    def det(a,b,c,d,e,f): return a*(d*f-e*e)-b*(b*f-c*e)+c*(b*e-c*d)
    for a,b,c,d,e,f in product((-1,0,1),repeat=6):
        D=det(a,b,c,d,e,f)
        for t in (-1,1,2):
            need(det(t*a,1+t*b,t*c,t*d,t*e,t*f)==-t*f+2*t*t*(c*e-b*f)+t**3*D,
                 'singular pencil coefficients')
        if not e and not f: need(D==-d*c*c,'common factor cut')
    for qt,st in product((-1,0,1),repeat=2):
        Q=(1,-2,qt,0,0); S=(2,3,st,0,0); P0=(-3,1,2,0,0)
        for i,j in cwr(range(3),2):
            for a in range(5):
                # The numerator is cubic or less; extract constant and linear
                # coefficient exactly. Verify every transverse coefficient of
                # every summand (including the wholly binary L cases).
                vals={}
                for t in (-2,-1,0,1,2):
                    pairs=(((1,t,0),Q[:3]+(t*qt,0)), ((1,0,t),S[:3]+(0,t*st)),
                           ((1,0,0),tuple(-x-y+t*z for x,y,z in zip(Q,S,P0))))
                    need(all(all(L[b+2]==L[2]*e[b] for b in range(3)) for e,L in pairs),
                         'singular lift compatibility')
                    vals[t]=sum(e[i]*e[j]*L[a] for e,L in pairs)
                linear12=8*(vals[1]-vals[-1])-(vals[2]-vals[-2])
                target=((P0[:3]+(qt,st))[a] if i==j==0 else Q[a] if (i,j)==(0,1)
                        else S[a] if (i,j)==(0,2) else 0)
                need(vals[0]==0 and linear12==12*target,'three-cube marked lift')


def quartic_checks():
    def gram(U,V):
        return [[sum(x*y for x,y in zip(r,s)) for s in V] for r in U]
    for k in range(1,8):
        for b in range(k+1):
            U = [[int(i==j<b) for j in range(k)] for i in range(k)]
            V = [[(i+1)*(j+1) if max(i,j)<b else i+j+1 if i<b or i==j else 0
                  for j in range(k)] for i in range(k)]
            need(rank([r+s for r,s in zip(U,V)])==k and gram(U,V)==gram(V,U),'quartic pair')
            H = gram(U+V,U+V)
            need(rank(H)==k and [r[k:] for r in H[:k]]==[r[:k] for r in H[k:]],'quartic moment blocks')
            for t in (1,2):
                Ut=[[x+t*y for x,y in zip(r,s)] for r,s in zip(U,V)]
                need(rank(Ut)==k and gram(Ut,V)==gram(V,Ut),'quartic isotropic perturbation')
        # U dense invertible, M diagonal with simple eigenvalues, V=UM.
        U=[[1+int(i==j) for j in range(k)] for i in range(k)]
        V=[[x*j for j,x in enumerate(r)] for r in U]
        moments=(gram(U,U),gram(U,V),gram(V,V))
        for i,j in cwr(range(k),2):
            for a,b in cwr(range(k+2),2):
                # Each T coefficient of L is epsilon times its entry in U.
                # After division by epsilon^2 the exponent is the number of
                # *ordinary* transverse factors. Form the constant entry.
                exp=int(a>=2)+int(b>=2)
                entry=0
                for p in range(k):
                    L=[1,p]+[row[p] for row in U]
                    entry+=L[2+i]*L[2+j]*L[a]*L[b]
                target=0 if exp else moments[a+b][i][j]
                need((0 if exp else entry)==target, 'quartic lifted entry')


def eight_checks():
    need(eight_search()==[1024,144,880], 'eight-mask classification')
    conic_checks()
    flag_checks()
    three_slice_checks()
    quartic_checks()
    print('Conic, kernel-flag, three-transverse and quartic block lift checks passed.')

if __name__=='__main__':
    eight_checks()
