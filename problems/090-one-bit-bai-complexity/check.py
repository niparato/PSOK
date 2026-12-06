"""Finite exact tests for PROOF.md. No entropy or logarithm approximation."""
from fractions import Fraction as F
from itertools import product
from math import ceil


if not __debug__:
    raise RuntimeError('Run without -O: exact checks use assertions')


def mean(law):
    assert sum(law.values()) == 1 and all(p > 0 for p in law.values())
    return sum(x*p for x, p in law.items())


def variance(law):
    m = mean(law)
    return sum((x-m)**2*p for x, p in law.items())


def correct(means, eps):
    return {i for i, m in enumerate(means) if m >= max(means)-eps}


def hard_pair(s, d):
    # floor(log2(s/d)) without logarithms
    J = 0
    while 2**(J+1)*d <= s:
        J += 1
    assert J >= 2 and 2**J*d <= s < 2**(J+1)*d
    minus, plus = {}, {}
    for i in range(J):
        m = 2**i
        w, e = F(1, J*m*m), d/(2*J*m*s)
        assert 0 < e <= w/4
        for k in (-1, 1):
            minus[k*m*s], plus[k*m*s] = w/2-k*e, w/2+k*e
    for law in (minus, plus):
        assert sum(law.values()) < F(4, 3*J) < 1
        law[0] = 1-sum(law.values())
        assert abs(mean(law)) == d <= s and variance(law) == s*s-d*d
    assert mean(minus) == -d and mean(plus) == d
    # Enumerate every subset sum pair, including the empty and full sets.
    probs = [(F(0), F(0))]
    for x in minus:
        probs += [(p+minus[x], q+plus[x]) for p, q in probs]
    for p, q in probs:
        if q in (0, 1):
            assert p == q
        else:
            assert (p-q)**2 * J*s*s <= 32*d*d*q*(1-q)
    return minus, plus, len(probs)


def hard_tests():
    masks = 0
    for s in (F(1), F(5, 3)):
        # Both sides of floor changes and equality at dyadic endpoints.
        pairs = [hard_pair(s, s*d) for d in
                 (F(1, 4), F(1, 5), F(1, 8), F(2, 17), F(1, 16), F(1, 32))]
        masks += sum(n for _, _, n in pairs)
        for n in (1, 2, 3):
            for arms in product(pairs, repeat=n):
                base = [F(0)] + [mean(v[0]) for v in arms]
                eps = min(-x for x in base[1:])*F(3, 4)
                assert correct(base, eps) == {0}
                for i, (_, plus, _) in enumerate(arms, start=1):
                    alt = base.copy()
                    alt[i] = mean(plus)
                    assert correct(alt, eps) == {i} and max(map(abs, alt)) <= s
    return masks


def shifted(s, x, m):
    if m == x:
        return {x: F(1)}
    h = m-x
    q = s*s/(s*s+h*h)
    return {x: q, x+h/(1-q): 1-q}


def shift_tests():
    count = ties = 0
    for s in (F(1), F(3, 2)):
        for ds in product((s/4, s/8, s/16), repeat=3):
            xs = (F(0), *(-d for d in ds))
            eps = min(ds)/2
            assert correct(xs, eps) == {0}
            for i in range(1, len(xs)):
                D = eps-xs[i]
                for k in range(9):
                    a = D*k/8
                    ms = list(xs)
                    ms[0], ms[i] = -a, eps-a
                    winners = correct(ms, 0)
                    assert 0 not in winners
                    ties += len(winners) > 1
                    for j in winners:
                        alt = ms.copy()
                        alt[j] += s/32
                        assert max(map(abs, alt)) <= s
                        assert correct(alt, 0) == {j} and 0 not in correct(alt, eps)
                        for x, m in zip(xs, alt):
                            law = shifted(s, x, m)
                            assert mean(law) == m
                            assert variance(law) == (s*s if x != m else 0)
                            assert law[x] * (1+((m-x)/s)**2) == 1
                            # Every support subset possible under the point-mass
                            # bit must have alternative probability >= law[x]
                            # for the outcome seen under the point mass.
                            for bits in product((0, 1), repeat=len(law)):
                                answers = dict(zip(law, bits))
                                assert sum(p for z, p in law.items()
                                           if answers[z] == answers[x]) >= law[x]
                        count += 1
    assert ties > 0
    return count


def halves(s, bits):
    l, u = -s, s
    for bit in bits:
        mid = (l+u)/2
        if bit:
            u = mid
        else:
            l = mid
    assert u-l == 2*s/2**len(bits)
    return l, u


