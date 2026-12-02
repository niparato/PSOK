"""Exact finite checks for PROOF.md. Variables in a monomial are sorted indices."""
from fractions import Fraction as Q
from itertools import product
from math import comb
from cyclic import check_cyclic, rank as integer_rank
from seven import check_seven
from eight import eight_checks
from marked import marked_checks, cubic_checks


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def reduce_matrix(rows, cols):
    """Gauss-Jordan reduction, pivoting only in the first cols columns."""
    a = [list(map(Q, row)) for row in rows]
    rank = 0
    for j in range(cols):
        pivot = next((i for i in range(rank, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[pivot], a[rank] = a[rank], a[pivot]
        a[rank] = [x / a[rank][j] for x in a[rank]]
        for i in range(len(a)):
            if i != rank and a[i][j]:
                a[i] = [x - a[i][j]*y for x, y in zip(a[i], a[rank])]
        rank += 1
    return rank, a


def check_algebras(d):
    n = d + 2
    count = 0
    for rel in product((-1, 0, 1), repeat=n):
        # In the power basis, u^n = sum rel[i]*u^i. Compute theta(u^k)
        # by actual multiplication and reduction, theta = top coefficient.
        v = [1] + [0]*(n-1)
        moments = []
        for _ in range(2*d + 1):
            moments.append(v[-1])
            v = [x + v[-1]*c for x, c in zip([0] + v[:-1], rel)]
        require(moments[:n] == [0]*(n-1) + [1], 'lower moments')
        # Columns in decreasing degree: the pairing must be unit lower triangular.
        for i in range(d):
            row = [moments[i+r] for r in range(d+1, 1, -1)]
            require(row[i:] == [1] + [0]*(d-1-i), 'transverse pairing')
        count += 1
    return count


def check_powers(d):
    n = d + 2
    w = [(-1)**j * comb(d+1, j) for j in range(n)]
    for i in range(d+1):
        require(sum(w[j]*comb(d, i)*j**i for j in range(n)) == 0,
                'constant term of numerator')
    # Simultaneously express all binary basis monomials in the first d powers.
    mat = [[comb(d-1, i)*j**i for j in range(d)] +
           [int(i == j) for j in range(d)] for i in range(d)]
    rank, a = reduce_matrix(mat, d)
    require(rank == d, 'binary Vandermonde rank')
    inverse = [row[d:] for row in a]

    def certify(p):
        # coefficients of t in each argument of (...)^d
        delta = [[Q(0)]*n for _ in range(n)]
        for mon, coeff in p.items():
            var = mon[-1]  # all preceding indices are binary
            i = mon[:-1].count(1)
            for j in range(d):
                delta[j][var] += coeff * inverse[j][i] / (d*w[j])
        # Expand the linear term independently in the original variables.
        got = {}
        for j, moves in enumerate(delta):
            for var, move in enumerate(moves):
                if move:
                    for i in range(d):
                        mon = tuple(sorted((0,)*(d-1-i) + (1,)*i + (var,)))
                        got[mon] = got.get(mon, 0) + w[j]*d*move*comb(d-1, i)*j**i
        require({m:c for m,c in got.items() if c} == p, 'linear term of numerator')

    mons = [(0,)*(d-i) + (1,)*i for i in range(d+1)]
    mons += [(0,)*(d-1-i) + (1,)*i + (v,) for v in range(2, n) for i in range(d)]
    for m in mons:
        certify({m: 1})
    p = {(0,)*(d-1-i) + (1,)*i + (2+i,): 1 for i in range(d)}
    certify(p)
    # First derivatives = flattening up to nonzero multinomial scalings.
    derivs = []
    for var in range(n):
        derivative = {}
        for mon, c in p.items():
            if var in mon:
                j = mon.index(var)
                key = mon[:j] + mon[j+1:]
                derivative[key] = derivative.get(key, 0) + c*mon.count(var)
        derivs.append(derivative)
    keys = sorted(set().union(*derivs))
    rank, _ = reduce_matrix([[row.get(key, 0) for key in keys] for row in derivs], len(keys))
    require(rank == n, 'concise example flattening rank')
    return len(mons), rank


def check_extra(d):
    n = d+3
    require([m for m in range(2,n+1) if n-1 >= m+d-1] == [2,3], 'growth count')
    for m in (d+1,d+2):
        # All ternary-coefficient monic relations, including the zero tail;
        # if theta first sees u^(d+1), vary its value on u^(d+2) as well.
        for rel in product((-1,0,1), repeat=n):
            for tail in ((-1,0,1) if m==d+1 else (0,)):
                moments = [int(i==m) + tail*int(i>m) for i in range(n)]
                for i in range(m+d-n):
                    moments.append(sum(a*b for a,b in zip(rel,moments[i:])))
                matrix = [[moments[i+r] for r in range(m,m-d,-1)] for i in range(d)]
                require(integer_rank(matrix)==d, 'transverse rank with extra variable')
                for i in range(d):
                    require(matrix[i][i:] ==
                            [1]+[0]*(d-i-1), 'first-moment anti-diagonal')
    # Three-dimensional W: u^l = c^l, l=d+2, uv=cv, v^2=jv.
    # Inspect table associativity, graded growth, the theta-radical and pairing.
    l = d+2
    for c,j in product((-1,0,1), repeat=2):
        def mul(a,b):  # scalar times one basis vector, v has index l
            if a==b==l: return j,l
            if l in (a,b): return c**min(a,b),l
            q,r=divmod(a+b,l)
            return c**(q*l),r
        for a,b,e in product(range(n),repeat=3):
            x,i=mul(a,b); y,h=mul(i,e)
            z,k=mul(b,e); w,o=mul(a,k)
            require(x*y==z*w and (not x*y or h==o),'extra ideal associativity')
        ws={0}
        for s in range(1,d+2):
            ws={k for a in ws for b in (0,1,l) for f,k in [mul(a,b)] if f}
            require(ws==set(range(s+1))|{l},'three-generator growth')
        require(all(mul(l,a)[1]==l for a in range(n)), 'invisible ideal')
        for i in range(d):
            require([mul(i,r)==(1,d+1) for r in range(d+1-i,1,-1)] ==
                    [True]+[False]*(d-i-1),'pairing with extra ideal')

    def derivative(poly,i):
        return {mon[:mon.index(i)]+mon[mon.index(i)+1:]:a*mon.count(i)
                for mon,a in poly.items() if i in mon and a}

    def dimension(polys):
        keys=sorted(set().union(*polys))
        return reduce_matrix([[p.get(k,0) for k in keys] for p in polys],len(keys))[0]

    # X,Y,T indexed 0,1,2. Integrate (aX+bY+eT)^(d-2) twice.
    for a,b,e in product((-1,0,1),repeat=3):
        p={(0,)*(d-1-i)+(1,)*i+(3+i,):1 for i in range(d)}
        for t in range(d-1):
            for y in range(d-1-t):
                x=d-2-t-y
                mon=(0,)*x+(1,)*y+(2,)*(t+2)
                coeff=comb(d-2,t)*comb(x+y,y)*a**x*b**y*e**t
                if not coeff: continue
                p[mon]=Q(coeff,(t+2)*(t+1))
                # Power after subtraction of constant and linear T terms and
                # division by d(d-1)e^2, continued polynomially to e=0.
                numerator=comb(d,t+2)*comb(x+y,y)*a**x*b**y*e**t
                require(Q(numerator,d*(d-1))==p[mon],'twice integrated power')
                if not e:
                    require(t==0 and p[mon]==Q(comb(d-2,y)*a**x*b**y,2),
                            'binary power limit')
        di=[derivative(p,i) for i in range(n)]
        sec=[[derivative(row,j) for j in range(n)] for row in di]
        require(dimension(di[3:])==d,'binary basis')
        binary=[s for row in sec[3:] for s in row[:2]]
        xy=[sec[0][0],sec[0][1],sec[1][1]]
        require(dimension(binary)==d-1 and dimension(binary+xy)==d+2,
                'second derivative count')
        require(dimension([s for row in sec for s in row])==d+2+int(bool(a or b or e)),
                'two-slot rank on integrated-power examples')
        require(dimension(di)==d+2+int(bool(a or b or e)), 'concise integrated examples')
        require(dimension([derivative(sec[2][2],i) for i in range(3)])<=1,
                'rank-one gradient')


if __name__ == '__main__':
    eight_checks()
    check_seven()
    cubic_checks()
    check_cyclic()
    for d in range(3, 7):
        allowed = [(n,m) for n in range(2, d+3) for m in range(2, n+1)
                   if n-1 >= m+d-1]
        require(allowed == [(d+2, 2)], 'exceptional dimension count')
        algs = check_algebras(d)
        mons, rank = check_powers(d)
        check_extra(d)
        marked_checks(d)
        print(f'd={d}: {algs} monic relations, {mons} basis monomials, '
              f'concise example has both border ranks {rank}; d+3 pairings and forms passed')
    print('All exact checks passed.')
