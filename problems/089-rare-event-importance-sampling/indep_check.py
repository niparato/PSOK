"""Independent exact audit of the sector counterexample, using paper Sections 1--3.

No simulation, numerical quadrature, floating point, or solver-checker imports.
The continuous polar integral and the KL/limit arguments are audited in REVIEW.md;
finite checks do not purport to prove those analytic statements.
"""
from fractions import Fraction
from itertools import product
from math import comb
import sys


def require(condition, context):
    if not condition:
        raise AssertionError(context)


def sectors(row):
    return [(Fraction(j, 4), Fraction(j, 4) + Fraction(1, 8 * row))
            for j in range(4)]


def inside(angle, intervals):
    angle %= 1
    return any(left <= angle < right for left, right in intervals)


def overlap(left, right, intervals):
    return sum((max(Fraction(0), min(right, b) - max(left, a))
                for a, b in intervals), Fraction(0))


def geometry(row):
    intervals = sectors(row)
    edges = sorted({Fraction(0), Fraction(1)} |
                   {endpoint for pair in intervals for endpoint in pair})
    # Partition at actual event boundaries, not at the solver's cell labels.
    atoms = []
    for left, right in zip(edges, edges[1:]):
        mass = overlap(left, right, intervals)
        require(mass in (0, right - left), ('partial atom', row, left, right))
        atoms.append((right - left, int(mass != 0)))
    require(len(atoms) == 8, ('atom count', row))
    require(sum(w for w, _ in atoms) == 1, ('normalization', row))
    p = sum(w * hit for w, hit in atoms)
    require(p == Fraction(1, 2 * row), ('event probability', row))
    require(0 < p < 1, ('admissible probability', row))
    for left, right in intervals:
        require(inside(left, intervals), ('included boundary', row, left))
        require(not inside(right, intervals), ('excluded boundary', row, right))
    translated = sorted(((a + Fraction(1, 4)) % 1,
                         (a + Fraction(1, 4)) % 1 + (b - a))
                        for a, b in intervals)
    require(translated == intervals, ('rotation of full intervals', row))
    for angle in edges + [(a + b) / 2 for a, b in zip(edges, edges[1:])]:
        require(inside(angle, intervals) ==
                inside(angle + Fraction(1, 4), intervals),
                ('rotation membership', row, angle))
    # Independently reconstruct the fine equiprobable partition for brute force.
    labels = []
    for k in range(8 * row):
        a, b = Fraction(k, 8 * row), Fraction(k + 1, 8 * row)
        mass = overlap(a, b, intervals)
        require(mass in (0, b - a), ('partial fine cell', row, k))
        labels.append(int(mass != 0))
    require(Fraction(sum(labels), len(labels)) == p, ('fine mass', row))
    return p, atoms, labels


def rotate_polynomial(poly):
    # Substitute Q(x,y)=(-y,x) into an arbitrary bivariate polynomial.
    return {(j, i): coefficient * (-1) ** i
            for (i, j), coefficient in poly.items()}


def average_orbit(poly):
    result = {}
    current = dict(poly)
    for _ in range(4):
        for power, coefficient in current.items():
            result[power] = result.get(power, Fraction(0)) + coefficient / 4
        current = rotate_polynomial(current)
    require(current == poly, 'four rotations must be the identity')
    return {power: coefficient for power, coefficient in result.items() if coefficient}


def moment_identities():
    zero = {}
    radial_half = {(2, 0): Fraction(1, 2), (0, 2): Fraction(1, 2)}
    for power, expected in [((1, 0), zero), ((0, 1), zero),
                            ((1, 1), zero), ((2, 0), radial_half),
                            ((0, 2), radial_half)]:
        require(average_orbit({power: Fraction(1)}) == expected,
                ('monomial orbit identity', power))
    # Symbolic equality of degree <=2 polynomials, not testing a few coordinates.
    # The polar integral supplies E[R^2]=2 analytically, so these give mu=0,Sigma=I.


