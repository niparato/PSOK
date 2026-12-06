"""Exact finite checks for PROOF.md. Run without -O."""
from fractions import Fraction as F
from itertools import product


def constants(lam):
    c1 = 2560 * (2 + lam)**2
    c2 = 6 * (2 + lam)**2 + 4 * (3 + lam)**2
    return c1 / 2 + 3 + c1*c2, 10 * (3 + lam)**2


def check_constants():
    cmin, _ = constants(F(0))
    cmax, cpmax = constants(F(1))
    assert cmin >= 1024 and cmax + cpmax + 10 <= 3000000
    assert F(2, 1024) <= F(1, 4) and 464*2 == 928 <= 1024
    assert 2*3000000 == 6000000
    assert 1/(1-F(1, 4)) == F(4, 3)
    assert 1/(1-F(1, 2)) == 2 and F(4, 3)/(1-F(4, 3)/2) == 4
    assert (1+3)**2 == 16 and 2*(1+3) == 8
    assert 2*(1+3)*(1+3+3) == 56 and 2*56*4+16 == 464
    assert F(2*3**2, 464) == F(18, 464) < F(1, 4)
    assert 32*3 == 96 < 464 and 64*3 == 192 < 464
    assert 2*464*4 == 3712 and F(1, 2)*(1-F(1, 3)) >= F(1, 4)
    assert 1 + 1 + F(1, 2) > 2  # e > 2


def instance(rho, gamma, v1, w1):
    """Uniform stationary distribution, rewards (0,1); scalar feature."""
    stay = (1+rho)/2
    P = ((stay, 1-stay), (1-stay, stay))
    phi = (F(1), v1)
    c = (F(0), v1)
    D = [[phi[s]*(phi[s]-gamma*phi[z]) for z in range(2)] for s in range(2)]
    k = sum(P[s][z]*D[s][z]/2 for s, z in product(range(2), repeat=2))
    lam = F(1, 3)
    K = k+lam
    assert k > 0 and k >= (1-gamma)*sum(x*x for x in phi)/2
    star = sum(c)/(2*k)
    theta = sum(c)/(2*K)
    assert abs(theta-star) <= lam*abs(star)/K and abs(theta) <= 2*abs(star)
    Z = 1+3*abs(theta)
    R = max(Z**2, (w1-theta)**2)
    q = 1
    while rho**q / 2 > F(1, 4):
        q += 1
    # Verify the geometric mixing certificate by propagating both rows.
    for s in range(2):
        prob0 = F(s == 0)
        for j in range(10):
            assert abs(prob0-F(1, 2)) == rho**j/2 <= F(1, 2)**(j//q)
            prob0 = prob0*stay + (1-prob0)*(1-stay)
    return P, c, D, k, lam, K, star, theta, Z, R, q


def check_increments(rho, gamma, v1, s1):
    w1 = F(-1)
    P, c, D, _, lam, K, _, theta, Z, R, q = instance(rho, gamma, v1, w1)
    B = 4*R
    eta0, alpha = F(1, 16384), F(15, 16)
    assert 464*q*eta0 <= K and alpha**(-q) <= F(4, 3)
    paths = [(s1, (w1-theta,), F(1))]
    ds = lambda j: F(1, 2)**(j//q)
    transient = F(0)
    # Enumerate all prefixes; the argument history lets us measure each
    # signed telescoping summand against the *same* current transition.
    for t in range(1, 8):
        eta = eta0*alpha**t
        nxt = []
        pieces = [F(0)]*t
        x = xx = qmean = ff = F(0)
        for s, es, pr in paths:
            e = es[-1]
            x += pr*e*e
            for z in range(2):
                mass = pr*P[s][z]
                a = D[s][z]+lam
                h = c[s]-a*theta
                f = h-a*e
                assert abs(f) <= Z+3*abs(e)
                ee = e+eta*f
                nxt.append((z, es+(ee,), mass))
                xx += mass*ee**2
                ff += mass*f*f
                qmean += mass*(e*f+K*e*e)
                prev = F(0)
                for i, v in enumerate(es):
                    curr = v*(h+(K-a)*v)
                    pieces[i] += mass*(curr-prev)
                    prev = curr
        assert sum(path[2] for path in nxt) == 1
        assert sum(pieces) == qmean and abs(pieces[0]) <= 8*R*ds(t-1)
        conv = F(0)
        for i in range(1, t):
            term = eta0*alpha**i*ds(t-i-1)
            assert abs(pieces[i]) <= 56*B*term
            conv += term
        assert conv <= 4*q*eta and abs(qmean) <= 8*R*ds(t-1)+56*B*conv
        assert ff <= 16*B
        assert xx == (1-2*K*eta)*x+2*eta*qmean+eta**2*ff
        assert xx <= (1-2*K*eta)*x + 464*q*B*eta**2 + 16*R*eta*ds(t-1)
        transient += 16*R*eta*ds(t-1)
        assert xx <= B/2+transient <= B
        paths = nxt
    return len(paths)


def check_paper_schedule(gamma, v1, s1):
    T = 9
    w1 = F(-1)
    P, c, D, _, lam, K, star, theta, _, R, q = instance(F(1, 2), gamma, v1, w1)
    assert q == 1 and T*lam**2 == 1
    # log(9)=4*sum_{n>=0} (1/2)^(2n+1)/(2n+1), by integrating
    # the geometric series for 1/(1-x^2) up to 1/2. Bound the tail
    # after n=0 by replacing all its denominators by 3.
    Llo = F(2)
    Lhi = Llo + 4*F(1, 2)**3 / (3*(1-F(1, 4)))
    alo, ahi = F(3, 4), F(4, 5)
    assert alo**T < F(1, T) < ahi**T
    C, Cp = constants(lam)
    def scale(L):
        return lam/(C*L**2+Cp+8+2*lam**2)
    elo, ehi = scale(Lhi), scale(Llo)
    assert q*Lhi/T <= F(1, 4) and 464*q*ehi <= K
    paths = [(s1, w1, w1, F(1))]
    for t in range(1, T+1):
        nxt = []
        steps = (elo*alo**t, ehi*ahi**t)
        for s, lo, hi, mass in paths:
            for z in range(2):
                # Multi-affine update: extrema on the enclosing rectangle
                # (step, w) occur at its corners. No independence needed.
                vals = [w+eta*(c[s]-(D[s][z]+lam)*w)
                        for eta, w in product(steps, (lo, hi))]
                nxt.append((z, min(vals), max(vals), mass*P[s][z]))
        paths = nxt
        xhi = sum(pr*max((lo-theta)**2, (hi-theta)**2) for _, lo, hi, pr in paths)
        assert xhi <= 4*R
    assert sum(p for _, _, _, p in paths) == 1
    errhi = sum(pr*max((lo-star)**2, (hi-star)**2) for _, lo, hi, pr in paths)
    # Lower bound (2)'s RHS, using exp(-z) >= 1-z.
    rhslo = (4*R*(1-K*ehi*T/(2*Llo))
             + (3712*q*(4*R)*Llo**2 + 2*star**2)/(K**2*T))
    assert errhi <= rhslo
    return len(paths)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    check_constants()
    inc = actual = 0
    for gamma, v1, s1 in product((F(1, 2), F(1)), (F(-1, 2), F(1, 2)), range(2)):
        for rho in (F(1, 2), F(3, 4)):
            inc += check_increments(rho, gamma, v1, s1)
        actual += check_paper_schedule(gamma, v1, s1)
    print(f'Exact checks passed: constants; centered increments and recursion on {inc} paths; '
          f'theorem-schedule interval enclosures and last-iterate bound on {actual} paths.')
