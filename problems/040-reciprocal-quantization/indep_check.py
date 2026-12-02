"""Independent exact audit of PROOF.md, using the measure in paper.txt.

No imports from the solver's checker. Block errors are computed from assigned
squared distances to the conditional mean, not from a moment-subtraction table.
The infinite and uniform-in-n arguments still require the written proof.
"""
from fractions import Fraction
from itertools import product

Q = Fraction


def insist(condition, description):
    if not condition:
        raise AssertionError(description)


def mass(offset):
    # Original atom mass 2^(-k), multiplied by 2^n, where k=n+offset.
    return Q(1, 2 ** offset) if offset >= 0 else Q(2 ** (-offset))


def block_data(points, weights):
    """Definitions of Av and Er, applied directly to every finite interval."""
    errors, means = {}, {}
    for left in range(len(points)):
        for right in range(left + 1, len(points) + 1):
            indices = range(left, right)
            total = sum((weights[i] for i in indices), Q(0))
            mean = sum((weights[i] * points[i] for i in indices), Q(0)) / total
            means[left, right] = mean
            errors[left, right] = sum(
                (weights[i] * (points[i] - mean) ** 2 for i in indices), Q(0)
            )
    return errors, means


def endpoints(size, cells, start=0):
    """All compositions of an interval into exactly cells nonempty intervals."""
    if cells == 1:
        yield (size,)
    else:
        for end in range(start + 1, size - cells + 2):
            for rest in endpoints(size, cells - 1, end):
                yield (end,) + rest


def partition_error(errors, ends):
    return sum((errors[a, b] for a, b in zip((0,) + ends, ends)), Q(0))


def cut_labels(ends, offsets):
    return tuple(offsets[end - 1] for end in ends[:-1])


def geometric_constants():
    # Exact omitted sums for j > h under Pr(J=j)=2^(-j-1).
    # These polynomial tail formulas satisfy the one-step summation recurrence;
    # their limits are zero. Check that polynomial identity on >=3 points.
    def remainder(h):
        return (Q(1, 2 ** (h + 1)), Q(h + 2, 2 ** (h + 1)),
                Q(h * h + 4 * h + 6, 2 ** (h + 1)))

    for h in range(33):
        tails = remainder(h)
        next_tails = remainder(h + 1)
        for degree in range(3):
            insist(tails[degree] - next_tails[degree]
                   == Q((h + 1) ** degree, 2 ** (h + 2)),
                   'geometric tail recurrence')
            finite_sum = sum((Q(j ** degree, 2 ** (j + 1))
                              for j in range(h + 1)), Q(0))
            insist(finite_sum + tails[degree] == (1, 1, 3)[degree],
                   'geometric moment including the exact omitted tail')
    insist(Q(3) - Q(1) ** 2 == 2, 'conditional offset variance')
    for j, expected in [(-3, Q(8, 3)), (-2, Q(4, 3)),
                        (-1, Q(2, 3)), (0, Q(1, 3))]:
        e, _ = block_data([Q(0), Q(1)], [mass(j), mass(j + 1)])
        insist(e[0, 2] == expected, 'two-atom merge coefficient')
    insist(2 * mass(1) == 1 and 2 * mass(2) == Q(1, 2), 'tail masses')
    insist(Q(2, 3) + 2 == Q(8, 3), 'candidate cost majorant')
    insist(Q(4, 3) - Q(2, 3) + Q(1, 3) == 1, 'pair-change majorant')
    insist(Q(1, 2) * Q(1, 2) / 1 * (1 + 1) ** 2 == 1,
           'tail saving majorant')
    print('PASS: geometric moments, tail masses, pair and merge constants.')


def finite_certificate():
    offsets = list(range(-2, 14))
    weights = [mass(j) for j in offsets]
    errors, _ = block_data(list(map(Q, offsets)), weights)
    # Also independently test the pairwise identity for every block used here.
    for (a, b), error in errors.items():
        pair_sum = sum((weights[i] * weights[j] * (offsets[i] - offsets[j]) ** 2
                        for i in range(a, b) for j in range(i + 1, b)), Q(0))
        insist(error * sum(weights[a:b], Q(0)) == pair_sum, 'pairwise cost identity')
    excluded = {(-2, 0), (-1, 1)}
    expected = {
        0: (Q(4286447617, 268431360), ()),
        1: (Q(356270081, 67104768), (-1,)),
        2: (Q(483656725, 176074752), (-1, 2)),
    }
    ratio = Q(2000 * 2001, 2013 * 2014)
    total_count = 0
    for cells in range(1, 4):
        rows = []
        for ends in endpoints(len(offsets), cells):
            total_count += 1
            labels = cut_labels(ends, offsets)
            if labels not in excluded:
                rows.append((partition_error(errors, ends), labels))
        minimum = min(rows)
        insist(minimum == expected[cells - 1], 'claimed certificate minimum')
        insist(sum(value == minimum[0] for value, _ in rows) == 1,
               'unique table minimizer')
        margin = minimum[0] * ratio ** 2 - Q(8, 3)
        insist(margin > 0, 'uniform exclusion margin')
        print(f'PASS: {cells - 1} cuts: minimum {minimum}; scaled margin {margin}.')
    insist(total_count == 121, 'complete enumeration count, including both exceptions')
    print('PASS: all 121 window partitions (119 nonexceptional) checked.')


