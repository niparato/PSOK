"""Independent exact audit of the finite claims in PROOF.md.

Derived from the bit-probe model in paper.txt, Section 2. No solver imports,
Monte Carlo, numerical integration, floating point, or external packages.
Passing is evidence for the stated PARTIAL results, not Conjecture 7.1.
Run: py -3.12 tools/indep_check.py
"""
from fractions import Fraction as Rat
from itertools import product, combinations, combinations_with_replacement
from functools import cache
from math import comb


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def finite_ball_optima():
    # Store arbitrary bits on five actual ball points. For each record and
    # query, backward induction minimizes over the next address and BOTH
    # independent continuations. This includes repetitions and early stops.
    sources = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
    queries = tuple((s*a, t*b) for a, b in ((3, 4), (4, 3))
                    for s, t in product((-1, 1), repeat=2))
    require(all(sum(t*t for t in x) <= 1 for x in sources), 'source norms')
    require(all(sum(t*t for t in y) == 25 for y in queries), 'query norms')
    # Exact SSE for numerators of inner products (denominator 5).
    # Use its common integer denominator to speed the exhaustive search.
    leaf_costs = []
    for y in queries:
        targets = [sum(a*b for a, b in zip(x, y)) for x in sources]
        costs = []
        for subset in range(32):
            values = [targets[i] for i in range(5) if subset & (1 << i)]
            if not values:
                costs.append(0)
                continue
            mean = Rat(sum(values), len(values))
            sse = sum((Rat(v)-mean)**2 for v in values)
            require((sse*60).denominator == 1, 'SSE integer scale')
            costs.append(int(sse*60))
        leaf_costs.append(costs)
    # Complementing each column makes its bit at source 0 zero. Sorting
    # columns only renames addresses. Repeated/constant columns remain allowed.
    columns = tuple(mask for mask in range(32) if not mask & 1)
    expected = {(2, 1): Rat(11, 150), (3, 1): Rat(11, 150),
                (3, 2): Rat(1, 250), (4, 1): Rat(11, 150),
                (4, 2): Rat(1, 250), (4, 3): Rat(0)}
    for storage in (2, 3, 4):
        best = [None]*(storage-1)
        record_count = 0
        for record in combinations_with_replacement(columns, storage):
            record_count += 1
            # The only states required are actual subsets of the five sources.
            splits = [[(s & column, s & (31 ^ column)) for column in record]
                      for s in range(32)]
            total = [0]*(storage-1)
            for initial in leaf_costs:
                layer = initial
                for depth in range(storage-1):
                    layer = [min([initial[s]] +
                                 [layer[left]+layer[right] for left, right in splits[s]])
                             for s in range(32)]
                    total[depth] += layer[31]
            for depth, loss in enumerate(total):
                if best[depth] is None or loss < best[depth]:
                    best[depth] = loss
        require(record_count == comb(15+storage, storage), 'record exhaustion')
        for depth, loss in enumerate(best, 1):
            risk = Rat(loss, 60*25*5*8)
            require(risk == expected[storage, depth], 'finite optimum mismatch')
            print(f'  ball support (w,r)=({storage},{depth}): {risk}; '
                  f'{record_count} normalized encoders')
        # A second, explicit tree enumeration, with a different state space,
        # cross-checks backward induction for the nontrivial depth-two case.
        if storage == 3:
            overall = None
            for record in combinations_with_replacement(columns, storage):
                partitions = set()
                for addresses in product(range(storage), repeat=3):
                    leaves = [0]*4
                    for x in range(5):
                        root_reply = (record[addresses[0]] >> x) & 1
                        reply = (record[addresses[1+root_reply]] >> x) & 1
                        leaves[2*root_reply+reply] |= 1 << x
                    partitions.add(tuple(sorted(s for s in leaves if s)))
                loss = sum(min(sum(cost[s] for s in p) for p in partitions)
                           for cost in leaf_costs)
                overall = loss if overall is None else min(overall, loss)
            require(Rat(overall, 60000) == expected[3, 2], 'explicit trees vs DP')


