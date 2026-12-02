"""Independent exact audit of PROOF.md, using the rules in paper.txt.

No solver modules are imported. The game uses labeled positions and the mex
construction uses literal least-eligible searches, not the claimed row formula.
Finite checks cannot certify any assertion about an infinite limit.
"""
from fractions import Fraction
from itertools import permutations
from math import comb


# The 39 positive rows printed on p. 2 of the supplied paper.
PAPER_ROWS = [
    (1, 2, 3), (4, 7, 10), (5, 9, 13), (6, 11, 16),
    (8, 15, 22), (12, 21, 30), (14, 25, 36), (17, 29, 41),
    (18, 31, 44), (19, 34, 49), (20, 37, 53), (23, 42, 61),
    (24, 45, 65), (26, 51, 74), (27, 54, 81), (28, 56, 84),
    (32, 63, 92), (33, 67, 99), (35, 70, 105), (38, 75, 111),
    (39, 78, 117), (40, 80, 120), (43, 85, 127), (46, 89, 132),
    (47, 91, 135), (48, 93, 138), (50, 96, 142), (52, 101, 148),
    (55, 106, 156), (57, 109, 161), (58, 113, 166), (59, 116, 173),
    (60, 118, 176), (62, 121, 180), (64, 125, 186), (66, 128, 190),
    (68, 131, 194), (69, 133, 197), (71, 136, 201),
]


def demand(condition, context):
    if not condition:
        raise AssertionError(context)


def has_move(source, target):
    # All source/target coordinates are nonnegative. Signed subtractions are
    # permitted: the polynomial vanishes iff a component is zero or two agree.
    dx = source[0] - target[0]
    dy = source[1] - target[1]
    dz = source[2] - target[2]
    return (dx + dy + dz > 0 and
            (dx == 0 or dy == 0 or dz == 0 or
             dx == dy or dy == dz or dz == dx))


def check_game():
    losing = []  # All labeled P-positions of strictly smaller total.
    canonical = []
    examined = 0
    for total in range(152):
        layer = []
        for first in range(total + 1):
            for second in range(total - first + 1):
                state = (first, second, total - first - second)
                examined += 1
                if not any(has_move(state, target) for target in losing):
                    layer.append(state)
        # No moves inside a layer because the total must strictly decrease.
        losing.extend(layer)
        orbits = {tuple(sorted(state)) for state in layer}
        for orbit in orbits:
            demand(set(permutations(orbit)) <= set(layer),
                   ('permutation symmetry', total, orbit))
        canonical.extend(sorted(orbits))
    missed = (27, 50, 73)
    alleged = (26, 51, 74)
    expected = [(0, 0, 0)] + PAPER_ROWS[:13] + [missed]
    demand(examined == comb(154, 3), ('coverage', examined))
    demand(canonical == expected, ('P-list', canonical))
    demand(missed in losing and alleged not in losing, 'P/N discrepancy')
    subtraction = tuple(a - b for a, b in zip(alleged, missed))
    demand(subtraction == (-1, 1, 1), subtraction)
    demand(sum(alleged) == 151 and sum(missed) == 150 and
           has_move(alleged, missed), 'counterexample move')
    print('Game: all', examined, 'labeled positions of totals 0..151 checked;')
    print('     ', len(losing), 'labeled /', len(canonical), 'sorted P-positions;')
    print('      (26,51,74) -> (27,50,73), subtraction (-1,1,1), verified.')


def least_missing(values):
    candidate = 0
    while candidate in values:
        candidate += 1
    return candidate


def next_coordinate(previous, occupied, differences):
    candidate = previous + 1
    while candidate in occupied or candidate - previous in differences:
        candidate += 1
    return candidate