def pilot_tests():
    s, eps = F(1), F(1, 8)
    # All pairs of pilot paths, including misleading ones. Enumerate small
    # two-point shifted laws, calculate actual verification hit probabilities.
    intervals = [halves(s, bits) for bits in product((0, 1), repeat=3)]
    means = [F(i, 4) for i in range(-4, 5)]
    laws = [(m, shifted(s, x, m)) for x in (F(0), -s/4) for m in means]
    hits = {}
    for l, u in intervals:
        for idx, (m, law) in enumerate(laws):
            hit = sum((p for z, p in law.items() if l <= z <= u), F(0))
            dist = max(0, l-m, m-u)
            assert hit*(1+(dist/s)**2) <= 1
            hits[l, u, idx] = hit
    checked = 0
    # Label the selected interval b, the other i. Choose feasible equal
    # counts via the half-displacement bound; check wrong early-return risk.
    for (l, u), (v, z) in product(intervals, repeat=2):
        if l+u < v+z:
            continue
        g = l-z+eps
        if g <= 0:  # direct fallback
            continue
        base = 1+(g/(2*s))**2
        n = 1
        while base**n < 16:  # delta=1/8
            n *= 2
        for b, (mb, _) in enumerate(laws):
            for i, (mi, _) in enumerate(laws):
                if mi-mb <= eps:
                    continue
                a = min(g, max(F(0), l-mb))
                assert 0 <= a <= g and g-a <= max(0, mi-z)
                h = hits[l, u, b]*hits[v, z, i]
                assert h**n <= F(1, 16)
                checked += 1
    # Actual deterministic pilot, testing boundary decisions and g scaling.
    for r in range(7, 10):
        xs = [F(0), -s/4, -s/8]
        Is = []
        for x in xs:
            bits = []
            for _ in range(r):
                l, u = halves(s, bits)
                bits.append(x <= (l+u)/2)
            l, u = halves(s, bits)
            assert l <= x <= u
            Is.append((l, u))
        assert max(range(len(xs)), key=lambda i: sum(Is[i])) == 0
        w, epsilon = 2*s/2**r, s/16
        Dmin = -max(xs[1:])+epsilon
        lam = 1-2*w/Dmin
        for i in range(1, len(xs)):
            g, D = Is[0][0]-Is[i][1]+epsilon, -xs[i]+epsilon
            assert 0 < lam*D <= g <= D
    return checked


def design_tests():
    # Exact exponentiated midpoint lower bound & matching two-arm split test.
    # Pick delta so the candidate equal allocation exactly hits the target.
    checked = 0
    for d, eps, n in ((F(1, 4), F(1, 8), 40), (F(1, 8), F(1, 16), 150)):
        D = d+eps  # sigma=1
        b = 1+(D/2)**2
        target = b**(2*n)
        delta = 2/target
        assert 0 < delta < F(1, 4)
        powers = [b**j for j in range(2*n+1)]
        for j in range(2*n):
            # largest possible second count with total below 2n; all smaller
            # counts have even smaller midpoint product.
            assert powers[j]*powers[2*n-1-j] < target
        for k in range(65):
            a = D*k/64
            assert ((1+a*a)*(1+(D-a)**2))**n >= target
            checked += 1
        # Rational lower proxy for log(1+u), and explicit T upper bound.
        u = (D/2)**2
        assert u/(1+u) >= u/2 and 2*(1+u)/u <= 16/d**2
        assert 1/D**2 >= 1/(4*d**2)
    # Concavity scaling used on pilot widths, by integer exponentiation.
    for a, h, den in product(range(9), range(1, 6), range(1, 6)):
        if h <= den:
            lam, z = F(h, den), F(a, 8)
            assert (1+(lam*z)**2)**(den**2) >= (1+z**2)**(h*h)
    return checked


def error_tests():
    assert 4*32 == 128
    for den in range(5, 65):
        delta = F(1, den)
        assert 1-2*delta >= F(1, 2) and (1-delta)**2 >= delta
        for s, eps, K in product((F(1), F(3, 2)), (F(1, 16), F(3, 10)), (2, 4)):
            M = 8*s*s/eps
            n = ceil(32*K*M*M/(delta*eps*eps))
            assert 2*s*s/M == eps/4
            assert K*16*M*M/(n*eps*eps) <= delta/2
            for w in (-2*M, -M, -s, F(0), s, M, 3*M):
                hit = min(2*M, max(0, w+M))/(2*M)
                clipped = min(M, max(-M, w))
                assert M*(2*hit-1) == clipped and abs(w-clipped) <= w*w/M


