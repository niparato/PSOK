"""Independent exact review checks, derived from the uniform-face definition in paper.txt.

No solver code is imported.  The only long finite certificate is the lexicographic
margin for lengths 1..1999.  Here the three-label residual walk is built by Pascal
convolution, not by the solver's binomial-tail recurrence.  All remaining label
multiplicities are summed with factorial multinomial coefficients.  Infinite
Fourier/limit arguments still require the mathematical review in REVIEW.md.
"""
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations_with_replacement, product
from math import comb, factorial, gcd
from time import monotonic_ns


def demand(condition, description):
    if not condition:
        raise AssertionError(description)


def sgn(x):
    return (x > 0) - (x < 0)


def compositions(total, slots):
    if slots == 1:
        yield (total,)
    else:
        for first in range(total + 1):
            for rest in compositions(total - first, slots - 1):
                yield (first,) + rest


def coordinates(c):
    a, b, p, q, last = c
    return a-b, p+q-2*last, p-q, b-last


def lexsign(c):
    return next((sgn(x) for x in coordinates(c) if x), 0)


def faces(parameters):
    x, y, d, h = parameters
    return x, h-x, y+d, y-d, -2*y-h


def multiplicity(c, facts):
    denominator = 1
    for x in c:
        denominator *= facts[x]
    return facts[sum(c)] // denominator


