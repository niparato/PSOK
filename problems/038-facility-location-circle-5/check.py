"""Exact arithmetic for the circle rules. No original matrices or code are imported."""
from itertools import combinations, product
from collections import Counter
from flint import arb, ctx, fmpq as Q, fmpq_poly as Poly
from fractions import Fraction
ctx.prec = 384
X = Poly([0,1])
ONE = Poly([1])
ZERO = Poly([])
FIVE = Poly([32,-260,172,3620,-11268,9945])
TWO = Poly([1813,-2128,540])


def rational(text):
    x=Fraction(text)
    return Q(x.numerator,x.denominator)


def evaluate(p, ball):
    v=arb(0)
    for c in reversed(p.coeffs()):
        v=v*ball+arb(c)
    return v


class Root:
    def __init__(self, modulus, low, high):
        self.mod = modulus
        low, high = rational(low),rational(high)
        assert modulus(low)*modulus(high)<0
        coarse = arb(low).union(arb(high))
        deriv = evaluate(modulus.derivative(),coarse)
        assert deriv>0 or deriv<0
        neg_low = modulus(low)<0
        for _ in range(256):
            mid=(low+high)/2
            if (modulus(mid)<0)==neg_low:
                low=mid
            else:
                high=mid
        self.interval=arb(low).union(arb(high))

    def sign(self,p):
        p=p%self.mod
        if not p:
            return 0
        y=evaluate(p,self.interval)
        assert y>0 or y<0, ('undecided',p,y)
        return 1 if y>0 else -1


def vertex(bits, i, s, t):
    """Payoffs and twice the probabilities, integrating each circular gap."""
    people = [0]+[half+int(j>=i) for j,half in enumerate(bits)]
    order = sorted(range(5),key=lambda j:people[j])
    weights = [s,t,ONE-2*s-2*t,t,s]
    mass=[ZERO for _ in people]
    for k,start in enumerate(order):
        prev=order[k-1]
        gap=people[start]-people[prev]+(2 if k==0 else 0)
        for rank,w in enumerate(weights):
            target=order[(k+rank)%5]
            mass[target]=mass[target]+gap*w
    cost=[sum(min(abs(a-b),2-abs(a-b)) for b in people) for a in people]
    assert sum(mass)==2
    # At collisions, gaps on either side must use the order of the cell.
    # The group probabilities at one vertex alone are not enough for polarization.
    return cost,mass


def matrix(bits,s,t,num,den):
    # Give tied labels their *interior* circular order before taking the limit.
    order = [0]+[1+j for j in range(4) if bits[j]==0]+[1+j for j in range(4) if bits[j]==1]
    vertices=[]
    for i in range(5):
        positions=[([0]+[b+int(j>=i) for j,b in enumerate(bits)])[l] for l in order]
        costs=[sum(min(abs(a-b),2-abs(a-b)) for b in positions) for a in positions]
        ps=[ZERO for _ in order]
        for start in range(5):
            length=positions[start]-positions[start-1]+(2 if start==0 else 0)
            for rank,w in enumerate((s,t,ONE-2*s-2*t,t,s)):
                target=(start+rank)%5
                ps[target]+=length*w
        # Independent check of full-cost expectation at a collided vertex.
        vc,vm=vertex(bits,i,s,t)
        assert sum(ps)==2 and sum(a*b for a,b in zip(vc,vm))==sum(a*b for a,b in zip(costs,ps))
        vertices.append((costs,ps))
    return [[2*num*(c[0]+d[0])-den*sum(pj*dj+qj*cj for pj,dj,qj,cj in zip(p,d,q,c))
             for d,q in vertices] for c,p in vertices]


def minor(mat,rows,cols):
    return [[mat[r][c] for c in cols] for r in rows]


def det(mat,root):
    if len(mat)==1:
        return mat[0][0]%root.mod
    ans=ZERO
    for j,a in enumerate(mat[0]):
        if a:
            sub=[row[:j]+row[j+1:] for row in mat[1:]]
            ans+=(-1)**j*a*det(sub,root)
    return ans%root.mod


def upper(root,s,t,num,den):
    assert root.sign(den)==1
    count=Counter()
    for bits in product(range(2),repeat=4):
        full=matrix(bits,s,t,num,den)
        for size in range(1,6):
            for J in combinations(range(5),size):
                face=minor(full,J,J)
                sd=root.sign(det(face,root))
                if sd==0:
                    count['singular']+=1
                    continue
                # Negative minimum on the smallest supporting face implies
                # Bv=-1 has strictly positive solution there (Cramer's rule).
                numerators=[]
                for k in range(size):
                    replaced=[row[:k]+[-ONE]+row[k+1:] for row in face]
                    numerators.append(root.sign(det(replaced,root)))
                assert any(sign!=sd for sign in numerators),(bits,J,numerators,sd)
                count['invertible']+=1
    assert count=={'singular':13,'invertible':483}
    print('16 cells x 31 nonempty supports:',dict(count),'no negative minimum')


def bilinear(a,m,b):
    return sum(x*y*m[i][j] for i,x in enumerate(a) for j,y in enumerate(b))


