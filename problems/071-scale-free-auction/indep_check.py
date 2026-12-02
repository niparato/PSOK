"""Independent review of PROOF.md, using exact arithmetic only.

Rebuilt from the weak-tail definition in paper.txt, the payment rules, and the
cell specification in PROOF.md. Does not import or execute the solver checker.
The universal conclusion remains conditional on the analytic inequalities in
PROOF.md; finite distribution tests alone cannot establish it.
"""
from fractions import Fraction as Q
from itertools import product
from functools import lru_cache


def need(test, message):
    if not test:
        raise AssertionError(message)


def decimals(*strings):
    return tuple(Q(s) for s in strings)


def log_interval(x):
    """Rational enclosure from integrating the geometric series for 1/(1-z²)."""
    need(x > 0, 'log domain')
    if x < 1:
        a, b = log_interval(1/x)
        return -b, -a
    shifts = 0
    while x > 2:
        x /= 2
        shifts += 1

    def local(t):
        z = (t-1)/(t+1)
        power = z
        value = Q(0)
        for k in range(100):
            value += 2*power/(2*k+1)
            power *= z*z
        return value, value + 2*power/(201*(1-z*z))

    a, b = local(x)
    c, d = local(Q(2))
    return a+shifts*c, b+shifts*d


def enclose(lo, hi):
    # Avoid enormous denominators when many logarithmic intervals are summed.
    scale = 10**55
    return Q((lo*scale).__floor__(), scale), Q((hi*scale).__ceil__(), scale)


class Curve:
    """A law reconstructed from a concave polygon R, not finite-support sampling."""
    def __init__(self, vertices):
        self.vertices = [(Q(u), Q(r)) for u, r in vertices]
        need(self.vertices[0] == (0, 0) and self.vertices[-1][0] == 1,
             'curve endpoints')
        self.parts = []
        previous = None
        for (l, x), (h, y) in zip(self.vertices, self.vertices[1:]):
            need(0 <= l < h <= 1 and min(x, y) >= 0, 'polygon domain')
            slope = (y-x)/(h-l)
            intercept = x-slope*l
            need(previous is None or previous >= slope, 'nonconcave polygon')
            need(intercept >= 0, 'inverse demand must decrease')
            self.parts.append((l, h, slope, intercept))
            previous = slope
        need(self.area_revenue() > 0, 'positive mean')
        self.top = self.parts[0][2]  # first intercept is zero: bounded laws

    def area_revenue(self):
        return sum((h-l)*(x+y) for (l,x),(h,y) in
                   zip(self.vertices, self.vertices[1:]))

    def benchmark(self):
        # Paper H.3: OPT = 2 integral of the running maximum of R.
        largest = max(y for _, y in self.vertices)
        q = next(u for u, y in self.vertices if y == largest)
        total = Q(0)
        for (l,x),(h,y) in zip(self.vertices, self.vertices[1:]):
            if h <= q:
                total += (h-l)*(x+y)
        total += 2*(1-q)*largest
        # Independent virtual-surplus integral on positive-slope pieces.
        virtual = sum(a*(2*(h-l)-(h*h-l*l))
                      for l,h,a,b in self.parts if a > 0)
        need(virtual == total, 'reserve / virtual benchmark mismatch')
        return q, total

    def sale_mass(self, price):
        if price <= self.vertices[-1][1]:
            return Q(1)
        if price > self.top:
            return Q(0)
        for l,h,a,b in reversed(self.parts):
            if a+b/h >= price:
                return h
            if b and (not l or a+b/l >= price):
                return b/(price-a)
        return Q(0)

    def kernel(self, multiplier):
        """2 integral price * weak sale mass, split at every receiving knot."""
        t = Q(multiplier)
        need(t > 0 and t != 1, 'K1 is second price, not the threshold kernel')
        lower = upper = Q(0)
        prices = {a+b/h for l,h,a,b in self.parts} | {self.top}
        for l,h,a,b in self.parts:
            c,d = t*a,t*b
            if not d:
                exact = 2*(h-l)*c*self.sale_mass(c)
                lower += exact
                upper += exact
                continue
            cuts = {l,h}
            for price in prices:
                if price != c:
                    root = d/(price-c)
                    if l < root < h:
                        cuts.add(root)
            cuts = sorted(cuts)
            for start,end in zip(cuts,cuts[1:]):
                mid = (start+end)/2
                offer = c+d/mid
                mass = self.sale_mass(offer)
                if not mass:
                    continue
                if mass == 1:
                    # Bottom support bound: Q(price)=1.
                    # This case has d>0 and start>0 whenever the log is used.
                    base = c*(end-start)
                    ll,hh = log_interval(end/start)
                    lo,hi = base+d*ll,base+d*hh
                else:
                    receiver = next((aa,bb) for ll,hh,aa,bb in self.parts
                                    if bb and ll < mass < hh)
                    aa,bb = receiver
                    alpha = c-aa
                    if not alpha:
                        lo = hi = bb*(c*(end*end-start*start)/2+d*(end-start))/d
                    else:
                        rational = bb*c*(end-start)/alpha
                        factor = -bb*d*aa/(alpha*alpha)
                        ll,hh = log_interval((alpha*end+d)/(alpha*start+d))
                        lo = rational+min(factor*ll,factor*hh)
                        hi = rational+max(factor*ll,factor*hh)
                lower,upper = enclose(lower+2*lo,upper+2*hi)
        need(lower <= upper and lower >= 0, 'kernel enclosure')
        return lower,upper


