"""Independent exact checks of the claim, using the definitions in paper.txt.

No solver-checker imports, numerical libraries, random sampling, or floating point.
Finite tests supplement, and cannot certify, the general analytic proof.
"""
from fractions import Fraction as F
from itertools import product
from math import isqrt


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def dot(x, y):
    return sum((a*b for a, b in zip(x, y)), F(0))


def norm2(x):
    return dot(x, x)


def sub(x, y):
    return tuple(a-b for a, b in zip(x, y))


def solve(a, b):
    rows = [list(row) + [v] for row, v in zip(a, b)]
    n = len(b)
    for j in range(n):
        pivot = next(i for i in range(j, n) if rows[i][j])
        rows[j], rows[pivot] = rows[pivot], rows[j]
        scale = rows[j][j]
        rows[j] = [v/scale for v in rows[j]]
        for i in range(n):
            if i != j:
                scale = rows[i][j]
                rows[i] = [v-scale*w for v, w in zip(rows[i], rows[j])]
    return tuple(row[-1] for row in rows)


def paper_constants(lam):
    # Lemma 4.7 as stated in the main text, not the inconsistent appendix shorthand.
    u = 2560*(2+lam)**2
    v = 4*(2+lam)**2 + 4*(3+lam)**2 + 2*(2+lam)**2
    return u/2 + 3 + u*v, 10*(3+lam)**2


def arithmetic():
    low, _ = paper_constants(F(0))
    high, prime = paper_constants(F(1))
    # These polynomials have nonnegative coefficients, so endpoints suffice.
    require(low >= 1024 and high+prime+10 <= 3000000, 'paper constants')
    require(F(4, 3)/(1-F(4, 3)/2) == 4, 'weighted block sum')
    require(1/(1-F(1, 2)) == 2, 'unweighted block sum')
    require(2*56*4+16 == 464 and 2*464*4 == 3712, 'recursion constants')
    require(2*4 == 8 and 2*4*7 == 56 and 4**2 == 16, 'drift constants')
    require(F(18, 464) < F(1, 4) and F(192, 464) < 1, 'stability constants')
    require(F(96, 464) < 1 and 928 <= 1024, 'induction and horizon constants')
    require(F(2, 1024) <= F(1, 4) and 2*3000000 == 6000000, 'horizon arithmetic')
    require(F(1, 2)*(1-F(1, 3)) >= F(1, 4), 'schedule sum constant')
    return low, high, prime


