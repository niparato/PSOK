"""Independent, exact audit of the dice questions in paper.txt, Section 5.

No solver code is imported. Distributions are built by listing elementary
outcomes, not by polynomial multiplication. Run: py -3.12 tools/indep_check.py
Finite tests corroborate, but do not replace, the all-parameter proof review.
"""
from collections import Counter
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
from math import comb, gcd, prod


COUNTS = Counter()


def require(condition, context):
    if not condition:
        raise AssertionError(context)


def primitive(weights):
    weights = tuple(weights)
    require(all(x >= 0 for x in weights) and sum(weights) > 0,
            ("invalid probability weights", weights))
    divisor = gcd(*weights)
    return tuple(x // divisor for x in weights)


def proposed(m, n):
    # Section 5: one die with endpoint weight m and interior weight 2m-1;
    # the remaining dice have only equal endpoint weights.
    special = primitive([m] + [2 * m - 1] * (n - 2) + [m])
    endpoints = (1,) + (0,) * (n - 2) + (1,)
    return (special,) + (endpoints,) * (m - 1)


def elementary_law(dice):
    """Return integer event masses and their common denominator.

    Index i represents the paper's face i+1. Include impossible sums as zeros,
    since those sums still contribute to the paper's objective D.
    """
    denominator = prod(sum(die) for die in dice)
    masses = [0] * (sum(len(die) - 1 for die in dice) + 1)
    faces = [tuple((i, w) for i, w in enumerate(die) if w) for die in dice]
    for outcome in product(*faces):
        masses[sum(i for i, _ in outcome)] += prod(w for _, w in outcome)
    require(sum(masses) == denominator, ("total probability", dice))
    return tuple(masses), denominator


def energy(law):
    masses, denominator = law
    return Fraction(sum(x * x for x in masses), denominator * denominator)


def paper_D(law):
    masses, denominator = law
    uniform = Fraction(1, len(masses))
    return sum((Fraction(x, denominator) - uniform) ** 2 for x in masses)


def integer_height(s, d, m):
    """(2m-1) times w(s/d), with integer boundary values kept separate."""
    j, remainder = divmod(s, d)
    if remainder == 0:
        return m * comb(m, j)
    return (2 * m - 1) * comb(m - 1, j)


def diameter(family):
    return max(((a ^ b).bit_count() for a, b in combinations(family, 2)),
               default=0)


def compression(family, j, i=None):
    # Implement a set transformation literally: move only when the target
    # was absent in the OLD family; do not update membership during the move.
    result = set()
    for vertex in family:
        target = vertex
        if vertex & (1 << j):
            if i is None:
                target = vertex ^ (1 << j)
            elif not vertex & (1 << i):
                target = vertex ^ (1 << j) ^ (1 << i)
        result.add(target if target not in family else vertex)
    return result


def cube_audit():
    for dimension in range(2, 5):
        vertices = tuple(range(1 << dimension))
        operations = [(j, None) for j in range(dimension)]
        operations += [(j, i) for j in range(dimension) for i in range(j)]
        for bound in range(1, dimension, 2):
            maximum = 0
            for size in range(len(vertices) + 1):
                # Visit EVERY family, including inadmissible ones. Check all
                # pairs directly, independently of the claimed induction.
                for members in combinations(vertices, size):
                    COUNTS['cube families'] += 1
                    if diameter(members) > bound:
                        continue
                    maximum = max(maximum, size)
                    family = set(members)
                    for j, i in operations:
                        moved = compression(family, j, i)
                        require(len(moved) == size and diameter(moved) <= bound,
                                ("compression", dimension, bound, family, j, i))
                        COUNTS['compression operations'] += 1
                    # Check termination/closure and the crucial containing
                    # section's diameter drop, not just the final cube bound.
                    while True:
                        for j, i in operations:
                            moved = compression(family, j, i)
                            if moved != family:
                                old_potential = sum(v.bit_count() + sum(
                                    k for k in range(dimension) if v & (1 << k))
                                                    for v in family)
                                new_potential = sum(v.bit_count() + sum(
                                    k for k in range(dimension) if v & (1 << k))
                                                    for v in moved)
                                require(new_potential < old_potential,
                                        ("termination", family, moved))
                                family = moved
                                break
                        else:
                            break
                    high = 1 << (dimension - 1)
                    section = {v ^ high for v in family if v & high}
                    if bound >= 3:
                        require(diameter(section) <= bound - 2,
                                ("section diameter", dimension, bound, family))
                    elif section:
                        require(len(section) <= 1,
                                ("diameter-one section", family))
            predicted = 2 * sum(comb(dimension - 1, k)
                                for k in range((bound + 1) // 2))
            require(maximum == predicted,
                    ("cube maximum", dimension, bound, maximum, predicted))
            print(f"Cube dimension={dimension}, odd diameter={bound}: max={maximum}")


def formula_audit():
    for m in range(2, 11):
        for n in range(2, 13):
            dice = proposed(m, n)
            law = elementary_law(dice)
            masses, denominator = law
            d = n - 1
            length_factor = (n - 2) * (2 * m - 1) + 2 * m
            for s, count in enumerate(masses):
                require(Fraction(count, denominator) == Fraction(
                    integer_height(s, d, m), length_factor * 2 ** (m - 1)),
                    ("candidate coefficient", m, n, s))
            expected_energy = Fraction(
                (2 * m - 1) * comb(2 * m - 2, m - 1),
                length_factor * 4 ** (m - 1))
            require(energy(law) == expected_energy,
                    ("candidate energy", m, n))
            require(paper_D(law) == expected_energy - Fraction(1, m * d + 1),
                    ("minimum formula", m, n))
            if m == 2:
                require(paper_D(law) == Fraction(1, 2 * (2 * n - 1) * (3 * n - 2)),
                        ("paper Theorem 1", n))
            if (m, n) == (3, 5):
                require(dice == ((3, 5, 5, 5, 3), (1, 0, 0, 0, 1),
                                 (1, 0, 0, 0, 1)), "paper's example")
                print("Paper example (m,n)=(3,5): D =", paper_D(law))
            COUNTS['candidate formulas'] += 1


def pair_sums(lower_faces, d):
    # Each bit is an elementary outcome even when the pair is repeated.
    result = Counter()
    for bits in product((0, 1), repeat=len(lower_faces)):
        result[sum(d - t if bit else t
                   for t, bit in zip(lower_faces, bits))] += 1
    return result


def pair_audit():
    # These ranges include every finite reflected-pair case asserted in NOTES.
    # Extra denominators also test rational pairs in the proof's continuous
    # extension, not just the small original die sizes.
    for m in range(3, 8):
        denominators = range(1, 13) if m <= 5 else range(1, 9)
        for d in denominators:
            for lower in combinations_with_replacement(range(d // 2 + 1), m):
                sums = pair_sums(lower, d)
                require(sum(sums.values()) == 2 ** m, ("pair mass", lower))
                require(all(sums[s] == sums[m * d - s] for s in sums),
                        ("pair reflection", m, d, lower))
                value = sum(count * integer_height(s, d, m)
                            for s, count in sums.items())
                threshold = 2 * (2 * m - 1) * sum(
                    comb(m - 1, j) ** 2 for j in range(m))
                require(value >= threshold, ("support inequality", m, d, lower))
                if sum(t != 0 for t in lower) <= 1:
                    require(value == threshold, ("proposed pair equality", m, d, lower))
                if not any(s % d == 0 for s in sums):
                    for k in range(1, (m - 1) // 2 + 1):
                        tail = sum(count for s, count in sums.items() if s < k * d)
                        require(tail <= 2 * sum(comb(m - 1, j) for j in range(k)),
                                ("noninteger tail", m, d, lower, k))
                        COUNTS['tail inequalities'] += 1
                elif any(lower):
                    # Recreate the stated +/-epsilon perturbation with a new
                    # integer denominator. No numerical distances or floats.
                    coordinate = next(i for i, t in enumerate(lower) if t)
                    t = lower[coordinate]
                    distances = [min(s % d, d - s % d) for s in sums if s % d]
                    step = min([t, d - t] + distances)
                    perturbed_values = []
                    for sign in (-1, 1):
                        new_lower = [2 * x for x in lower]
                        new_lower[coordinate] += sign * step
                        new_sums = pair_sums(new_lower, 2 * d)
                        require(all(s % (2 * d) for s in new_sums),
                                ("perturbation hits integer", m, d, lower))
                        new_value = sum(count * integer_height(s, 2 * d, m)
                                        for s, count in new_sums.items())
                        require(new_value >= threshold,
                                ("perturbed inequality", m, d, lower))
                        perturbed_values.append(new_value)
                    require(2 * value >= sum(perturbed_values),
                            ("boundary averaging", m, d, lower))
                    COUNTS['boundary perturbations'] += 1
                COUNTS['reflected-pair tuples'] += 1


def grid_audit():
    for m, n in ((3, 2), (4, 2), (3, 3), (4, 3), (3, 4)):
        target = proposed(m, n)
        target_law = elementary_law(target)
        target_D = paper_D(target_law)
        # Enumerate the entire denominator-three probability simplex, then
        # include the exact proposed dice so that equality is actually tested.
        available = {primitive(weights) for weights in product(range(4), repeat=n)
                     if sum(weights) == 3}
        available.update(target)
        for dice in combinations_with_replacement(sorted(available), m):
            law = elementary_law(dice)
            objective = paper_D(law)
            require(objective == energy(law) - Fraction(1, m * (n - 1) + 1),
                    ("objective reduction", dice))
            require(objective >= target_D, ("better competitor", dice, objective))
            require((objective == target_D) == (dice == tuple(sorted(target))),
                    ("nonunique minimizer", dice, objective))
            if all(a == a[::-1] for a in dice):
                masses, denominator = law
                target_masses, target_denominator = target_law
                inner = Fraction(sum(x * y for x, y in zip(masses, target_masses)),
                                 denominator * target_denominator)
                require(inner >= energy(target_law), ("support on mixtures", dice))
                distance = sum((Fraction(x, denominator) - Fraction(y, target_denominator)) ** 2
                               for x, y in zip(masses, target_masses))
                require(energy(law) >= energy(target_law) + distance,
                        ("squared distance bound", dice))
                COUNTS['symmetric mixture supports'] += 1
            for position in range(m):
                a = dice[position]
                reversed_dice = list(dice)
                reversed_dice[position] = a[::-1]
                reversed_law = elementary_law(reversed_dice)
                averaged_dice = list(dice)
                averaged_dice[position] = tuple(x + y for x, y in zip(a, a[::-1]))
                averaged_law = elementary_law(averaged_dice)
                difference = sum((Fraction(x, law[1]) - Fraction(y, reversed_law[1])) ** 2
                                 for x, y in zip(law[0], reversed_law[0]))
                require(energy(law) == energy(reversed_law),
                        ("reversal invariance", dice, position))
                drop = energy(law) - energy(averaged_law)
                require(4 * drop == difference,
                        ("reflection averaging identity", dice, position))
                require((drop > 0) == (a != a[::-1]),
                        ("strict symmetrization", dice, position))
                COUNTS['single-die symmetrizations'] += 1
            COUNTS['rational dice tuples'] += 1


def main():
    cube_audit()
    formula_audit()
    pair_audit()
    grid_audit()
    print("Exact independent check counts:")
    for label, count in sorted(COUNTS.items()):
        print(f"  {label}: {count}")
    print("PASS: all finite claims tested survived; no floats or solver imports used.")
    print("The unrestricted result still rests on the mathematical proof, not grid sampling.")


if __name__ == '__main__':
    main()