def triangle(q):
    return Curve([(0,0),(q,1),(1,0)])


def auctions():
    """Sequential implementation; no threshold-pair implementation is reused."""
    grid = tuple(map(Q, range(6)))
    parameter_sets = [decimals('.414','.293','.293','.905','2.335'),
                      decimals('.780','.199','.021','.896','2.47'),
                      decimals('.784809','.198256','.016935','.884695','2.468455')]
    for g,r in product(decimals('.913548','.913550'),
                       decimals('2.196981','2.196983')):
        parameter_sets.append((Q('.337646'),Q('.331177'),Q('.331177'),g,r))
    profiles = deviations = subsets = 0
    for a,b,c,g,r in parameter_sets:
        need(a+b+c == 1 and b >= c and 0 < g < 1 < g*r, 'lottery parameters')

        def spa(x,y):
            return (1,0,y,0) if x >= y else (0,1,0,x)

        def markup(x,y):
            if x >= r*y:
                return 1,0,r*y,0
            if y >= r*x:
                return 0,1,0,r*x
            return 0,0,0,0

        def favorite(x,y):
            if x >= g*y:
                return 1,0,g*y,0
            if y >= r*x:
                return 0,1,0,r*x
            return 0,0,0,0

        def other_favorite(x,y):
            Y,X,Qp,P = favorite(y,x)
            return X,Y,P,Qp

        rules = [spa,markup,favorite,other_favorite]
        for rule in rules:
            for x,y in product(grid,repeat=2):
                X,Y,P,S = rule(x,y)
                need(X+Y <= 1 and 0 <= P <= x*X and 0 <= S <= y*Y,
                     'feasibility / IR')
                need(rule(2*x,2*y) == (X,Y,2*P,2*S), 'homogeneity')
                profiles += 1
                for z in grid:
                    xx,_,pp,_ = rule(z,y)
                    _,yy,_,ss = rule(x,z)
                    need(x*X-P >= x*xx-pp and y*Y-S >= y*yy-ss, 'DSIC')
                    deviations += 2
        for mask in range(1,64):
            support = [v for j,v in enumerate(grid) if mask & (1 << j)]
            direct = kernel = Q(0)
            for x,y in product(support,repeat=2):
                direct += sum(w*(rule(x,y)[2]+rule(x,y)[3]) for w,rule in
                              zip((a,b-c,c,c),rules))
                kernel += a*min(x,y)+2*b*r*y*(x >= r*y)+2*c*g*y*(x >= g*y)
            need(direct == kernel, 'iid payment identity')
            if len(support) == 1:
                need(direct >= Q('.53045')*support[0] or a != Q('.414'),
                     'point mass guarantee')
            subsets += 1
    print('Auction checks:',profiles,'profiles,',deviations,'deviations,',subsets,'iid subset laws',flush=True)