def probe(tree, word, storage, reads):
    # Binary tree nodes in heap order; missing supplied cells raise KeyError.
    node, replies, visited = 0, [], set()
    for _ in range(reads):
        address = tree[node]
        bit = word[address]
        replies.append(bit)
        visited.add(address)
        node = 2*node+1+bit
    for address in range(storage):
        if len(visited) == reads:
            break
        visited.add(address)
    # Padding accesses really read their contents, too.
    label = tuple((address, word[address]) for address in sorted(visited))
    return label, tuple(replies)


def rectangle_channels():
    pair_count = 0
    for storage, reads in ((0, 0), (2, 0), (2, 1), (3, 1),
                           (3, 2), (3, 3), (4, 2)):
        words = tuple(product((0, 1), repeat=storage))
        trees = tuple(product(range(storage), repeat=2**reads-1))
        for size in range(reads, storage+1):
            multiplicity = comb(storage-reads, size-reads)
            supports = {}
            # Compute the source and query factors independently for EVERY
            # possible enlarged label, including empty/impossible rectangles.
            for addresses in combinations(range(storage), size):
                for bits in product((0, 1), repeat=size):
                    label = tuple(zip(addresses, bits))
                    accepted_words = {i for i, word in enumerate(words)
                                      if all(word[a] == b for a, b in label)}
                    accepted_trees = set()
                    for j, tree in enumerate(trees):
                        try:
                            probe(tree, dict(label), storage, reads)
                        except KeyError:
                            continue
                        accepted_trees.add(j)
                    supports[label] = (accepted_words, accepted_trees, set())
            for i, word in enumerate(words):
                for j, tree in enumerate(trees):
                    actual, replies = probe(tree, word, storage, reads)
                    read_set = {a for a, _ in actual}
                    successes = 0
                    for label, (xs, ys, pairs) in supports.items():
                        generated = (i in xs and read_set <= {a for a, _ in label})
                        factorized = i in xs and j in ys
                        require(generated == factorized, 'rectangle kernel')
                        if generated:
                            successes += 1
                            pairs.add((i, j))
                            require(probe(tree, dict(label), storage, reads) ==
                                    (actual, replies), 'superset replay')
                    require(successes == multiplicity, 'uniform supersets')
                    pair_count += 1
            for xs, ys, pairs in supports.values():
                require(pairs == set(product(xs, ys)), 'Cartesian support')
            require(Rat(len(supports), multiplicity) ==
                    Rat(2**size*comb(storage, reads), comb(size, reads)),
                    'effective alphabet')
    print(f'  rectangle factors/replay: {pair_count} word/tree/size cases')


def max_quadratic(c1, c2, low, high):
    candidates = [low, high]
    if c2 < 0:
        stationary = -c1/(2*c2)
        if low <= stationary <= high:
            candidates.append(stationary)
    return max(c1*x+c2*x*x for x in candidates)