def noisy_search():
    # Smallest nontrivial K and nonconstant support. Include overlapping
    # correct-answer sets; anchors 0, variance cap 1, eps = 1/2.
    laws = [{x: w for x, w in ((-1, 1-p), (1, p)) if w}
            for p in (F(i, 4) for i in range(5))]
    instances = []
    for pair in product(laws, repeat=2):
        ms = tuple(map(mean, pair))
        if (ms[0] == ms[1] or max(map(abs, ms)) > 1 or
                any(variance(v) > 1 for v in pair)):
            continue
        bits = tuple(sum(v.get(x, 0) for x, take in zip((-1, 1), mask) if take)
                     for v in pair for mask in product((0, 1), repeat=2))
        instances.append((correct(ms, F(1, 2)), bits))
    opposite = 0
    for a, pa in instances:
        for b, pb in instances:
            if a.isdisjoint(b):
                opposite += 1
                assert pa != pb, 'indistinguishable instances with incompatible answers'
    assert (len(instances), opposite) == (20, 72)

    # Every depth-one column on this experiment. A column returns prob(output 0).
    leaves = [0, 1]
    columns = leaves + list(product(range(8), leaves, leaves))

    def prob0(col, bits):
        if isinstance(col, int):
            return F(col)
        a, left, right = col
        return (1-bits[a])*left + bits[a]*right

    def risk(col, row):
        good, bits = row
        t = prob0(col, bits)
        return t*(0 not in good) + (1-t)*(1 not in good)

    # Equal mixture: two leaves, or query whether +1 on either arm and
    # guess the queried arm on a hit, the other arm on a miss.
    mix = [0, 1, (1, 0, 1), (5, 1, 0)]
    for row in instances:
        assert sum(risk(t, row) for t in mix)/4 <= F(3, 8)
    assert F(sum(t not in leaves for t in mix), 4) == F(1, 2)
    # Rows (+1 probs 1/2,0) and (0,1/2) give a dual certificate:
    # summing their constraints forces cost >= (1-2*3/8)*2 = 1/2.
    r, s = [next(row for row in instances if (row[1][1], row[1][5]) == key)
            for key in ((F(1, 2), 0), (0, F(1, 2)))]
    assert r[0] == {0} and s[0] == {1}
    for t in columns:
        assert risk(t, r)+risk(t, s) >= 1-F(t not in leaves, 2)
    assert 2*(1-2*F(3, 8)) == F(1, 2)
    return len(instances), opposite


def row_tests():
    # Independent enumeration of possible mean orders, including equality
    # with the epsilon boundary. Endpoints are integral, eps = 1, so for
    # fixed winner, half-integers meet any nonempty open interval for t.
    # A correct nonwinner can then take max(l_j,t-1), also half-integral.
    boxes = [(l, u) for l in range(-1, 2) for u in range(l, 2)]
    for bs in product(boxes, repeat=3):
        labels = set()
        for ms in product(*([F(q, 2) for q in range(2*l, 2*u+1)] for l, u in bs)):
            wins = correct(ms, 0)
            if len(wins) == 1:
                labels.add((wins.pop(), tuple(j not in correct(ms, 1) for j in range(3))))
        for w, S in product(range(3), product((False, True), repeat=3)):
            lo, hi = bs[w]
            t = min([hi] + [u+1 for j, (_, u) in enumerate(bs) if j != w and not S[j]])
            valid = (not S[w] and t >= lo and
                     all(t > l+int(S[j]) for j, (l, _) in enumerate(bs) if j != w))
            assert valid == ((w, S) in labels)