def polygon_tests():
    g,r,w,eps = decimals('.913549','2.196982','.331177','.000001')
    count = 0
    for dimension in range(1,5):
        for bits in product((0,1),repeat=2*dimension-1):
            knots = [Q(3+bits[j],32*4**j) for j in range(dimension)]
            weights = [Q(2+bits[dimension+j-1],2*4**(j+1))
                       for j in range(1,dimension)]
            weights.insert(0,1-sum(weights))
            need(min(weights)>0 and sum(weights)==1, 'triangle weights')
            points = sorted({Q(0),Q(1),*knots})
            law = Curve([(u,sum(weight*min(u/q,(1-u)/(1-q))
                                for weight,q in zip(weights,knots))) for u in points])
            benchmark = law.benchmark()[1]
            revenue = (1-2*(w+eps))*law.area_revenue()
            for t in (g,r):
                revenue += (w-eps)*(t-eps)/(t+eps)*law.kernel(t+eps)[0]
            need(revenue > Q('.532137')*benchmark, 'candidate polygon search')
            count += 1
    need(count == 170, 'search coverage')
    g,r = decimals('.905','2.335')
    for q in decimals('.1','.3','.7'):
        upper = [(0,0),(q/4,Q('.3')),(q,1)]
        bottom = Curve(upper+[(1,0)])
        for endpoint in decimals('0','.2'):
            law = Curve(upper+[((1+q)/2,Q('.7')),(1,endpoint)])
            excess = law.area_revenue()-bottom.area_revenue()
            need(0 < excess <= 1-q and law.benchmark() == bottom.benchmark(), 'bottom replacement benchmark')
            need(law.kernel(g)[0] >= bottom.kernel(g)[1]+g*excess, 'discount excess')
            need(law.kernel(r)[0] >= bottom.kernel(r)[1]-2*r*q/(1+(r-1)*q)*excess, 'markup excess')
    witness = triangle(Q('.092065'))
    opt = witness.benchmark()[1]
    old = Q('.784809')+Q('.198256')*witness.kernel(Q('2.468455'))[1]+Q('.016935')*witness.kernel(Q('.884695'))[1]
    previous = Q('.780')+Q('.199')*witness.kernel(Q('2.47'))[1]+Q('.021')*witness.kernel(Q('.896'))[1]
    need(old < Q('.52484')*opt and previous < Q('.526')*opt, 'strict improvement comparisons')
    print('Polygon checks: 170 search laws, 6 bottom replacements, both strict comparisons.',flush=True)


def historical_certificate():
    """Also check the retained .52489 scalar certificate mentioned in NOTES.

    The tail credit is c*s²/q and the area credit is at least
    (a-L)*s*(1-g)/g. Completing the square leaves -penalty*q.
    """
    a,b,c,g,r,L = decimals('.780','.199','.021','.896','2.47','.52489')
    need(a >= 2*b and b >= c > 0 and a > L, 'historical signs')
    linear_loss = 2*c-(a-L)*(1-g)/g
    need(linear_loss > 0, 'historical tail minimization')
    penalty = linear_loss**2/(4*c)
    polynomial = [Q(0)]+[2*((j+1)*b*(r-1)**j/r**(j+1)+c*g*(1-g)**j)/(j+2)
                              for j in range(33)]
    for index in range(1000):
        left,right = Q(index,1000),Q(index+1,1000)
        middle = (left+right)/2
        z = 1-middle
        value = derivative = Q(0)
        for coefficient in reversed(polynomial):
            derivative = derivative*z+value
            value = value*z+coefficient
        for q in (left,right):
            tangent = value-derivative*(q-middle)
            top_discount = 2*g*q/(g+(1-g)*q)
            need(a+c*top_discount+tangent-penalty*q > L*(2-q),
                 'historical tangent certificate')
    print('Historical .52489 certificate: all 1000 rational intervals pass.',flush=True)


def floor_scaled(value):
    return (value*10**8).__floor__()