def orthant_information():
    # For Gaussian sign partitions, posterior source means are sqrt(a) times
    # sign means, a=2/pi. Query diagonal second moments are 1, off-diagonal
    # moments are a times the products of their signs. Bound the resulting
    # quadratic on the rigorous interval 7/11 < a < 2/3.
    configurations = 0
    for dimension, storage, reads in ((2, 2, 0), (2, 2, 1), (1, 3, 2)):
        signs = tuple(product((-1, 1), repeat=dimension))
        words = tuple(product((0, 1), repeat=storage))
        trees = tuple(product(range(storage), repeat=2**reads-1))
        n = len(signs)
        replay = [[probe(tree, word, storage, reads)[0] for tree in trees]
                  for word in words]
        size = min(2*reads, storage)
        divisor = comb(storage-reads, size-reads)
        effective = Rat(2**size*comb(storage, reads), comb(size, reads))
        information_bound = dimension*(1-effective**(-(2//dimension)))

        @cache
        def contribution(xs, ys):
            mean = [Rat(sum(signs[x][k] for x in xs), len(xs))
                    for k in range(dimension)]
            probability = Rat(len(xs)*len(ys), n*n*divisor)
            diagonal = probability*sum(v*v for v in mean)
            cross = Rat(0)
            for k in range(dimension):
                for l in range(k):
                    cross += probability*2*mean[k]*mean[l]*Rat(
                        sum(signs[y][k]*signs[y][l] for y in ys), len(ys))
            return diagonal, cross

        for encoder in product(range(len(words)), repeat=n):
            for reader in product(range(len(trees)), repeat=n):
                events = {}
                for x, record in enumerate(encoder):
                    for y, tree in enumerate(reader):
                        used = {a for a, _ in replay[record][tree]}
                        for addresses in combinations(range(storage), size):
                            if used <= set(addresses):
                                label = tuple((a, words[record][a]) for a in addresses)
                                events.setdefault(label, set()).add((x, y))
                first = second = Rat(0)
                for pairs in events.values():
                    xs = tuple(sorted({x for x, _ in pairs}))
                    ys = tuple(sorted({y for _, y in pairs}))
                    require(pairs == set(product(xs, ys)), 'orthant rectangles')
                    a, b = contribution(xs, ys)
                    first += a
                    second += b
                require(max_quadratic(first, second, Rat(7, 11), Rat(2, 3)) <=
                        information_bound, 'independence information bound')
                configurations += 1
    print(f'  Gaussian orthant information: {configurations} full encoder/reader pairs')


SIGNS = tuple(product((-1, 1), repeat=2))
BITS = tuple(product((0, 1), repeat=4))
IDENTITY = (Rat(1), Rat(0), Rat(1))


def posterior_matrix(labels):
    # Symmetric 2x2 matrix (xx, xy, yy), in units a=2/pi for Gaussian orthants.
    matrix = [Rat(0)]*3
    for label in set(labels):
        cell = [SIGNS[i] for i, value in enumerate(labels) if value == label]
        sx, sy = map(sum, zip(*cell))
        for j, v in enumerate((sx*sx, sx*sy, sy*sy)):
            matrix[j] += Rat(v, 4*len(cell))
    return tuple(matrix)


def psd(matrix):
    x, y, z = matrix
    return x >= 0 and z >= 0 and x*z >= y*y


def below(left, right):
    return psd(tuple(r-l for l, r in zip(left, right)))


def explained(samples):
    groups = {}
    for label, value in samples:
        groups.setdefault(label, []).append(value)
    return sum((Rat(sum(values)**2, len(values)*len(samples))
                for values in groups.values()), Rat(0))


def packet_and_local_tree_checks():
    packet_count = 0
    # All one-bit and all two-bit functions on two Gaussian signs.
    for width in (1, 2):
        for labels in product(range(2**width), repeat=4):
            matrix = tuple(x/width for x in posterior_matrix(labels))
            require(below(matrix, IDENTITY), 'packet eigenvalue')
            require(matrix[0]+matrix[2] <= 1, 'packet trace certificate')
            for direction in ((2, -1, 3, 5), (-3, 4, 1, -2)):
                # Fresh first packet, then answer-dependent coordinate of an
                # independent block; compute all leaves, not increments.
                samples = []
                for i, u in enumerate(SIGNS):
                    branch = labels[i] % 2
                    for v in SIGNS:
                        samples.append(((labels[i], v[branch]),
                                        sum(a*b for a, b in zip(u+v, direction))))
                observed = explained(samples)
                m = posterior_matrix(labels)
                predicted = (m[0]*direction[0]**2+2*m[1]*direction[0]*direction[1]+
                             m[2]*direction[1]**2+
                             Rat(sum(direction[2+t%2]**2 for t in labels), 4))
                require(observed == predicted, 'fresh adaptive packet increment')
            packet_count += 1
    trees = 0
    for root, refinement in product(BITS, repeat=2):
        entire_record = posterior_matrix(tuple(zip(root, refinement)))
        for continuing in ((), (0,), (1,), (0, 1)):
            transcript = tuple((root[i], refinement[i] if root[i] in continuing else -1)
                               for i in range(4))
            matrix = posterior_matrix(transcript)
            lengths = [1+int(t in continuing) for t in root]
            length = Rat(sum(lengths), 4)
            q = min(lengths)
            efficiency = tuple(x/length for x in matrix)
            require(below(efficiency, IDENTITY), 'expected-length efficiency')
            require(below(matrix, entire_record), 'record dominates tree')
            # Compute the harmonic envelope without inverting singular B.
            for eta in (Rat(1, 4), Rat(1, 2), Rat(3, 4)):
                x, y, z = entire_record
                h, k, l = (1-eta)*x+eta*q, (1-eta)*y, (1-eta)*z+eta*q
                determinant = h*l-k*k
                envelope = ((x*l-y*k)/determinant,
                            (y*h-x*k)/determinant,
                            (z*h-y*k)/determinant)
                require(below(efficiency, envelope), 'common harmonic envelope')
                require(below(envelope, tuple(t/(1-eta) for t in IDENTITY)),
                        'envelope spectral cap')
                require(envelope[0]+envelope[2] <= (x+z)/(eta*q),
                        'envelope trace cap')
            trees += 1
    print(f'  fresh packets: {packet_count}; stopped local trees: {trees}')


def interleaving_checks():
    count = 0
    # Groups B and C occupy the same subspace but only one is visited.
    # Read A, choose B/C, possibly return to A, then possibly return to B/C.
    for f, g, h in product(BITS, repeat=3):
        paths = {}
        for i, j in product(range(4), repeat=2):
            choice = f[i]
            second = (g if choice == 0 else h)[j]
            third = int(SIGNS[i][0] == 1) if second else -1
            fourth = int(SIGNS[j][1] == 1) if third == 0 else -1
            paths[i, j] = (choice, second, third, fourth)
        score_a = [2*x-3*y for x, y in SIGNS]
        score_b = [-x+4*y for x, y in SIGNS]
        actual = explained([(paths[i, j], score_a[i]+score_b[j])
                            for i, j in product(range(4), repeat=2)])
        # Fix each complement separately and compute a full local tree's
        # variance reduction, independently of the martingale calculation.
        local_a = sum(explained([(paths[i, j], score_a[i]) for i in range(4)])
                      for j in range(4))/4
        local_b = sum(explained([(paths[i, j], score_b[j]) for j in range(4)])
                      for i in range(4))/4
        require(actual == local_a+local_b, 'interleaved variance identity')
        count += 1
    print(f'  switching/returning readers: {count}')


def overlap_and_contractions():
    for overlap in (Rat(0), Rat(3, 5), Rat(-5, 13), Rat(4, 5)):
        v = 1-abs(overlap)
        condition = (1+abs(overlap))/v
        inverse_diag = 1/(1-overlap**2)
        inverse_off = -overlap/(1-overlap**2)
        require(inverse_diag+overlap*inverse_off == 1, 'Gram inverse diagonal')
        require(inverse_off+overlap*inverse_diag == 0, 'Gram inverse cross')
        for a in (Rat(0), Rat(7, 11), Rat(2, 3), Rat(1)):
            matrix = (1-(1-a)*v*inverse_diag, -(1-a)*v*inverse_off,
                      1-(1-a)*v*inverse_diag)
            cap = 1-(1-a)/condition
            require(below(matrix, (cap, 0, cap)), 'batch spectral bound')
            require(matrix[0]+abs(matrix[1]) == cap, 'batch top eigenvalue')
            require(matrix[0]-abs(matrix[1]) == a, 'batch bottom eigenvalue')
    # Chord inequality for rational eigenvalue fractions; taking powers
    # removes logarithms. This is a finite test, not the proof of convexity.
    for denominator in range(1, 13):
        for numerator in range(denominator+1):
            for t in (Rat(1, 8), Rat(1, 3), Rat(3, 4)):
                require((1-t*Rat(numerator, denominator))**denominator >=
                        (1-t)**numerator, 'quadratic MGF chord')
    for c, s in ((Rat(3, 5), Rat(4, 5)), (Rat(5, 13), Rat(12, 13))):
        rotation = ((c, -s), (s, c))

        def conjugated(x, y):
            return tuple(tuple(x*rotation[i][0]*rotation[j][0]+
                               y*rotation[i][1]*rotation[j][1] for j in range(2))
                         for i in range(2))

        def observed(matrix):
            samples = []
            for u, query in product(SIGNS, repeat=2):
                first = u[int(query[0] > 0)]
                second = u[0]*u[1] if first > 0 else u[int(query[1] > 0)]
                label = (query, first, second)
                value = sum(u[i]*matrix[i][j]*query[j]
                            for i, j in product(range(2), repeat=2))
                samples.append((label, value))
            groups = {}
            for label, value in samples:
                groups.setdefault(label, []).append(value)
            return {label: (Rat(len(v), 16), Rat(sum(v), len(v)))
                    for label, v in groups.items()}

        signs = tuple(product((-1, 1), repeat=2))
        orthogonal = {}
        for x, y in signs:
            matrix = conjugated(x, y)
            require(all(sum(matrix[k][i]*matrix[k][j] for k in range(2)) == int(i == j)
                        for i, j in product(range(2), repeat=2)), 'orthogonal summands')
            orthogonal[x, y] = observed(matrix)
        for x, y in product((Rat(-1), Rat(-1, 2), Rat(0), Rat(1, 3), Rat(1)), repeat=2):
            weights = {(p, q): (1+p*x)*(1+q*y)/4 for p, q in signs}
            require(sum(weights.values()) == 1 and min(weights.values()) >= 0,
                    'contraction convex weights')
            for label, (probability, mean) in observed(conjugated(x, y)).items():
                require(all(orthogonal[k][label][0] == probability for k in signs),
                        'common observation law')
                require(mean == sum(weights[k]*orthogonal[k][label][1] for k in signs),
                        'conditional score decomposition')
                require(mean**2 <= sum(weights[k]*orthogonal[k][label][1]**2
                                      for k in signs), 'score convexity')
    print('  batch Gram bounds, MGF chords, and contraction decomposition: OK')


def arithmetic_certificates():
    # Integrate explicitly specified rational polynomials on [-1,1].
    def integral(coefficients):
        return sum((Rat(2)*v/(i+1) for i, v in enumerate(coefficients) if i % 2 == 0), Rat(0))
    require(integral([Rat(15, 16), 0, Rat(-15, 8), 0, Rat(15, 16)]) == 1,
            'prior normalization')
    require(integral([0, 0, 15]) == 10, 'prior Fisher information')
    require(integral([0, 0, Rat(15, 16), 0, Rat(-15, 8), 0, Rat(15, 16)]) ==
            Rat(1, 7), 'prior second moment')
    moments = [1]
    for power in range(2, 9, 2):
        moments.append((power-1)*moments[-1])
    require(moments == [1, 1, 3, 15, 105], 'normal moments')
    # Clear denominators in the score covariance identities. A polynomial
    # of degree at most four is determined by five distinct evaluations.
    for rho in map(Rat, (-2, -1, 0, 1, 2)):
        plus, minus = 1+rho, 1-rho
        require((plus**2+minus**2)/2 == 1+rho**2, 'B variance polynomial')
        require((plus**2+minus**2)/2 == 1+rho**2, 'L variance numerator')
        require((plus**2*minus**2) == (1-rho**2)**2, 'L denominator polynomial')
        z = rho*rho
        require((1+z)*(1-z)**2+(1+z)-2*(1-z)**2 ==
                z*(1-z)**2+3*z-z*z, 'B-L variance polynomial')
    for rho in (Rat(-2, 3), Rat(-1, 4), Rat(0), Rat(1, 5), Rat(3, 4)):
        plus, minus = 1+rho, 1-rho
        variances = (2*plus**2, 2*minus**2)
        b_coefficients = (Rat(1, 2), Rat(-1, 2))
        l_coefficients = (1/(2*plus**2), -1/(2*minus**2))
        require(sum(v*b*l for v, b, l in zip(variances, b_coefficients, l_coefficients)) == 1,
                'score-inner-product covariance')
    require(3-11*Rat(1, 4) > 0, 'uniform 7 rho^2 remainder bound')
    require(1+3/Rat(3, 4)**2 <= 7, 'alternative remainder certificate')
    # Long division of x^4(1-x)^4 by 1+x^2, independently by multiplication.
    # Determine coefficients rather than presuppose the pi certificate.
    numerator = [0, 0, 0, 0, 1, -4, 6, -4, 1]
    remainder = list(map(Rat, numerator))
    calculated = [Rat(0)]*7
    for degree in range(8, 1, -1):
        coefficient = remainder[degree]
        calculated[degree-2] = coefficient
        remainder[degree] -= coefficient
        remainder[degree-2] -= coefficient
    require(remainder == [-4]+[0]*8, 'pi integral remainder')
    require(sum(c/Rat(i+1) for i, c in enumerate(calculated)) == Rat(22, 7),
            'pi integral quotient')
    # Positive integrand proves pi<22/7; the diamond gives pi>2.
    a_lower = Rat(7, 11)
    require(2*a_lower-1-Rat(2, 3)*a_lower**2 == Rat(1, 363), 'local tree minimum')
    require(2-Rat(4, 3) > 0, 'monotonicity of local tree certificate')
    for a in (Rat(7, 11), Rat(2, 3), Rat(1)):
        for p in (Rat(0), Rat(1, 4), a, Rat(1)):
            gap = 2*a-a*p-1+p**3/(3*a)
            minimum = 2*a-1-Rat(2, 3)*a*a
            require(gap-minimum == (p-a)**2*(p+2*a)/(3*a),
                    'local stopping polynomial factorization')
    require(Rat(1, 4)-Rat(1, 6) == Rat(1, 12), 'density residual integral')
    require(Rat(1, 2) < Rat(5, 7)**2, 'sqrt(1/2) certificate')
    require(Rat(1, 257) < Rat(1, 16)**2, 'sqrt(1/257) certificate')
    require((Rat(5, 7)+Rat(1, 16))**2 < Rat(7, 11), 'q=2 overlap example')
    require(2*16**16 < 2**16*15**15, 'strict fixed-rate comparison example')
    for storage in range(49):
        for reads in range(storage+1):
            counts = [Rat(2**k*comb(storage, k), comb(storage-reads, k-reads))
                      for k in range(reads, storage+1)]
            require(all(value == Rat(2**k*comb(storage, reads), comb(k, reads))
                        for k, value in zip(range(reads, storage+1), counts)),
                    'binomial superset identity')
            require(counts[min(2*reads, storage)-reads] == min(counts),
                    'optimal superset size')
            for k in range(reads, storage):
                require(counts[k+1-reads]/counts[k-reads] == Rat(2*(k+1-reads), k+1),
                        'successive effective-count ratio')
            if storage and 0 < reads < storage:
                masses = [comb(storage, j)*reads**j*(storage-reads)**(storage-j)
                          for j in range(storage+1)]
                require(sum(masses) == storage**storage, 'binomial normalization')
                require(masses[reads] == max(masses), 'mode at read budget')
                require(masses[reads] <= storage**storage <= (storage+1)*masses[reads],
                        'entropy mode bounds')
            if reads:
                require(sum(comb(storage, j) for j in range(reads+1))*reads**reads*
                        storage**(storage-reads) <= (storage+reads)**storage,
                        'batch count bound')
    print('  exact prior/moment/score/density/binomial/rate certificates: OK')


def main():
    print('Independent exact review checks (partial results only)')
    arithmetic_certificates()
    finite_ball_optima()
    rectangle_channels()
    orthant_information()
    packet_and_local_tree_checks()
    interleaving_checks()
    overlap_and_contractions()
    print('PASS: all finite claims and exact algebra checks survived.')
    print('NOT established computationally: arbitrary measurable Gaussian inequalities,')
    print('ordered asymptotic limits, or the unrestricted pi/4 conjecture.')


if __name__ == '__main__':
    main()
