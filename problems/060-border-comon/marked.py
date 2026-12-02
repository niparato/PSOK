"""Checks for the pole quotient, marked flattenings and transverse Hessian lift."""
from itertools import combinations_with_replacement as cwr, combinations, product
from math import prod, factorial
from fractions import Fraction
from cyclic import rank


def need(ok, msg):
    if not ok:
        raise AssertionError(msg)


def skew(a,b,c):
    def block(mat, sign, r):
        return [sign*x for x in mat[r]]
    return [sum((block(mat,sign,r) for mat,sign in row), [])
            for row in (((a,0),(c,1),(b,-1)), ((c,-1),(a,0),(a,1)),
                        ((b,1),(a,-1),(a,0))) for r in range(len(a))]


def cubic_checks():
    a,b = [[1,0],[0,1],[0,0]], [[0,0],[1,0],[0,1]]
    need(rank(skew(a,b,[[0,0]]*3))==5, 'cubic binary block')
    need(rank(skew([[1,0],[0,0]],[[0,1],[1,0]],[[0,0],[0,1]]))==6,
         'independent transverse matrices')
    # Actual tensor entries: use the three binary quadrics in Z slices,
    # and any binary mask on the ten cubic monomials with >=2 T,U inputs.
    maskable = [k for k in cwr(range(4),3) if k[1]>=2]
    need(len(maskable)==10,'transverse table')
    base = {(0,0,4),(0,1,5),(1,1,6)}
    counts = [0]*4
    for bits in range(1<<len(maskable)):
        support = base | {k for j,k in enumerate(maskable) if bits>>j&1}
        slices = [[[int(tuple(sorted((i,j,k))) in support) for i in range(7)]
                   for j in range(7)] for k in range(7)]
        if rank([sum(mat,[]) for mat in slices])!=7: continue
        r = rank([[mat[2][2],mat[2][3],mat[3][3]] for mat in slices])
        counts[r]+=1
        # Use a generic pencil of triples in the 4-dimensional slice space:
        # replace the first two directions by adding T,U directions. A 3-plane
        # transverse to the last axis is a graph in this chart. Its exterior
        # rank is computed on the whole tensor, not on the residual Hessian.
        excluded = False
        for x,y,z in product((0,1,-1),repeat=3):
            mats = [[[v+f*w for v,w in zip(ri,rj)] for ri,rj in zip(s,slices[3])]
                    for s,f in zip(slices,(x,y,z))]
            if rank(skew(*mats))>14:
                excluded = True
                break
        need(excluded==(r==3),'cubic full exterior vs relative Hessian')
    need(counts==[0,12,321,669], 'binary-core mask counts')
    print('concise binary-core cubic masks by transverse span dimension:', counts)


def quotient_checks(d):
    n = d+4
    need([r for r in range(2,n+1) if 2*r+d-2<=n]==[2,3], 'quotient budget')
    # All strictly growing dimension lists in the exceptional r=3 count.
    possible = [h for h in combinations(range(4,n+1),d-2) if h[-1]+3<=n]
    need(possible==[tuple(range(4,d+2))],'forced quotient growth')
    # Truncated polynomial algebras with every possible first moment, varying
    # the two subsequent moments. Include invisible summands to make up n.
    for length in range(d+2,n+1):
        for b in range(d+1,length):
            for tail in product((-1,0,1),repeat=length-1-b):
                theta = (0,)*b+(1,)+tail+(0,)*n
                pairing = [[theta[i+j] if max(i,j)<length else 0 for j in range(n)]
                           for i in range(n)]
                quotient_rank = max(i for i,k in enumerate(theta) if k)+1
                need(rank(pairing)==quotient_rank, 'quotient by radical')
                need(rank([row[b-d+1:b+1] for row in pairing[:d]])==d,'pole pivot')


def cyclic_operator_checks(d,k):
    # D_0=Q[u]/u^k, lambda=top coefficient, X maps to 1, Y to u.
    # Baseline X gives B, changing one X to Y gives S. Check BM=S,
    # nondegeneracy and the cyclic basis, without assuming simple spectrum.
    B = [[int(i+j==k-1) for j in range(k)] for i in range(k)]
    M = [[int(i==j+1) for j in range(k)] for i in range(k)]
    need(rank(B)==k and all(sum(B[i][a]*M[a][j] for a in range(k))==int(i+j+1==k-1)
                            for i,j in product(range(k),repeat=2)), 'cyclic slice operator')
    orbit = [[1]+[0]*(k-1)]
    for _ in range(k-1):
        orbit.append([sum(x*y for x,y in zip(row,orbit[-1])) for row in M])
    need(rank(orbit)==k, 'nilpotent cyclic vector')
    # Deform to roots a=l*e, l=1..k. Lagrange weights for the top
    # coefficient are e^(1-k) / prod_{h!=l}(l-h). Form each actual
    # coefficient of the k proposed powers restricted to the two marks,
    # recording its Laurent exponent in e separately from its coefficient.
    roots = range(1,k+1)
    weights = [Fraction(1,prod(l-h for h in roots if h!=l)) for l in roots]
    m=d-2
    for power in (None,0,1,2):  # b=0 (lift by e), 1, u, u^2
        base_exp = 1 if power is None else power
        for i,j in cwr(range(k),2):
            for mon in cwr(range(k+2),m):  # X,Y,T_0,...
                inputs = (2+i,2+j)+mon
                base_count = sum(a>=2 for a in inputs)-2
                index_degree = sum(a-2 if a>=2 else a for a in inputs)
                level = index_degree+base_exp*base_count-(k-1)
                # Transverse coefficient of L_a is b_j(a)*a^i.
                val = 0
                for l,w in zip(roots,weights):
                    b = 1 if power is None else l**power
                    val += w/b**2*prod(b*l**(a-2) if a>=2 else l**a for a in inputs)
                target = int(not (power is None and base_count) and
                             index_degree+(power or 0)*base_count==k-1)
                need(not (level<0 and val) and (val if level==0 else 0)==target,
                     'cyclic marked power limit')