def code_tests():
    for n in (64, 65, 97):
        L = (2*n*n+1)*n**4
        inv = F(1, n)
        # Admissible normalized laws; hit both tails, grid endpoints,
        # empty bins, occupied zero bin and a code straddling a point query.
        atoms = (-n-1, -n, -F(1, 3), F(0), inv/2, F(2, 3), n, n+1)
        for x, y in product(atoms, repeat=2):
            if x == y:
                continue
            p = 1/(F(2)+(x-y)**2)
            law = {x: p, y: 1-p}
            m = mean(law)
            if abs(m) > 1 or variance(law) > 1:
                continue
            bins, coded = {}, {}
            for z, mass in law.items():
                v = (n*z//1)*inv if abs(z) <= n else F(0)
                coded[v] = coded.get(v, 0) + mass
                if abs(z) <= n:
                    bins.setdefault(v, {})[z] = mass
            assert abs(mean(coded)-m) <= 3*inv
            counts = {v: L*mass//1 for v, mass in coded.items()}
            for i in range(L-sum(counts.values())):
                v = -n+i*inv
                counts[v] = counts.get(v, 0)+1
            rounded = {v: F(a, L) for v, a in counts.items() if a}
            tv = sum(abs(coded.get(v, 0)-rounded.get(v, 0))
                     for v in coded.keys() | rounded.keys())/2
            assert tv <= inv**4 and abs(mean(rounded)-m) <= 4*inv
            assert variance(rounded) <= 1+6*inv
            kernels, decoded = {}, {}
            for v, mass in rounded.items():
                non_tail = bins.get(v, {v: F(1)})
                kernels[v] = {z: a/sum(non_tail.values()) for z, a in non_tail.items()}
                for z, u in kernels[v].items():
                    assert abs(z-v) <= inv
                    decoded[z] = decoded.get(z, 0) + mass*u
            dist = sum(abs(law.get(z, 0)-decoded.get(z, 0))
                       for z in law.keys() | decoded.keys())/2
            assert dist <= 2*inv**2+inv**4
            # Enumerate every bit on decoded support and random subset used
            # to simulate it. Check its actual one-pull success probability.
            for mask in product((0, 1), repeat=len(decoded)):
                action = {z for z, take in zip(decoded, mask) if take}
                ps = [sum(u for z, u in ker.items() if z in action)
                      for ker in kernels.values()]
                hit = F(0)
                for bits in product((0, 1), repeat=len(ps)):
                    chance, weight = F(1), F(0)
                    for v, q, bit in zip(rounded, ps, bits):
                        chance *= q if bit else 1-q
                        weight += rounded[v]*bit
                    hit += chance*weight
                assert hit == sum(decoded[z] for z in action)
            alpha = 32*inv
            for target in (m, max(-1, mean(rounded)-4*inv), min(1, mean(rounded)+4*inv)):
                assert abs(target) <= 1 and abs(mean(decoded)-target) <= 5*inv
                patch = (target-(1-alpha)*mean(decoded))/alpha
                repaired = {z: (1-alpha)*u for z, u in decoded.items()}
                repaired[patch] = repaired.get(patch, 0)+alpha
                assert mean(repaired) == target
                assert variance(repaired) == ((1-alpha)*variance(decoded) +
                                              (1-alpha)*(mean(decoded)-target)**2/alpha) <= 1
                assert sum(abs(repaired.get(z, 0)-decoded.get(z, 0))
                           for z in repaired)/2 <= alpha
        # A spurious row: grid variance already exceeds 1 even before
        # the decoder moves the two points. Repair must still succeed.
        r = 1+2*inv
        a = F(L//2, L)
        row = {-r: a, r: 1-a}
        assert 1 < variance(row) <= 1+6*inv
        lifted = {-r: a, r+inv/2: 1-a}
        for m in (mean(row)-4*inv, mean(row)+4*inv):
            assert abs(m) < 1
            y = (m-(1-32*inv)*mean(lifted))/(32*inv)
            law = {v: p*(1-32*inv) for v, p in lifted.items()}
            law[y] = law.get(y, 0)+32*inv
            assert mean(law) == m and variance(law) <= 1
        assert 2*inv+3*inv**2+(n+1)**2*inv**4 <= 6*inv
        assert (1+4*inv)**2 <= 1+9*inv
        assert (1-32*inv)*(1+9*inv)+25*inv/32 <= 1


def horizon_tests():
    for delta, k, K, eps, sig in product((F(1, 8), F(9, 10)), (2, 7), (2, 3),
                                         (F(1, 3), F(12)), (F(1), F(2, 3))):
        M = 8*sig**2/eps
        def length(gamma):
            return K*ceil(16*K*M*M/(gamma*eps**2))
        f, d = length(delta/4), length(delta/(4*k))
        assert 16*K*K*M*M/(d*eps**2) <= delta/(4*k)
        h = k*d
        H = h+d
        n = ceil(max(64, 128*k*H/delta, 3*k*H**2))
        assert delta*(1-F(1, k))+delta/(4*k) == delta-3*delta/(4*k)
        assert F(32*H, n) <= delta/(4*k) and F(H, n**4) <= delta/(4*k)
        assert H**2*(F(2, n*n)+F(1, n**4)) <= F(1, k)
        for eta in (F(1, 100), F(8, 3), F(4*f+5)):
            precision = max(2, ceil((3*f+2)/eta))
            assert F(3*f+2, precision) <= eta
        for c in (F(0), F(f, 2), F(f)):
            assert (1+F(d, h))*(c+F(f, k))+F(1, k) <= c+F(3*f+1, k)


if __name__ == '__main__':
    print('finite two-arm search (instances, incompatible ordered pairs):', noisy_search())
    row_tests()
    code_tests()
    horizon_tests()
    print('finite matrix certificates, row labels, decoder/repair and horizon: passed')
    print('hard laws: all', hard_tests(), 'support subsets checked')
    print('point masses:', shift_tests(), 'admissible strict alternatives checked')
    print('interval certificates:', pilot_tests(), 'wrong-output cases checked')
    print('two-arm design:', design_tests(), 'split tests plus midpoint lower bounds')
    error_tests()
    print('confidence, scaling, and fallback arithmetic: passed (all exact)')