def certify(parameters, domains, nv, ns):
    """Recompute the complete covering in PROOF.md (7), not a mesh sample.

    q-independent chord bounds are stored separately from q-dependent Jensen
    bounds. Every operation producing a lower bound is rational or floor.
    """
    A,B,g,r,L = parameters
    need(A > 0 and B > 0 and A < L < A+B*g and 0 < g < 1 < g*r,
         'certificate signs')
    boundaries = [Q(1)]
    for end,count in ((1/g,32),(1/g**2,64),(r,144),(Q(4),32)):
        begin = boundaries[-1]
        need(end > begin, 'ordered value bands')
        boundaries += [begin+(end-begin)*Q(j,count) for j in range(1,count+1)]
    bands = list(zip(boundaries,boundaries[1:]+[None]))
    # Reconstruct the integrated baseline coefficients from their moments.
    coefficients = []
    for j in range(33):
        moment = Q(1,j+2)
        coefficients.append(2*B*moment*((j+1)*(r-1)**j/r**(j+1)+g*(1-g)**j))

    @lru_cache(None)
    def q_bounds(a,b):
        midpoint = (a+b)/2
        power = 1-midpoint
        value = sum(c*power**(j+1) for j,c in enumerate(coefficients))
        derivative = -sum((j+1)*c*power**j for j,c in enumerate(coefficients))
        C = min(A+value+derivative*(x-midpoint)-L*(2-x) for x in (a,b))
        C -= (1-a)*max(Q(0),2*B*r*b/(1+(r-1)*b)-A-B*g)
        payments = []
        H = 1-b+r*b
        for d,e in bands:
            t = min(d,r)
            J = t*(1-b)+r*b
            # Midpoint rule applied to the convex bottom inverse demand.
            length = r*(1-b)*(t-1)/(H*J)
            midpoint_price = 1+(t-1)*H/(H+J)
            gain = length*midpoint_price
            discount = g*d/(b+(1-b)*g*d) if e is not None and e <= 1/g else 0
            payments.append(floor_scaled(B*(gain+discount)))
        return C,payments

    # All geometry here is independent of q and is built once per s cell.
    static = []
    for i in range(nv):
        l,h = Q(i,nv),Q(i+1,nv)
        cells = []
        for index,(d,e) in enumerate(bands):
            if l*d > 1:
                continue
            if e is None:
                area = (A-L+B*g)*l*d+(L-A)*l
                mass = None
            else:
                area = (A-L)*min(h*(e-1),1-l)
                mass = l*(e-1)/((g*e-1)*(1-l)+(e-1)*l) if d >= 1/g else None
            cells.append((index,area,mass))
        static.append(cells)

    accepted = visited = maximum_depth = 0
    worst = None
    for si in range(ns):
        s0,s1 = Q(si,ns),Q(si+1,ns)
        if s0 > g:
            continue
        rows = []
        for i,cells in enumerate(static):
            l,h = Q(i,nv),Q(i+1,nv)
            row = []
            for index,area,mass in cells:
                d,e = bands[index]
                if e is not None and e <= 1/g:
                    if h < s0 or e < 1+(1/g-1)*s0*(1-h)/(h*(1-s0)):
                        continue
                    cost = area
                else:
                    if l > s1:
                        continue
                    cost = area
                    if e is not None:
                        if e <= 1/g**2:
                            alternate = s0*(1/g-1)/((1-s0)*(g*e-1)+(1/g-1)*s0)
                        elif l == 0:
                            alternate = Q(0)
                        else:
                            f = (g*e-1/g)/(e-1/g)
                            alternate = 1/((1-f)/max(s0,l)+f/l)
                        cost += B*g*d*max(mass,alternate)
                row.append((index,floor_scaled(cost)))
            need(row, 'uncovered quantile cell')
            rows.append(row)
        pending = [(lo,hi,0) for lo,hi in domains]
        lengths = Q(0)
        while pending:
            lo,hi,depth = pending.pop()
            visited += 1
            maximum_depth = max(maximum_depth,depth)
            C,gains = q_bounds(lo,hi)
            Z = sum(min(cost+gains[j] for j,cost in row) for row in rows)
            margin = C+2*min(lo*Z,hi*Z)/(10**8*nv)
            if margin > 0:
                accepted += 1
                lengths += hi-lo
                worst = margin if worst is None else min(worst,margin)
            else:
                need(depth < 18, f'certificate failed: q={lo,hi}, s={s0,s1}')
                mid = (lo+hi)/2
                pending.extend(((lo,mid,depth+1),(mid,hi,depth+1)))
        need(lengths == sum(hi-lo for lo,hi in domains), 'q coverage measure')
    print('Certificate',str(L),':',accepted,'accepted intervals;',visited,
          'visited; depth',maximum_depth,'; minimum margin > 0:',worst > 0,flush=True)


def box_checks():
    A,B,g,r,L = decimals('.33764','.33117','.913550','2.196983','.532137')
    wlo,whi = decimals('.331176','.331178')
    eps = Q('.000001')
    need(A <= 1-2*whi, 'box SPA coefficient')
    for t in (g,r):
        need(B <= wlo*(t-2*eps)/t, 'box threshold coefficient')
    q = Q('.26')
    need(A+B*(g-2*eps) >= 2*whi*r*q/(1+(r-1)*q), 'box chord reduction')
    # The paper prints H-4 to more digits than the introductory abbreviation.
    need(Q('.532137') > Q('.53213641'), 'target versus reported root value')
    return (A,B,g,r,L)


def main():
    auctions()
    polygon_tests()
    historical_certificate()
    first = decimals('.414','.293','.905','2.335','.53045')
    need(first[0]+2*first[1] == 1, 'new lottery total probability')
    certify(first,[(Q(0),Q(1))],384,96)
    certify(box_checks(),[(Q(0),Q('.04')),(Q('.26'),Q(1))],192,48)
    print('PASS: every current finite claim checked. This is a partial lower bound and conditional-box reduction, not a solution of the exact-value conjecture.',flush=True)


if __name__ == '__main__':
    main()