def finite_certificate(limit=1999):
    facts = [factorial(i) for i in range(limit+1)]
    # A residual letter is +1 in two labeled ways, or -2 in one way.
    # pascal[c] counts the words with c occurrences of the negative label.
    pascal = [1]
    residual = []
    for length in range(limit+1):
        demand(sum(pascal) == 3**length, ('residual total', length))
        residual.append(sum(sgn(length-3*c)*weight
                            for c, weight in enumerate(pascal)))
        following = [0]*(len(pascal)+1)
        for c, weight in enumerate(pascal):
            following[c] += 2*weight
            following[c+1] += weight
        pascal = following

    margins = [0]*(limit+1)
    # All words with unequal counts of labels 1 and 2 cancel in pairs.
    # For equal counts a, first use the residual margin; the only refinement
    # that does not cancel has all three remaining counts equal to c.
    # This is a partition of the labeled words, not a numerical probability fit.
    for length in range(1, limit+1):
        main = 0
        last_comparison = 0
        for a in range(length//2+1):
            r = length-2*a
            placement = facts[length] // (facts[a]*facts[a]*facts[r])
            main += placement*residual[r]
            if r % 3 == 0:
                c = r//3
                equal_words = facts[length] // (facts[a]*facts[a]*facts[c]**3)
                last_comparison += sgn(a-c)*equal_words
        margins[length] = main+last_comparison
        demand(margins[length] > 0, ('lexicographic certificate', length))

    # Independent exhaustive ordered-word enumeration, retaining label identity.
    die = faces((64**6, 64**2, 64, 1))
    for length in range(1, 8):
        direct_lex = direct_real = 0
        for word in product(range(5), repeat=length):
            c = tuple(word.count(label) for label in range(5))
            direct_lex += lexsign(c)
            direct_real += sgn(sum(die[label] for label in word))
        demand(direct_lex == direct_real == margins[length],
               ('ordered words', length, direct_lex, direct_real))
    print('PASS: lexicographic margins 1..1999; ordered words 1..7:', margins[1:8])


def scalar_bounds():
    demand(2*5**4 < 6**4, 'hold Chernoff bound')
    demand(2*90**10 < 97**10, 'rare last-label bound')
    # Polynomial modulus at lambda=-2, including all stationary points.
    def modulus_squared(x):
        return 13-20*x-8*x*x+16*x*x*x
    candidates = [Q(-1), Q(1), Q(-1, 2), Q(5, 6)]
    demand(all(48*x*x-16*x-20 == 0 for x in candidates[2:]), 'stationary points')
    demand(max(map(modulus_squared, candidates)) == 19 < Q(81, 4), 'modulus maximum')
    demand(3*200+1 >= 16**2, 'central-binomial cutoff')
    # Verify the induction polynomial identically, by enough exact evaluations.
    for c in range(4):
        demand((2*c+2)**2*(3*c+1)-(2*c+1)**2*(3*c+4) == c,
               'central-binomial induction')
    for q in (1, 2, 7, 400):
        for r, (da, dc) in enumerate(((0, 0), (-1, 1), (1, 0), (0, 1), (2, 0))):
            n = 5*q+r
            c = (q+da, q+da, q+dc, q+dc, q+dc)
            demand(sum(c) == n and min(c) >= 0, 'central tuple')
            central = factorial(n) // (factorial(q+da)**2*factorial(q+dc)**3)
            maximum = factorial(n) // (factorial(q+1)**r*factorial(q)**(5-r))
            demand(4*central >= maximum, 'central multinomial lower bound')
    n = 2000
    demand(64*(n+1)**4*(3*n+4)*97**n < 100**n, 'infinite-tail base')
    demand(Q(n+2, n+1)**4*Q(3*n+7, 3*n+4)*Q(97, 100) < 1, 'infinite-tail ratio')
    # Combining the two exponential errors into the stated single error.
    for n in (2000, 2001):
        demand(Q(96, 100)**n/8 + (3*n+Q(9, 8))*Q(90, 100)**n
               + Q(97, 100)**n <= (3*n+4)*Q(97, 100)**n,
               'combined lexicographic error')
    demand(6*(16+60*32**6) < 10**12, 'central Fourier integral constant')
    demand(10**12+12*4096**3+2*(16+32**3)*256 < 10**13,
           'total Fourier remainder constant')
    demand(4*factorial(16)*2**16 < 10**19, 'planar tail constant')
    demand(Q(32, 27*8*3**6) > Q(1, 10000), 'vertical-line lower bound')
    demand(Q(9*10**13, 10**24)+Q(10**19, 10**64) < Q(1, 10000), 'uniform cutoff')
    demand(3*8**12-3*8**6+1 > 27*8**6, 'positive cube lower bound')
    print('PASS: rational/exponential comparisons, multinomial offsets, Fourier and cutoff constants')


def walk_and_series():
    # Verify the formal margin identity independently to order 24, for three
    # rational hold weights.  Coefficient lists contain exact rational numbers.
    order = 24
    for hold in (Q(1), Q(3, 2), Q(2)):
        returns, tilts = [], []
        mass = Counter({0: Q(1)})
        for n in range(order+1):
            returns.append(mass[0])
            tilts.append(sum(sgn(x)*w for x, w in mass.items()))
            new = Counter()
            for x, w in mass.items():
                new[x+1] += 2*w
                new[x-2] += w
                new[x] += hold*w
            mass = new
        u = [Q(0)]*(order+1)
        for n in range(1, order+1):
            u[n] = (2 if n == 1 else 0)+hold*u[n-1]
            u[n] += sum(u[i]*u[j]*u[n-1-i-j]
                        for i in range(n) for j in range(n-i))
        u2 = [sum(u[i]*u[n-i] for i in range(n+1)) for n in range(order+1)]
        # T*(1-(hold-1)t-t U^2) = t G.
        for n in range(1, order+1):
            lhs = tilts[n]-(hold-1)*tilts[n-1]
            lhs -= sum(u2[i]*tilts[n-1-i] for i in range(n))
            demand(lhs == returns[n-1], ('formal series', hold, n))
            demand(tilts[n] >= returns[n-1], ('hold inequality', hold, n))
    print('PASS: return/margin generating-series identity through degree 24')


def construction_and_perturbation():
    for horizon in (1, 2, 7, 16, 32, 100, 1999):
        m = 1
        while m < 8*(horizon+1):
            m *= 2
        die = faces((m**6, m*m, m, 1))
        demand(sum(die) == 0 and sum(x**3 for x in die) > 0, 'construction moments')
        demand(gcd(*(x-die[0] for x in die)) == 1, 'construction span')
        demand(2*horizon*m*m+horizon*m+horizon < m**6
               and horizon*m+horizon < m*m and horizon < m, 'scale separation')
        for n in range(1, min(horizon, 10)+1):
            for c in compositions(n, 5):
                score = sum(x*y for x, y in zip(c, die))
                demand(sgn(score) == lexsign(c), ('realization', horizon, c))
                demand((score == 0) == (len(set(c)) == 1), 'realization zero set')

    # Exercise tie removal on a smaller integer die that actually has extra
    # zero-score multiplicities (e.g. counts (0,0,3,0,2)).  Loss existence is
    # analytic, not claimed to be established by this small test.
    base = (64, 4, 2, 1)
    k = 8
    p = 4*k+1
    bound = max(k*p*p+2*k*p+k, 15*(p*p+p+1)*(64+2)**2)
    scale = 1 << bound.bit_length()
    perturbed = [faces(tuple(scale*x+eps*y for x, y in zip(base, (p*p, p, 0, 1))))
                 for eps in (-1, 1)]
    original = faces(base)
    demand(sum(x**3 for x in original) > 0, 'perturbation test base')
    for die in perturbed:
        demand(sum(die) == 0 and sum(x**3 for x in die) > 0, 'perturbed moments')
        demand(gcd(*(x-die[0] for x in die)) == 1, 'perturbed span')
    facts = [factorial(i) for i in range(k+1)]
    extra_ties = 0
    for n in range(1, k+1):
        old_margin = 0
        new_margins = [0, 0]
        for c in compositions(n, 5):
            weight = multiplicity(c, facts)
            old = sgn(sum(x*y for x, y in zip(c, original)))
            new = [sgn(sum(x*y for x, y in zip(c, die))) for die in perturbed]
            old_margin += weight*old
            for i in range(2):
                new_margins[i] += weight*new[i]
                demand((new[i] == 0) == (len(set(c)) == 1), 'perturbation zero set')
                if old:
                    demand(new[i] == old, 'nonzero score preserved')
            if old == 0:
                demand(new[0] == -new[1], 'opposite tie perturbations')
                extra_ties += len(set(c)) != 1
        demand(sum(new_margins) == 2*old_margin, 'averaging perturbed margins')
        demand(all(x % 2 == 1 for x in new_margins), 'odd nonzero perturbed margins')
    demand(extra_ties > 0, 'tie-removal test is nonvacuous')
    print('PASS: scale realization, moments/span, and nonvacuous two-sided tie removal')


def small_dice():
    tested = 0
    for size in range(1, 5):
        for die in combinations_with_replacement(range(-8, 9), size):
            if sum(die) != 0 or sum(sgn(x) for x in die) <= 0:
                continue
            counts = []
            for n in (1, 2, 3):
                counts.append(Counter(sgn(sum(word)) for word in product(die, repeat=n)))
            margin = [c[1]-c[-1] for c in counts]
            demand(size >= 3, ('one/two face exception', die))
            if size == 3:
                demand(margin[:2] == [1, -1], ('three faces', die, margin))
            elif 0 not in die:
                demand(margin[:2] == [2, 2] and counts[2][1]+counts[2][0] <= 30,
                       ('four nonzero faces', die, counts))
            else:
                demand(die.count(0) == 1 and sum(x > 0 for x in die) == 2,
                       ('boundary family', die))
            tested += 1
    print('PASS: brute-force ordered rolls 1..3 for', tested, 'initially winning balanced small dice')


def planar_check():
    # Use ordinary integer coordinates (j,l)=(J,V+J/2), not doubled V.
    steps = ((1, 0), (-1, -1), (0, 1), (0, 0))
    actual = [(Q(j), Q(l)-Q(j, 2)) for j, l in steps]
    demand(sum(j*j for j, v in actual)/4 == Q(1, 2), 'J variance')
    demand(sum(v*v for j, v in actual)/4 == Q(3, 8), 'V variance')
    demand(sum(j*v for j, v in actual) == 0, 'covariance')
    for alpha, beta in ((1, 0), (0, 1), (1, 1), (-2, 3), (Q(1, 3), Q(2, 5))):
        alpha, beta = Q(alpha), Q(beta)
        z = [alpha*j+beta*v for j, v in actual]
        demand(sum(z) == 0, 'planar centering')
        demand(sum(x*x for x in z)/4 == alpha**2/2+Q(3, 8)*beta**2, 'q polynomial')
        demand(sum(x**3 for x in z)/4 == -Q(3, 4)*alpha**2*beta+Q(3, 16)*beta**3,
               'third-moment polynomial')

    # Differentiate a polynomial times g, using the logarithmic derivatives
    # of the Gaussian.  Repeat for multiple n to check the n powers as well.
    for n in (1, 2, 7):
        def differentiate(poly, axis):
            out = Counter()
            for powers, coefficient in poly.items():
                j, v = powers
                if powers[axis]:
                    lower = list(powers)
                    lower[axis] -= 1
                    out[tuple(lower)] += coefficient*powers[axis]
                higher = list(powers)
                higher[axis] += 1
                out[tuple(higher)] -= coefficient*(Q(2, n) if axis == 0 else Q(8, 3*n))
            return {key: value for key, value in out.items() if value}
        jjv = {(0, 0): Q(1)}
        vvv = {(0, 0): Q(1)}
        for axis in (0, 0, 1):
            jjv = differentiate(jjv, axis)
        for axis in (1, 1, 1):
            vvv = differentiate(vvv, axis)
        odd = {key: -Q(n, 3)*(-Q(3, 4)*jjv.get(key, 0)+Q(3, 16)*vvv.get(key, 0))
               for key in set(jjv) | set(vvv)}
        odd = {key: value for key, value in odd.items() if value}
        demand(odd == {(2, 1): -Q(8, 3*n*n), (0, 3): Q(32, 27*n*n)},
               ('Gaussian odd polynomial', n, odd))

    mass = Counter({(0, 0): 1})
    cells = 0
    for n in range(1, 21):
        following = Counter()
        for (j, l), weight in mass.items():
            for dj, dl in steps:
                following[j+dj, l+dl] += weight
        mass = following
        demand(sum(mass.values()) == 4**n, 'planar total')
        demand(all(mass[j, l] == mass[-j, l-j] for j, l in mass), 'horizontal reflection')
        # Every sign is constant on each of these open cells. Equality cells
        # are tested separately: zero scores are not counted as wins.
        breaks = sorted({Q(1)} | {Q(-l, j) for j, l in mass if j and Q(-l, j) >= 1})
        samples = breaks + [(x+y)/2 for x, y in zip(breaks, breaks[1:])] + [breaks[-1]+1]
        sites = set(mass) | {(-j, -l) for j, l in mass}
        for r in samples:
            a, b = r.numerator, r.denominator
            direct = sum(sgn(a*j+b*l)*weight for (j, l), weight in mass.items())
            paired_twice = 0
            for j, l in sites:
                if 2*l <= j:  # v<=0
                    continue
                twice_h = sgn(a*j+b*l)+sgn(b*l-(a+b)*j)
                demand(0 <= twice_h <= 2, 'cone weight range')
                if twice_h:
                    demand(2*l-j >= 3*abs(j), 'cone support')
                    v = Q(2*l-j, 2)
                    demand(v*(v*v-Q(9, 4)*j*j) >= 0, 'leading odd term sign')
                paired_twice += twice_h*(mass[j, l]-mass[-j, -l])
            demand(paired_twice == 2*direct and direct > 0, ('slope cell', n, r, direct))
            cells += 1
    print('PASS: planar moments/Gaussian polynomial and', cells, 'slope/equality cells through 20 rolls')


def main():
    started = monotonic_ns()
    scalar_bounds()
    walk_and_series()
    construction_and_perturbation()
    small_dice()
    planar_check()
    finite_certificate()
    print('SURVIVES: all independent exact finite checks passed; infinite arguments reviewed in REVIEW.md.')
    print('Elapsed whole seconds:', (monotonic_ns()-started)//10**9)


if __name__ == '__main__':
    main()