def reciprocal_residual(n):
    offsets = list(range(-2, 49))
    points = [Q(1, n + j) for j in offsets]
    weights = [mass(j) for j in offsets]
    errors, means = block_data(points, weights)
    proposed = (1, 3, len(points))
    trial = partition_error(errors, proposed)
    # Extend using the old last mean: omitted mass is 2^-48 and both
    # data and old mean are in [0,1/(n-2)]. No renormalization is used.
    omitted_mass = Q(1, 2 ** 48)
    allowance = omitted_mass * Q(1, n - 2) ** 2
    rivals = []
    count = 0
    for cells in range(1, 4):
        for ends in endpoints(len(points), cells):
            count += 1
            if ends != proposed:
                rivals.append((partition_error(errors, ends), cut_labels(ends, offsets)))
    rival = min(rivals)
    insist(count == 1276, 'complete reciprocal partition enumeration')
    insist(trial + allowance < rival[0], 'reciprocal rivals including omitted-tail allowance')
    centers = [means[a, b] for a, b in zip((0,) + proposed, proposed)]
    nearest_cost = sum((weight * min((x - c) ** 2 for c in centers)
                        for x, weight in zip(points, weights)), Q(0))
    insist(nearest_cost == trial, 'truncated candidate assignments really are Voronoi')

    # Enclose the actual infinite tail mean (total scaled mass is exactly 1).
    lower_mean = sum((weights[i] * points[i] for i in range(3, len(points))), Q(0))
    upper_mean = lower_mean + omitted_mass * Q(1, n + 49)
    pair_mean = means[1, 3]
    insist(0 < lower_mean <= upper_mean < points[3], 'infinite tail mean enclosure')
    insist(2 * points[2] > pair_mean + upper_mean, 'atom n stays in the pair')
    insist(2 * points[3] < pair_mean + lower_mean, 'all later atoms stay in the tail')
    insist(2 * points[1] < points[0] + pair_mean, 'atom n-1 stays in the pair')
    insist(2 * points[0] > points[0] + pair_mean, 'atom n-2 stays singleton')
    d = lambda k: Q(1, k * (k + 1))
    change = Q(4, 3) * d(n - 2) ** 2 - Q(2, 3) * d(n - 1) ** 2 + Q(1, 3) * d(n) ** 2
    insist(change > d(n + 1) ** 2, 'strict exceptional-competitor comparison')
    insist(d(n + 12) / d(n - 1) >= Q(2000 * 2001, 2013 * 2014), 'gap scale')
    print(f'PASS: n={n}: all 1276 residual partitions; nearest rival {rival[1]}; '
          'strict tail-certified separation and infinite-mean Voronoi bounds.')


def triangle_identities():
    # Encode a point as (u,v) meaning (u,sqrt(3)*v), so no irrational
    # approximation enters squared Euclidean distances.
    def projection(side, t):
        return ((3 + t) / 4, (1 - t) / 4) if side == 1 else (t / 4, t / 4)

    grid = (Q(-1), Q(0), Q(1))
    for side in (1, 2):
        for x, t in product(grid, repeat=2):
            u, v = projection(side, t)
            actual = (x - u) ** 2 + 3 * v ** 2
            base = Q(3, 4) * ((1 - x) ** 2 if side == 1 else x ** 2)
            insist(actual == (x - t) ** 2 / 4 + base, 'completed-square identity')
        # Both expressions have degree at most two in each variable, so a
        # 3-by-3 exact grid certifies their polynomial identity for all reals.
        for t in (Q(0), Q(1)):
            u, v = projection(side, t)
            insist(0 <= u <= 1 and v >= 0, 'projected endpoints lie on segments')
            insist(v == (1 - u if side == 1 else u), 'correct supporting line')
    for x in (Q(0), Q(1, 3), Q(1, 2), Q(1)):
        difference = Q(3, 4) * ((1 - x) ** 2 - x ** 2)
        insist(difference == Q(3, 4) * (1 - 2 * x), 'nearer side and tie at 1/2')
    insist(projection(1, Q(1)) == (1, 0), 'required center at B')
    insist(projection(1, Q(1, 2)) != projection(2, Q(1, 2)), 'two distinct half-atom choices')
    print('PASS: triangle distance identities, segment feasibility and half-atom tie (all exact).')


def main():
    geometric_constants()
    finite_certificate()
    for n in (2001, 2002):
        reciprocal_residual(n)
    triangle_identities()
    print('PASS: every finite/computational claim survived. Uniform and infinite steps audited in REVIEW.md.')


if __name__ == '__main__':
    main()