def check_mex():
    occupied, differences = {0}, {0}
    rows, heights, offsets, long_gaps = [], [], [], []
    used_collision_coordinates = set()
    collision_count = 0
    case_counts = [0, 0, 0]
    events = []
    for index in range(1, 10001):
        first = least_missing(occupied)
        height = least_missing(differences)
        second = next_coordinate(first, occupied, differences)
        third = next_coordinate(second, occupied, differences)
        row = (first, second, third)
        threshold = first + height
        collision = threshold in occupied
        offset = 0 if not collision else (2 if height + 1 in differences else 1)
        context = ('row', index, row)

        # Check the *old* tails directly as sets, including their provenance.
        coordinate_tail = sorted(v for v in occupied if v >= threshold)
        difference_tail = sorted(v for v in differences if v >= height)
        demand(coordinate_tail == [r[2] for r in rows if r[2] >= threshold],
               ('coordinate-tail provenance', context))
        demand(difference_tail == [v for v in long_gaps if v >= height],
               ('difference-tail provenance', context))
        demand(all(y - x >= 3 for x, y in zip(coordinate_tail, coordinate_tail[1:])),
               ('coordinate-tail spacing', context))
        demand(all(y - x >= 2 for x, y in zip(difference_tail, difference_tail[1:])),
               ('difference-tail spacing', context))

        demand(second == threshold + offset and third == second + height,
               ('row formula', context))
        shorts = {second - first, third - second}
        longest = third - first
        demand(not shorts.intersection(differences) and longest not in differences,
               ('difference freshness', context))
        demand(len(shorts) == 1 + int(collision) and longest > max(shorts),
               ('number of new differences', context))
        demand(not set(row).intersection(occupied) and len(set(row)) == 3,
               ('coordinate freshness', context))
        demand(index <= first <= 3 * index - 2 and
               index <= height <= 3 * index - 2, ('growth', context))

        # Direct counting, not a rank formula or the claimed identities.
        demand(height == index + collision_count + sum(v < height for v in long_gaps),
               ('identity A, differences', context))
        demand(first == index + sum(r[1] < first for r in rows) +
               sum(r[2] < first for r in rows), ('identity A, coordinates', context))
        demand(len({v for v in differences if 0 < v < height}) == height - 1,
               ('difference mex coverage', context))
        demand(len({v for v in occupied if 0 < v < first}) == first - 1,
               ('coordinate mex coverage', context))
        if rows:
            old = rows[-1]
            demand(first >= old[0] + 1 and height >= heights[-1] + offsets[-1] + 1,
                   ('next-mex lower bounds', context))
            demand(threshold >= old[1] + 2 and second >= old[1] + 2 and
                   third >= old[2] + 3 and longest >= long_gaps[-1] + 2,
                   ('separations', context))
        if index <= len(PAPER_ROWS):
            demand(row == PAPER_ROWS[index - 1], ('paper prefix', context))

        if collision:
            demand(threshold not in used_collision_coordinates,
                   ('collision injectivity', context))
            demand(any(r[2] == threshold for r in rows),
                   ('collision hits an old third coordinate', context))
            used_collision_coordinates.add(threshold)
            collision_count += 1
        demand(collision_count <= sum(r[2] <= threshold for r in rows),
               ('finite collision bound', context))
        events.append(int(collision))
        case_counts[offset] += 1
        rows.append(row)
        heights.append(height)
        offsets.append(offset)
        long_gaps.append(longest)
        occupied.update(row)
        differences.update((second - first, third - second, longest))
    demand(len(PAPER_ROWS) == 39, 'number of positive rows printed on p. 2')
    demand(all(case_counts), ('missing finite k case', case_counts))
    # Counts of events 2..N+1 (paper (16)) and 1..N differ by <= 1.
    unshifted = shifted = 0
    for n in range(1, len(events)):
        unshifted += events[n - 1]
        shifted += events[n]
        demand(abs(unshifted - shifted) <= 1, ('index shift', n))
    print('Mex: 10,000 positive rows by literal least-eligible searches;')
    print('     all', len(PAPER_ROWS), 'printed positive paper rows, three k cases',
          case_counts, 'verified;')
    print('     tail invariants, freshness, growth, both counts (A), collision')
    print('     injectivity/bound and the frequency index shift verified at every row.')
    print('     Last row:', rows[-1], '; collisions:', collision_count)


def check_constants():
    f = Fraction
    contraction = f(3, 1) ** 2 / f(9, 2) ** 2 + f(3, 1) ** 2 / f(6, 1) ** 2
    demand(contraction == f(25, 36) and contraction < 1, 'contraction constant')
    supply_ratio = f(9, 2) / 6
    demand(supply_ratio == f(3, 4), 'collision ratio constant')
    demand(f(3, 2) + supply_ratio == f(9, 4) and
           1 < f(3, 2) < f(9, 4) < 4, 'slope interval')
    # Exact algebraic reductions of the two liminf/limsup arguments.
    # For A>=1: (2*A-1)*(u-l)<=0 forces u=l. For the second
    # argument use x/(x+d)<=2/3 and x/(x+2*d)<=1/2 for x<=3,d>=3/2.
    demand(2 * f(1) - 1 > 0 and f(2, 3) ** 2 + f(1, 2) ** 2 == contraction,
           'slope squeeze constants')
    print('Exact rational constants: 25/36 < 1, p <= 3/4, 3/2 <= d <= 9/4.')


def main():
    check_game()
    check_mex()
    check_constants()
    print('PASS: every finite claim checked survived. Infinite convergence and (16)')
    print('remain unproved; no finite prefix is used as a limit certificate.')


if __name__ == '__main__':
    main()