def verify_law(counts, denominator, row, n, p):
    require(sum(counts) == denominator, ('total ordered mass', row, n))
    for hits, count in enumerate(counts):
        expected = comb(n, hits) * p ** hits * (1 - p) ** (n - hits)
        require(Fraction(count, denominator) == expected,
                ('complete hit law', row, n, hits))
    law = [(Fraction(hits, n) / p, Fraction(count, denominator))
           for hits, count in enumerate(counts)]
    mean = sum(value * weight for value, weight in law)
    variance = sum((value - 1) ** 2 * weight for value, weight in law)
    require(mean == 1, ('relative mean', row, n))
    require(variance == (1 - p) / (n * p), ('relative variance', row, n))
    require(Fraction(counts[0], denominator) == (1 - p) ** n,
            ('no hit', row, n))
    for epsilon in [Fraction(1, 4), Fraction(1, 2), Fraction(1), Fraction(2)]:
        tail = sum(weight for value, weight in law if abs(value - 1) > epsilon)
        require(tail <= variance / epsilon ** 2,
                ('Chebyshev', row, n, epsilon))


def brute_fine(labels, n):
    counts = [0] * (n + 1)
    for sample in product(labels, repeat=n):
        # Repeated 0/1 values remain distinct choices in this Cartesian product.
        counts[sum(sample)] += 1
    return counts


def brute_atoms(atoms, row, n):
    # Each atom is a whole angular interval, with an exact integer mass numerator.
    weighted = []
    for mass, hit in atoms:
        numerator = mass * (8 * row)
        require(numerator.denominator == 1, ('atom mass numerator', row))
        weighted.append((numerator.numerator, hit))
    counts = [0] * (n + 1)
    for sample in product(weighted, repeat=n):
        weight, hits = 1, 0
        for numerator, hit in sample:
            weight *= numerator
            hits += hit
        counts[hits] += weight
    return counts


def main():
    moment_identities()
    fine_cases = atom_cases = fine_samples = atom_samples = bounds = 0
    for row in range(1, 129):
        p, atoms, labels = geometry(row)
        q = 1 - p
        require(q ** row >= 1 - row * p == Fraction(1, 2),
                ('union bound block', row))
        for m in range(1, 9):
            # Since 0<q<1, this endpoint is the minimum over 1<=n<=2*row*m.
            require(q ** (2 * row * m) >= (q ** row) ** (2 * m)
                    >= Fraction(1, 4 ** m), ('subsequence lower bound', row, m))
            bounds += 1
        require(q ** (2 * row) >= Fraction(1, 4), ('n=1/p failure', row))
        if row <= 3:
            for n in range(1, 5):
                counts = brute_fine(labels, n)
                verify_law(counts, len(labels) ** n, row, n, p)
                fine_cases += 1
                fine_samples += len(labels) ** n
                independently_weighted = brute_atoms(atoms, row, n)
                require(counts == independently_weighted,
                        ('two independent angular partitions', row, n))
        if row in (1, 2, 3, 5, 17, 128):
            for n in range(1, 6):
                counts = brute_atoms(atoms, row, n)
                verify_law(counts, (8 * row) ** n, row, n, p)
                atom_cases += 1
                atom_samples += len(atoms) ** n
    print('PASS: exact polynomial quarter-turn identities for every linear/quadratic monomial.')
    print('PASS: rows 1..128: measurable-interval partition, half-open endpoints, '
          'rotation invariance, p=1/(2r); 1024 block lower bounds.')
    print(f'PASS: {fine_cases} fine-grid laws, {fine_samples} ordered samples '
          '(r=1..3, n=1..4).')
    print(f'PASS: {atom_cases} weighted-interval laws, {atom_samples} ordered samples '
          '(r=1,2,3,5,17,128; n=1..5).')
    print('PASS: full binomial laws, no-hit probabilities, relative moments, '
          'and Chebyshev tails; continuous Gaussian/KL/limit steps audited analytically.')
    require(bounds == 1024, 'bound coverage')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Exception as error:
        print(f'FAIL: {error}', file=sys.stderr)
        sys.exit(1)