def make_case(name, p, mu, features, rewards, gamma, m, rho):
    p = tuple(tuple(map(F, row)) for row in p)
    mu, rewards = tuple(map(F, mu)), tuple(map(F, rewards))
    features = tuple(tuple(map(F, row)) for row in features)
    n, d = len(p), len(features[0])
    require(all(sum(row) == 1 and min(row) > 0 for row in p), name+' positive kernel')
    require(sum(mu) == 1 and min(mu) > 0, name+' stationary probability')
    require(all(sum(mu[s]*p[s][z] for s in range(n)) == mu[z]
                for z in range(n)), name+' stationarity')
    require(all(norm2(v) <= 1 for v in features), name+' feature normalization')
    require(all(0 <= r <= 1 for r in rewards), name+' reward normalization')
    # All entries of P are positive: irreducibility and aperiodicity are immediate.
    gram = [[sum(mu[s]*features[s][i]*features[s][j] for s in range(n))
             for j in range(d)] for i in range(d)]
    require(gram[0][0] > 0 and (d == 1 or
            gram[0][0]*gram[1][1] > gram[0][1]**2), name+' full column rank')
    matrices = [[tuple(tuple(features[s][i]*(features[s][j]-gamma*features[z][j])
                            for j in range(d)) for i in range(d))
                 for z in range(n)] for s in range(n)]
    a = tuple(tuple(sum(mu[s]*p[s][z]*matrices[s][z][i][j]
                        for s in range(n) for z in range(n))
                    for j in range(d)) for i in range(d))
    b = tuple(sum(mu[s]*rewards[s]*features[s][i] for s in range(n)) for i in range(d))
    for i in range(d):
        for j in range(d):
            differences = sum(mu[s]*p[s][z]*(features[s][i]-features[z][i])
                              *(features[s][j]-features[z][j])
                              for s in range(n) for z in range(n))
            require((a[i][j]+a[j][i])/2 == (1-gamma)*gram[i][j]+gamma*differences/2,
                    name+' stationary quadratic-form identity')
    for s in range(n):
        for z in range(n):
            require(sum(v*v for row in matrices[s][z] for v in row) <= 4,
                    name+' transition operator norm bound via Frobenius norm')
    # Our 2D examples have equal diagonal entries in the symmetric part.
    if d == 1:
        k = a[0][0]
    else:
        require(a[0][0] == a[1][1], name+' exact eigenvalue formula applicability')
        k = a[0][0]-abs((a[0][1]+a[1][0])/2)
    require(0 < k <= 2, name+' positive stationary drift and norm bound')
    star = solve(a, b)
    q = 0
    while m*rho**q > F(1, 4):
        q += 1
    q = max(1, q)
    # Verify the certificate, pair-kernel TV identity, and block bound by matrix powers.
    for start in range(n):
        law = tuple(F(s == start) for s in range(n))
        for j in range(6*q+3):
            tv = sum(abs(law[s]-mu[s]) for s in range(n))/2
            pair_tv = sum(abs((law[s]-mu[s])*p[s][z])
                          for s in range(n) for z in range(n))/2
            require(tv == pair_tv and tv <= m*rho**j and
                    tv <= F(1, 2)**(j//q), name+' mixing and pair law')
            law = tuple(sum(law[s]*p[s][z] for s in range(n)) for z in range(n))
    # For 2-state chains the nonstationary eigenvalue is +/-rho. For the 3-state
    # examples P=rho*C+(1-rho)*U, C is a cycle and U has uniform rows. Thus
    # the certificates just checked on powers also hold at every integer time.
    return dict(name=name, p=p, mu=mu, phi=features, r=rewards, gamma=gamma,
                mat=matrices, a=a, b=b, k=k, star=star, q=q, d=d, n=n)


def roots(c, lam):
    d = c['d']
    a = [[c['a'][i][j] + (lam if i == j else 0) for j in range(d)] for i in range(d)]
    theta = solve(a, c['b'])
    K = c['k']+lam
    # Do not replace the exact minimum eigenvalue k by a lower bound.
    w1 = tuple(F(-1) for _ in range(d))
    e1 = sub(w1, theta)
    require(norm2(sub(theta, c['star'])) <= lam**2*norm2(c['star'])/K**2,
            c['name']+' root displacement')
    require(norm2(theta) <= 4*norm2(c['star']), c['name']+' root size')
    # Use a LOWER rational enclosure of the paper's R. Every tested RHS is
    # increasing in R, so passing with this smaller value certifies the actual R.
    square = norm2(theta)
    scale = 1 << 64
    root = F(isqrt((square.numerator*scale**2)//square.denominator), scale)
    require(root**2 <= square < (root+F(1, scale))**2, 'Euclidean norm enclosure')
    Z = 1+3*root
    R = max(Z**2, norm2(e1))
    return theta, K, w1, e1, Z, R


def direction(c, s, z, w, lam):
    return tuple(c['r'][s]*c['phi'][s][i]
                 - dot(c['mat'][s][z][i], w)-lam*w[i] for i in range(c['d']))


def centered(c, s, z, e, theta, lam):
    actual = dot(e, direction(c, s, z, tuple(x+y for x, y in zip(theta, e)), lam))
    stationary = -dot(e, tuple(dot(row, e)+lam*e[i] for i, row in enumerate(c['a'])))
    return actual-stationary


def brute_increments(c, start):
    lam, eta0, ratio = F(1, 3), F(1, 65536), F(31, 32)
    theta, K, _, e1, Z, R = roots(c, lam)
    B, q = 4*R, c['q']
    require(464*q*eta0 <= K and ratio**(-q) <= F(4, 3), 'rational-step conditions')
    ds = lambda j: F(1, 2)**(j//q)
    paths = [(start, (e1,), F(1))]
    transient = F(0)
    depth = 7 if c['n'] == 2 else 5
    for t in range(1, depth+1):
        step = eta0*ratio**t
        nxt, parts = [], [F(0) for _ in range(t)]
        x, xx, fq, noise, drift = (F(0) for _ in range(5))
        for s, history, mass in paths:
            e = history[-1]
            x += mass*norm2(e)
            w = tuple(v+u for v, u in zip(e, theta))
            for z in range(c['n']):
                weight = mass*c['p'][s][z]
                f = direction(c, s, z, w, lam)
                enew = tuple(v+step*u for v, u in zip(e, f))
                nxt.append((z, history+(enew,), weight))
                xx += weight*norm2(enew)
                fq += weight*norm2(f)
                drift -= weight*dot(e, tuple(dot(row, e)+lam*e[i]
                                            for i, row in enumerate(c['a'])))
                previous = F(0)
                for i, argument in enumerate(history):
                    current = centered(c, s, z, argument, theta, lam)
                    parts[i] += weight*(current-previous)
                    previous = current
                noise += weight*previous
        require(sum(mass for _, _, mass in nxt) == 1, 'trajectory mass')
        require(sum(parts) == noise, 'centered telescoping equality')
        require(abs(parts[0]) <= 8*R*ds(t-1), 'initial centered term')
        convolution = F(0)
        for i in range(1, t):
            v = eta0*ratio**i*ds(t-i-1)
            require(abs(parts[i]) <= 56*B*v, 'individual centered increment')
            convolution += v
        require(convolution <= 4*q*step, 'weighted mixing convolution')
        require(abs(noise) <= 8*R*ds(t-1)+56*B*convolution, 'total centered drift')
        require(fq <= 16*B and drift <= -K*x, 'second moment and mean drift')
        require(xx == x+2*step*(drift+noise)+step**2*fq, 'exact squared recursion')
        require(xx <= (1-2*K*step)*x+464*q*B*step**2+16*R*step*ds(t-1), '(3)')
        transient += 16*R*step*ds(t-1)
        require(xx <= B/2+transient <= B, 'moment induction')
        paths = nxt
    return len(paths)


# Small rational interval operations, implemented here rather than using a numerical package.
def add(x, y):
    return x[0]+y[0], x[1]+y[1]


def mul(x, y):
    values = [a*b for a in x for b in y]
    return min(values), max(values)


def point(x):
    return x, x


def dyadic_enclosure(lo, hi, bits=64):
    scale = 1 << bits
    return F((lo.numerator*scale)//lo.denominator, scale), F(-((-hi.numerator*scale)//hi.denominator), scale)


def log_interval(integer):
    # log(x)=2 sum z^(2j+1)/(2j+1), z=(x-1)/(x+1).
    # Range reduction keeps z<=1/3; bound all remaining denominators below.
    def series(x):
        z = (x-1)/(x+1)
        count = 24
        lo = 2*sum((z**(2*j+1)/F(2*j+1) for j in range(count)), F(0))
        tail = 2*z**(2*count+1)/(F(2*count+1)*(1-z*z))
        return lo, lo+tail
    exponent = integer.bit_length()-1
    a, b = series(F(2)), series(F(integer, 1 << exponent))
    return dyadic_enclosure(exponent*a[0]+b[0], exponent*a[1]+b[1])


def alpha_interval(T):
    scale = 1 << 48
    left, right = 0, scale
    while right-left > 1:
        middle = (left+right)//2
        if T*middle**T <= scale**T:
            left = middle
        else:
            right = middle
    require(T*left**T <= scale**T <= T*right**T, 'geometric root enclosure')
    return F(left, scale), F(right, scale)


def exp_negative_interval(lo, hi):
    # Alternating Taylor bounds for exp(-x), 0<=x<=1. Decreasing term sizes
    # make the odd partial sum a lower bound and the even sum an upper bound.
    require(0 <= lo <= hi <= 1, 'exponential series domain')
    def partial(x, degree):
        term, total = F(1), F(1)
        for j in range(1, degree+1):
            term = -term*x/j
            total += term
        return total
    return partial(hi, 9), partial(lo, 8)


def actual_schedule(c, start):
    T, lam = 9, F(1, 3)
    theta, K, w1, _, _, R = roots(c, lam)
    B, q = 4*R, c['q']
    loglo, loghi = log_interval(T)
    alo, ahi = alpha_interval(T)
    C, Cp = paper_constants(lam)
    elo, ehi = dyadic_enclosure(lam/(C*loghi**2+Cp+8+2*lam**2),
                              lam/(C*loglo**2+Cp+8+2*lam**2), 80)
    require(q*loghi/T <= F(1, 4) and 464*q*ehi <= K, 'actual schedule (1)')
    require(alo >= F(1, 2) and 1-alo <= loglo/T, 'alpha inequalities')
    steps = [dyadic_enclosure(elo*alo**t, ehi*ahi**t, 80) for t in range(1, T+1)]
    require(sum(s[0] for s in steps) >= ehi*T/(4*loglo), 'schedule sum lower bound')
    noise_upper, suffix_lo, suffix_hi = F(0), F(0), F(0)
    product_upper, initial_upper = F(1), F(0)
    for t in range(T-1, -1, -1):
        eta = steps[t]
        attenuation_upper = exp_negative_interval(2*K*suffix_lo, 2*K*suffix_hi)[1]
        noise_upper += eta[1]**2*attenuation_upper
        initial_upper += 16*eta[1]*F(1, 2)**(t//q)*product_upper
        product_upper *= 1-2*K*eta[0]
        suffix_lo += eta[0]
        suffix_hi += eta[1]
    initial_upper += product_upper
    require(noise_upper <= 4*loglo**2/(K**2*T), 'weighted noise schedule sum (74)')
    require(initial_upper <= 2*exp_negative_interval(2*K*suffix_lo, 2*K*suffix_hi)[0],
            'unrolled initialization and transient bound (68)')
    paths = [(start, tuple(point(v) for v in w1), F(1))]
    for eta in steps:
        nxt = []
        for s, w, mass in paths:
            for z in range(c['n']):
                # Build (I-eta*(D+lambda I))*w + eta*r*phi using interval arithmetic.
                out = []
                for i in range(c['d']):
                    v = mul(eta, point(c['r'][s]*c['phi'][s][i]))
                    for j in range(c['d']):
                        coefficient = add(point(F(i == j)),
                                          mul(eta, point(-c['mat'][s][z][i][j]-(lam if i == j else 0))))
                        v = add(v, mul(coefficient, w[j]))
                    out.append(v)
                nxt.append((z, tuple(out), mass*c['p'][s][z]))
        paths = nxt
        moment_upper = sum(mass*sum(max((v[0]-u)**2, (v[1]-u)**2)
                                   for v, u in zip(w, theta)) for _, w, mass in paths)
        require(moment_upper <= B, 'actual schedule moment enclosure')
    require(sum(mass for _, _, mass in paths) == 1, 'actual trajectory mass')
    error_upper = sum(mass*sum(max((v[0]-u)**2, (v[1]-u)**2)
                              for v, u in zip(w, c['star'])) for _, w, mass in paths)
    # exp(-z)>=1-z gives a rigorous lower bound on the claimed RHS, not an
    # approximation to it. Our lower enclosure of R makes this a LOWER bound.
    bias_lower = 4*R*(1-K*ehi*T/(2*loglo))
    rhs_lower = bias_lower+(3712*q*B*loglo**2+2*norm2(c['star']))/(K**2*T)
    require(bias_lower > 0 and error_upper <= rhs_lower, 'last-iterate bound (2)')
    return len(paths)


def cases():
    # Includes every scalar feature/discount/mixing combination mentioned in NOTES,
    # plus nonuniform stationary laws and genuinely vector, nonsymmetric drifts.
    for rho, gamma, feature in product((F(1, 2), F(3, 4)), (F(1, 2), F(1)), (F(-1, 2), F(1, 2))):
        stay = (1+rho)/2
        yield make_case(f'symmetric-{rho}-{gamma}-{feature}',
                        ((stay, 1-stay), (1-stay, stay)), (F(1, 2), F(1, 2)),
                        ((1,), (feature,)), (0, 1), gamma, F(1, 2), rho)
    for a, b in ((F(1, 4), F(1, 2)), (F(1, 16), F(1, 8))):
        yield make_case(f'asymmetric-{a}', ((1-a, a), (b, 1-b)),
                        (b/(a+b), a/(a+b)), ((F(-1, 3),), (F(2, 3),)),
                        (F(1, 3), 1), F(3, 4), max(a, b)/(a+b), 1-a-b)
    yield make_case('two-dimensional-reversible', ((F(3, 4), F(1, 4)), (F(1, 4), F(3, 4))),
                    (F(1, 2), F(1, 2)), ((1, 0), (0, 1)), (0, 1), F(1, 2), F(1, 2), F(1, 2))
    for h in (F(1, 4), F(3, 4)):
        p = [[(1-h)/3+(h if z == (s+1) % 3 else 0) for z in range(3)] for s in range(3)]
        yield make_case(f'three-state-nonreversible-{h}', p, (F(1, 3),)*3,
                        ((1, 0), (0, 1), (0, 0)), (0, F(1, 2), 1), F(1, 2), F(2, 3), h)


def main():
    constants = arithmetic()
    # Paper's gamma=1 endpoint: full rank alone does NOT imply a target exists.
    # A one-state chain with feature=reward=1 has mean update identically 1.
    require(F(1)*(F(1)-F(1)*F(1)) == 0 and F(1)*F(1) != 0,
            'undefined-target endpoint acknowledged in PROOF line 28')
    increment_paths = schedule_paths = starts = count = 0
    for c in cases():
        count += 1
        for start in range(c['n']):
            starts += 1
            increment_paths += brute_increments(c, start)
            if c['q'] == 1:
                schedule_paths += actual_schedule(c, start)
    print('PASS: exact constants C(0)=%s, C(1)=%s, Cprime(1)=%s.' % constants)
    print(f'PASS: {count} MDPs, {starts} deterministic initial states; '
          f'{increment_paths} terminal rational-step trajectories: mixing, roots, '
          'every centered increment, exact recursion, and moment induction.')
    print(f'PASS: {schedule_paths} terminal trajectories with rational enclosures of '
          'the actual T=9 paper schedule: moment bounds and last-iterate inequality (2).')
    print('PASS: gamma=1 undefined-target caveat reproduced; unique-root gamma=1 cases tested.')
    print('LIMIT: these finite tests do not prove the all-horizons/all-dimensions analytic claim; '
          'T=9 satisfies (1), not the original theorem\'s much larger horizon threshold.')


if __name__ == '__main__':
    main()