def marked_checks(d):
    quotient_checks(d)
    for k in range(2,6):
        cyclic_operator_checks(d,k)
    m = d-2
    # A tensor of the form (3), with a monomial basis in the Z slices.
    for s in range(1,d):
        t = d-s
        for a,b in [(s,t),(t,s)]:
            # i Y's in a-1 binary inputs; j Y's in b pure inputs;
            # the Z_k slice is the binary tensor supported at weight k.
            need(rank([[int(i+j==k) for j in range(b+1)]
                       for i in range(a) for k in range(d)])==b+1,'binary diagonal')
        need(d+4-(s+1)-(t+1)==2, 'residual budget')
    keys = list(cwr(range(4),m))
    for h in (0,1,-1):  # L_T, including a wholly binary L
        L = (1,-2,h,0)
        N = (2,3,-1,h)  # derivative L'(0), with N_U = L_T
        for c in (1,-2):
            def jet(k):  # normalized tensor entry of P=L^{m-1}M, M=cm N
                return c*sum(N[a]*prod(L[b] for b in k[:i]+k[i+1:]) for i,a in enumerate(k))
            def value(i,j,k,mode):
                q = c*prod(L[a] for a in k)
                if mode=='tangent': return jet(k) if i==j==0 else 0 if i==j else q
                if i!=j: return 0
                return q if not i else prod((2,1,0,h)[a] for a in k)
            for mode in ('tangent','diagonal'):
                for s in range(m+1):
                    rows = [[value(i,j,k+l,mode) for j in range(2) for l in cwr(range(4),m-s)]
                            for i in range(2) for k in cwr(range(4),s)]
                    need(rank(rows)==2, 'separating rank: '+mode)
                # Use the all-X tuple as the pivot. Check the block identity
                # before division by the determinant, for every matrix entry.
                def mat(k):
                    return [[value(i,j,k,mode) for j in range(2)] for i in range(2)]
                (a,b),(f,g) = mat((0,)*m)
                det = a*g-b*f
                adj = ((g,-b),(-f,a))
                need(det!=0, 'invertible example pivot')
                for k in keys:
                    left = mat((k[0],)+(0,)*(m-1))
                    right = mat((0,)+k[1:])
                    for i,j in product(range(2),repeat=2):
                        need(sum(left[i][p]*adj[p][q]*right[q][j]
                                 for p,q in product(range(2),repeat=2))==det*value(i,j,k,mode),
                             'marked pivot interpolation')
                # Symmetry of the integrated tensor: redundant ways of marking
                # two transverse inputs in one degree-d coefficient agree.
                seen = {}
                for k in keys:
                    for i,j in product(range(2),repeat=2):
                        v = value(i,j,k,mode)
                        mon = tuple(sorted((i+2,j+2)+k))
                        need(seen.setdefault(mon,v)==v,'Hessian integrability')
                # Lift by taking only monomials with >=2 transverse inputs.
                lift = {k:v*factorial(d)//prod(factorial(k.count(i)) for i in range(4))
                        for k,v in seen.items()}
                for k in keys:
                    for i,j in product((2,3),repeat=2):
                        mon = tuple(sorted(k+(i,j)))
                        deriv = lift[mon]*mon.count(i)*(mon.count(j)-int(i==j))
                        den = prod(factorial(k.count(l)) for l in range(4))
                        need(deriv*den==d*(d-1)*factorial(m)*value(i-2,j-2,k,mode),
                             'right inverse coefficient')
            # For e(t)=(1,t), L(t)_U=t L(t)_T, recover the coefficient
            # of t in e(t)^2 L(t)^m by exact polynomial interpolation.
            # The maximum degree is 2m+2; integer forward differences give
            # the linear coefficient of binomial(t,j) as (-1)^(j-1)/j.
            for i,j in product(range(2),repeat=2):
                for k in keys:
                    vals = []
                    for t in range(2*m+3):
                        form = (L[0]+t*N[0],L[1]+t*N[1],h+t*N[2],t*(h+t*N[2]))
                        vals.append(c*t**(i+j)*prod(form[a] for a in k))
                        # Taking two derivatives of form^d multiplies the
                        # polarized entries by its two transverse coefficients.
                        need(form[2+i]*form[2+j]==form[2]**2*t**(i+j),'one-power Hessian')
                    linear = 0
                    for l in range(1,len(vals)):
                        vals = [b-a for a,b in zip(vals,vals[1:])]
                        linear += Fraction((-1)**(l-1)*vals[0],l)
                    need(linear==value(i,j,k,'tangent'),'tangent difference coefficient')
    print(f'd={d}: pole quotients, binary blocks, diagonal/tangent Hessian ranks and lifts passed')