def sharp(root,s,t,num,den,optimal_family):
    index=[1,3,4]
    bits=(0,0,1,1)
    def face(s,t):
        return minor(matrix(bits,s,t,num,den),index,index)
    H=face(s,t)
    # Cross first two rows to get a point of the equality face.
    a,b=H[:2]
    v=[(a[(j+1)%3]*b[(j+2)%3]-a[(j+2)%3]*b[(j+1)%3])%root.mod for j in range(3)]
    assert all(root.sign(x)>0 for x in v)
    assert all(root.sign(sum(a*b for a,b in zip(row,v)))==0 for row in H)
    assert any(vertex(bits,j,s,t)[0][0]>0 for j in index)
    if optimal_family:
        # Change each of the two independent symmetric weights by one.
        ds,dt=face(s+ONE,t),face(s,t+ONE)
        ds=[[x-y for x,y in zip(row,hr)] for row,hr in zip(ds,H)]
        dt=[[x-y for x,y in zip(row,hr)] for row,hr in zip(dt,H)]
        assert root.sign(bilinear(v,ds,v))<0 and root.sign(bilinear(v,dt,v))==0
        assert root.sign(det(dt,root))!=0
    print('positive exact equality profile verified; family uniqueness checks:',optimal_family)

new=Root(FIVE,'0.27806101914329','0.27806101914330')
old=Root(TWO,'1.245','1.246')
N=27*X**3+26*X**2-2
D=32*X**2-2
ratio=evaluate(N,new.interval)/evaluate(D,new.interval)
assert arb(rational('1.245834317867'))<ratio<arb(rational('1.245834317868'))
assert ratio<old.interval<7-4*arb(2).sqrt()
assert 0<new.interval<arb(Q(1,2))
print('optimal ratio',ratio,'old-rule ratio',old.interval)
for r,t,n,d,unique in [(new,X,N,D,True),(old,ONE*Q(5,18),X,ONE,False)]:
    upper(r,ZERO,t,n,d)
    sharp(r,ZERO,t,n,d,unique)

# Lower-bound witness for all strategyproof rules (perimeter 12).
profiles=[(0,0,0,2,2),(0,0,1,10,10),(0,0,2,2,4),(0,0,2,2,6),
          (0,0,2,3,8),(0,0,3,3,7),(0,0,3,4,8),(0,0,4,4,8)]
alpha=[26,0,0,0,0,10,0,9]
edges=[(1,1,0,0,-1,0,26),(2,4,3,1,1,10,26),(3,0,11,4,-1,2,26),
       (3,6,4,2,1,0,26),(4,2,3,5,-1,3,26),(5,0,11,6,-1,3,12),(6,3,4,7,1,0,12)]
def distance(a,b):
    return min((a-b)%12,(b-a)%12)
social=[[sum(distance(y,x) for x in p) for y in range(12)] for p in profiles]
slack=[[a*b for b in row] for a,row in zip(alpha,social)]
for p,t,u,q,sign,k,w in edges:
    changed=list(profiles[p])
    changed.remove(t)
    changed.append(u)
    assert sorted((sign*x+k)%12 for x in changed)==list(profiles[q]) and w>0
    for y in range(12):
        slack[p][y]+=w*distance(t,y)
        slack[q][y]-=w*distance((sign*t+k)%12,y)
gamma=[]
for p,row in zip(profiles,slack):
    group=[(s,k) for s in [-1,1] for k in range(12) if sorted((s*x+k)%12 for x in p)==list(p)]
    gamma.append(min(Q(sum(row[(s*y+k)%12] for s,k in group),len(group)) for y in range(12)))
denom=sum(a*min(row) for a,row in zip(alpha,social))
assert gamma==[78,-26,-52,156,0,84,0,84] and sum(gamma)/denom==Q(27,26)
print('lower bound, 7 deviations, 8 profiles x 12 breakpoints:',sum(gamma),'/',denom)

# For a moving report y, integrate the cut on the five gaps in the order
# y,1,2,3,4. The self probability and the derivative of the fixed positions'
# payments are linear in the symmetric rank probabilities. It suffices to
# verify the three vertices of the symmetric weight simplex. The constraints
# below contain the distances of every actual profile by triangle inequality.
from z3 import Real, Sum, Solver, Or, unsat
gaps=[Real(f'gap{i}') for i in range(5)]
dist=[Real(f'dist{i}') for i in range(4)]
for weights in [(1,0,0,0,1),(0,1,0,1,0),(0,0,2,0,0)]:  # common scale 2
    # Entry w[i] measures contribution of gap i to chooser y. Gap i is
    # immediately after agent i, so the first person in order is i+1.
    w=[weights[(-i-1)%5] for i in range(5)]
    assert w[0]==w[4]
    own=Sum([x*y for x,y in zip(gaps,w)])
    # Move y clockwise: the last gap lengthens while the first shrinks.
    change=sum((weights[j]-weights[j-1])*dist[j-1] for j in range(1,5))
    solver=Solver()
    solver.add([x>=0 for x in gaps+dist])
    solver.add(Sum(gaps)==2)
    for j in range(4):
        gap=gaps[j+1] if j<3 else gaps[4]+gaps[0]
        diff=dist[j]-dist[(j+1)%4]
        solver.add(diff<=gap,-diff<=gap)
    solver.add(Or(change>own,-change>own))
    assert solver.check()==unsat
print('truthfulness slope test: both deviations, all three extreme symmetric weights verified')
