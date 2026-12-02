"""Independent exact audit of the finite claims in PROOF.md.

Uses the paper's deterministic/countable-range model, with error x-Q(x).
No solver-checker imports, numerical libraries, sampling, or floating point.
Continuous geometric/existence arguments still require the review in REVIEW.md.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, permutations, product
from math import factorial, isqrt


checks = 0


def demand(condition, description):
    global checks
    checks += 1
    if not condition:
        raise AssertionError(description)


@cache
def log_interval(x):
    """Rigorous natural log: range reduction and the positive atanh series.

    For 1 <= x <= 2, y=(x-1)/(x+1) <= 1/3. The omitted
    2*sum y^(2j+1)/(2j+1) is bounded by a geometric series.
    """
    x = Q(x)
    if x <= 0:
        raise ValueError('log domain')
    if x < 1:
        a, b = log_interval(1/x)
        return -b, -a
    if x > 2:
        exponent = 0
        while x > 2:
            exponent += 1
            x /= 2
        a, b = log_interval(x)
        c, d = log_interval(Q(2))
        return a + exponent*c, b + exponent*d
    y = (x-1)/(x+1)
    terms = 72
    lower = 2*sum((y**(2*j+1)/Q(2*j+1) for j in range(terms)), Q(0))
    tail = 2*y**(2*terms+1)/(Q(2*terms+1)*(1-y*y))
    return lower, lower+tail


def log_product_upper(factors):
    """Upper bound on log(product base**exponent), for rational factors."""
    total = Q(0)
    for base, exponent in factors:
        lo, hi = log_interval(Q(base))
        total += exponent*(hi if exponent >= 0 else lo)
    return total


def numeric_certificates():
    L, U = Q('3.14159'), Q('3.14160')
    root_lo, root_hi = Q('1.73205'), Q('1.73206')
    # A finer Machin enclosure, independently computed, also checks the
    # six-/seven-term enclosure stated in the proof.
    def atan_partial(d, number):
        return sum((Q((-1)**j, (2*j+1)*d**(2*j+1))
                    for j in range(number)), Q(0))
    pi_lo = 16*atan_partial(5, 10)-4*atan_partial(239, 11)
    pi_hi = 16*atan_partial(5, 11)-4*atan_partial(239, 10)
    coarse_lo = 16*atan_partial(5, 6)-4*atan_partial(239, 7)
    coarse_hi = 16*atan_partial(5, 7)-4*atan_partial(239, 6)
    demand(L < coarse_lo <= pi_lo < pi_hi <= coarse_hi < U,
           'Machin / alternating-series enclosures')
    demand(root_lo**2 < 3 < root_hi**2, 'sqrt(3) bracket')
    tan_two = 2*Q(1, 5)/(1-Q(1, 5)**2)
    tan_four = 2*tan_two/(1-tan_two**2)
    tan_difference = (tan_four-Q(1, 239))/(1+tan_four*Q(1, 239))
    demand(tan_two == Q(5, 12) < 1 and tan_four == Q(120, 119)
           and tan_difference == 1, 'Machin tangent arithmetic')
    e_fine = sum((Q(1, factorial(j)) for j in range(12)), Q(0))
    e_fine += Q(13, 12*factorial(12))
    e_coarse = sum((Q(1, factorial(j)) for j in range(6)), Q(0))
    e_coarse += Q(7, 6*factorial(6))
    demand(e_fine < e_coarse and e_coarse**3 < Q(81, 4), 'e^3 bound')

    rows = [
        (2, Q('.9523'), Q('1.10'), Q('.0376'), Q('4.41'), L, Q('1.05')),
        (3, Q('.90469'), Q('1.28'), Q('.0793'), Q('11.86'), 4*L/3, Q('.85')),
    ]
    for n, b, radius, loss, support, volume, target in rows:
        if n == 2:
            demand(b*b < L/(2*root_hi), 'hexagon apothem lower bound')
            demand(U/(2*root_lo) < 1, 'hexagon apothem below one')
            demand(2*U/(3*root_lo) < radius**2, 'hexagon circumradius')
            demand(128*(1-b)**3 < (L*loss)**2, 'six disk caps')
        else:
            demand(8*b**6 < (2*L/3)**2 < (2*U/3)**2 < 8,
                   'FCC face distance bounds')
            demand(2*U/3 < radius**3, 'FCC circumradius')
            demand(3*(1-b)**2*(2+b) < loss, 'twelve spherical caps')
        demand((1+radius)**n <= support, 'difference-set volume bound')
        # Equivalent to the integer-power comparisons (210), but uses
        # independently bounded log series, not huge powers or solver code.
        ratio = Q(81, 4)*(support+loss)/loss**2
        demand(log_product_upper([(ratio, loss), (2, target), (volume, -1)]) < 0,
               f'{n}D strict achievability entropy certificate')
        # Also directly bound the sharper expression with the true e^3.
        demand(log_product_upper([((support+loss)/loss**2, loss),
                                  (2, target), (volume, -1)]) + 3*loss < 0,
               f'{n}D equation (1)')

    z = Q('.0369')
    demand(4*Q('.9523')**2 > 3, 'hexagon cap angular separation')
    demand(U/(2*root_lo) < Q('.9524')**2, 'apothem upper bracket')
    demand(64*(1+Q('.9523'))*(1-Q('.9524'))**3 > (U*z)**2,
           'fixed-covolume lost mass lower bound')
    demand(log_product_upper([(U, 10000), (z, 369), (1-z, 9631),
                              (2, -14300)]) < 0, 'fixed-scale binary entropy')
    ell = Q('.6932')
    demand(sum((ell**j/factorial(j) for j in range(8)), Q(0)) > 2,
           'exp(.6932)>2 by positive Taylor terms')
    demand(log_interval(Q(2))[1] < ell, 'independent ln(2) bracket')
    alpha = root_hi*U/6
    cubic = root_hi*(U/6)**3/3
    planar_C = (1-alpha)*Q(5, 6)+(1-alpha-cubic)*Q(9, 20)
    demand(planar_C > 0 and 1-alpha-cubic > 0, 'positive planar converse')
    demand(log_product_upper([(U, 100000), (2, -165151)]) < 0,
           'planar volume-log comparison (222)')
    demand(planar_C/ell-Q('1.65151') > Q('-1.533'), 'planar global bound')
    c, d, R = Q(227, 250), Q(5, 8), Q(28, 27)
    a0 = 1-c
    # Integrate the slice 3(1-t^2)/4 from d to 1, rather than
    # taking the cap formula on trust.
    cap = Q(3, 4)*(Q(2, 3)-d+d**3/3)
    demand(cap == (1-d)**2*(2+d)/4 and cap > a0, 'large-cell separation')
    corner_cosines = [(s*s+t*t-(2*d)**2)/(2*s*t)
                      for s, t in product((2*d, 2*R), repeat=2)]
    demand(max(corner_cosines) <= Q(5, 6), 'near-neighbor angular bound')
    demand(Q(11, 12) < Q(23, 24)**2, 'each directional cap exceeds 1/48')
    demand(47*Q(10, 9)/2 <= 27, 'shell probability bound')
    demand((c/9)*(1-Q(1, 243))**2 >= a0, 'inner shell derivative')
    shell_integral = 3*a0*(Q(1, 27)-Q(27, 2)*Q(1, 27)**2)
    demand(shell_integral == a0/18, 'shell integral')
    intersection = a0/(a0+a0/18)
    demand(intersection == Q(18, 19) and a0*(1-intersection) == a0/19,
           'spatial lower-envelope minimum')
    demand(log_product_upper([(4*U/3, 50000), (2, -103327)]) < 0,
           'spatial volume-log comparison (223)')
    demand(a0/(19*ell)-Q('2.06654') > Q('-2.060'), 'spatial global bound')
    demand(Q('-1.533') > Q('-1.65142') and Q('-2.060') > Q('-2.06641')
           and Q('-1.05') < Q('-1.01666') and Q('-.85') < Q('-.77892'),
           'claimed strict improvements over the quoted paper bounds')
    # Exact phase residues, measured in pi/4, from the asymptotic formulas.
    for zeros in ({1, 5}, {2, 6}):
        demand(not any((2*j) % 8 in zeros for j in zeros), 'double phase obstruction')
    print('PASS: all numerical certificates, shell constants, and double phases (exact rationals).')


def grid_patterns():
    total = 0
    for dimension in (2, 3):
        residues = list(product(range(2), repeat=dimension))
        origin = (0,)*dimension
        centers = list(product(range(-3, 4), repeat=dimension))
        # Group by the generated subgroup, but still enumerate every pattern.
        patterns = Counter()
        for size in range(len(residues)):
            for extra in combinations(residues[1:], size):
                subgroup = {origin}
                for generator in extra:
                    subgroup.update({tuple((a+b) % 2 for a, b in zip(h, generator))
                                     for h in tuple(subgroup)})
                patterns[frozenset(subgroup)] += 1
        for multiplicity in (1, 2):
            volume_lo = Q('3.14159')*(1 if dimension == 2 else Q(4, 3))
            volume_hi = Q('3.14160')*(1 if dimension == 2 else Q(4, 3))
            demand(multiplicity*volume_lo > 1, 'omitted centers: radius < 2')
            for group, number in patterns.items():
                relevant = [c for c in centers
                            if tuple(a % 2 for a in c) in group]
                witness = None
                for probe in product(range(5), repeat=dimension):
                    count = 0
                    for center in relevant:
                        squared_numerator = sum((a-4*b)**2 for a, b in zip(probe, center))
                        # |y-center|^(2n) (m V)^2 versus 4^n.
                        value = squared_numerator**dimension * multiplicity**2
                        inside = (value*volume_hi.numerator**2 <
                                  64**dimension*volume_hi.denominator**2)
                        outside = (value*volume_lo.numerator**2 >
                                   64**dimension*volume_lo.denominator**2)
                        demand(inside or outside, 'strict grid distance classification')
                        count += inside
                    if count*multiplicity != len(group):
                        witness = probe
                        break
                demand(witness is not None, 'grid pattern has a strict open-set obstruction')
                total += number
    demand(total == 272, 'number of half-grid patterns')
    print(f'PASS: {total} half-grid patterns rejected, counting all origin-containing subsets.')


def irrational_pairs():
    denominator = 10**6
    total = 0
    for primes in ((2, 3), (2, 3, 5)):
        n = len(primes)
        upper_volume = Q('3.14160')*(1 if n == 2 else Q(4, 3))
        corners = tuple(product((0, denominator), repeat=n))
        limit = denominator**(2*n)*upper_volume.denominator**2
        for divisors in product((2, 3, 4), repeat=n):
            step = tuple(isqrt(p*denominator**2)//s for p, s in zip(primes, divisors))
            for p, s, a in zip(primes, divisors, step):
                demand((s*a)**2 <= p*denominator**2 < (s*(a+1))**2,
                       'radical offset lies in the claimed unit rounding interval')
            witness = None
            for start in product(range(8), repeat=n):
                # Prefix sums inspect *all* segments ending at each index,
                # rather than treating observed frequencies as probabilities.
                prefixes = [0]
                for j in range(96):
                    coordinate = tuple((denominator*b//8+j*a) % denominator
                                       for b, a in zip(start, step))
                    lower_count = 0
                    for center in corners:
                        squared_upper = sum((abs(a-b)+j)**2
                                            for a, b in zip(coordinate, center))
                        lower_count += squared_upper**n*upper_volume.numerator**2 < limit
                    prefixes.append(prefixes[-1]+lower_count-1)
                    minimum = min(prefixes[:-1])
                    if prefixes[-1]-minimum > 1:
                        first = prefixes.index(minimum)
                        witness = (start, first, j+1, prefixes[-1]-minimum)
                        break
                if witness is not None:
                    break
            demand(witness is not None, f'irrational pair obstruction {primes}, {divisors}')
            demand(witness[3] > 1, 'strict N+1 capacity violation')
            total += 1
    demand(total == 36, 'number of irrational candidates')
    print(f'PASS: all {total} irrational pairs have strict capacity witnesses at indices < 96.')


def finite_counting_models():
    # Short vectors: use larger boxes than the coordinate bound in the proof.
    plane = {(i, j) for i, j in product(range(-4, 5), repeat=2)
             if i*i+i*j+j*j == 1}
    demand(plane == {(1, 0), (-1, 0), (0, 1), (0, -1), (1, -1), (-1, 1)},
           'triangular shortest shell')
    fcc = [v for v in product(range(-3, 4), repeat=3) if sum(v) % 2 == 0]
    demand(sum(sum(a*a for a in v) == 2 for v in fcc) == 12,
           'FCC shortest shell')
    demand(all(sum(a*a for a in v) % 2 == 0 for v in fcc), 'FCC norm parity')
    demand(all(i*i+i*j+j*j >= 2 for i, j in product(range(-4, 5), repeat=2)
               if (i, j) != (0, 0) and (i, j) not in plane), 'triangular next-shell gap')
    demand(all(sum(a*a for a in v) >= 4 for v in fcc
               if any(v) and sum(a*a for a in v) != 2), 'FCC next-shell gap')
    # FCC basis (-1,-1,0), (1,-1,0), (0,1,-1) has absolute determinant 2.
    demand(abs((-1)*((-1)*(-1)-1*0)-1*((-1)*(-1)-1*0)) == 2,
           'FCC unscaled determinant')
    demand(Q(3, 4) < 1 and (Q(1, 2)**2+2*(1-Q(1, 2))**2) == Q(3, 4),
           'FCC radius convex-quadratic endpoint at beta/2')
    # Discrete Fubini for every pair of nonempty equal-size subsets of 0..5.
    subsets = [s for size in range(1, 7) for s in combinations(range(6), size)]
    pairs = 0
    for A in subsets:
        for B in subsets:
            if len(A) != len(B):
                continue
            differences = Counter(a-b for a in A for b in B)
            r = len(A)
            demand(sum(differences.values()) == r*r, 'discrete overlap integral')
            demand(max(differences.values()) >= Q(r*r, 11) > Q(r*r, 11+r),
                   'discrete overlap average beats prescribed match')
            pairs += 1
    # Bijections between the five integer-disk points and five input residues.
    errors = [(x, y) for x, y in product(range(-1, 2), repeat=2) if x*x+y*y <= 1]
    for a, b in [(1, j) for j in range(5)]+[(0, 1)]:
        projection = [(a*x+b*y) % 5 for x, y in errors]
        largest = 0
        for order in permutations(range(5)):
            outputs = Counter((x-projection[e]) % 5 for x, e in enumerate(order))
            largest = max(largest, max(outputs.values()))
        demand(largest == len(set(projection)), 'finite largest-atom projection identity')
    # Finite exact-uniform-error model: six inputs, three distinct *labelled*
    # errors, each appearing twice (0 and 6 may project to the same residue).
    # Recurse over remaining error counts, without copying a permutation list.
    selections_checked = 0
    for errors in combinations(range(7), 3):
        distributions = []
        def assign(outputs, remaining):
            x = len(outputs)
            if x == 6:
                distributions.append(tuple(Counter(outputs)[q] for q in range(6)))
                return
            for index, e in enumerate(errors):
                if remaining[index]:
                    rest = list(remaining)
                    rest[index] -= 1
                    assign(outputs+[(x-e) % 6], rest)
        assign([], [2, 2, 2])
        demand(len(distributions) == 90, 'all balanced labelled assignments')
        for k in (1, 2):
            for sites in combinations(range(6), k):
                union = {(q+e) % 6 for q in sites for e in errors}
                best = max(sum(hist[q] for q in sites) for hist in distributions)
                demand(best == len(union), 'finite top-k union attainment')
                selections_checked += 1
    # Complete-copy and entropy accounting: independently rasterize in exact
    # half-unit squares; the old cells have dimensions 2 by 1, volume 2.
    transfer_cases = 0
    for side in range(5, 13):
        for dx, dy in product(range(4), range(2)):
            tile_parts = Counter()
            for ix, iy in product(range(2*side), repeat=2):
                # Integer tile labels for half-unit-square midpoints.
                old_x = (2*ix+1-2*dx)//8
                old_y = (2*iy+1-2*dy)//4
                tile_parts[old_x, old_y] += 1
            complete = sum(size == 8 for size in tile_parts.values())
            rest_volume = side*side-2*complete
            demand(0 <= rest_volume <= side*side-(side-4)**2 <= 8*side,
                   'complete-copy boundary-volume estimate')
            # Multiply exp(-entropy) factors exactly, then remove log(total).
            component_product = Q(2, side*side)**(2*complete)
            component_product *= Q(1, side*side)**rest_volume
            demand(component_product*(side*side)**(side*side) == 2**(2*complete),
                   'component entropy identity')
            transfer_cases += 1
    # Sanity checks for the prescribed infinite matching distribution:
    # normalization up to K plus the exact residual tail must be one.
    for C in (Q(1, 3), Q(1), Q(7, 2), Q(20)):
        partial = Q(0)
        for k in range(1, 51):
            mass = C/((C+k-1)*(C+k))
            partial += mass
            demand(partial+C/(C+k) == 1 and mass > 0, 'matching tail telescoping')
    print(f'PASS: shortest shells; {pairs} overlap pairs; 6 largest-atom models; '
          f'{selections_checked} top-k selections; {transfer_cases} transfer cases; matching tails.')


def main():
    numeric_certificates()
    grid_patterns()
    irrational_pairs()
    finite_counting_models()
    print(f'SURVIVES: {checks} exact finite checks; no finite counterexample found.')
    print('Scope: partial entropy/mass results only; not a proof of either entropy-optimality conjecture.')


if __name__ == '__main__':
    main()
