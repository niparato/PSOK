"""Independent exact review checks for the Fibonacci dice-sum claim.

Only standard-library integers and Fraction are used.  No solver code is read or
imported.  The starting state is 0, rolls are independent and uniform on 1..s,
and the target set is the set of positive Fibonacci numbers.
"""
from collections import Counter
from fractions import Fraction


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def composition_probability(total, sides):
    """Enumerate compositions by placing cuts between total unit marks.

    Each composition with t parts is one successful t-roll prefix.  These
    cylinders are disjoint since all rolls are positive.
    """
    if total == 0:
        return Fraction(1)
    lengths = Counter()
    for mask in range(1 << (total - 1)):
        previous = 0
        parts = []
        for cut in range(1, total):
            if mask & (1 << (cut - 1)):
                parts.append(cut - previous)
                previous = cut
        parts.append(total - previous)
        if max(parts) <= sides:
            lengths[len(parts)] += 1
    return sum((Fraction(count, sides ** t) for t, count in lengths.items()),
               Fraction(0))


def unrestricted_flow(sides, maximum):
    """Send probability forward along all outgoing roll edges, with no targets."""
    mass = [Fraction(0) for _ in range(maximum + 1)]
    mass[0] = Fraction(1)
    for position in range(maximum):
        edge = mass[position] / sides
        for roll in range(1, sides + 1):
            if position + roll <= maximum:
                mass[position + roll] += edge
    return mass


def stopped_words(sides, cutoff, targets):
    """Brute-force every stopped roll word, without merging any histories.

    Stop at the first target or when the sum exceeds cutoff.  Integer counts
    by length give exact probabilities, including all possible lengths.
    """
    hits = Counter()
    misses = Counter()
    stack = [(0, 0)]
    while stack:
        position, length = stack.pop()
        if position > cutoff:
            misses[length] += 1
        elif position in targets:
            hits[length] += 1
        else:
            for roll in range(1, sides + 1):
                stack.append((position + roll, length + 1))
    hit_probability = sum((Fraction(n, sides ** t) for t, n in hits.items()),
                          Fraction(0))
    miss_probability = sum((Fraction(n, sides ** t) for t, n in misses.items()),
                           Fraction(0))
    duration = sum((Fraction(t * n, sides ** t)
                    for counts in (hits, misses) for t, n in counts.items()),
                   Fraction(0))
    require(hit_probability + miss_probability == 1,
            f"stopped words do not partition the sample space: {sides}, {cutoff}")
    return miss_probability, duration, sum(hits.values()) + sum(misses.values())


def absorbing_flow(sides, cutoff, targets):
    """Forward mass ledger with absorption at targets and beyond the cutoff."""
    mass = [Fraction(0) for _ in range(cutoff + sides + 1)]
    mass[0] = Fraction(1)
    hits = Fraction(0)
    duration = Fraction(0)
    for position in range(cutoff + 1):
        if position in targets:
            hits += mass[position]
        else:
            duration += mass[position]  # one roll from every live visit
            edge = mass[position] / sides
            for roll in range(1, sides + 1):
                mass[position + roll] += edge
    crossing = {position: mass[position]
                for position in range(cutoff + 1, cutoff + sides + 1)}
    survival = sum(crossing.values(), Fraction(0))
    require(hits + survival == 1, "mass lost in absorbing flow")
    return survival, duration, crossing


def paper_backward(sides, cutoff, targets):
    """Equations (3), B=0, and (4), replacing 6 by the number of faces."""
    survival = {x: Fraction(1) for x in range(cutoff + 1, cutoff + sides + 1)}
    duration = {x: Fraction(0) for x in range(cutoff + 1, cutoff + sides + 1)}
    for position in range(cutoff, -1, -1):
        if position in targets:
            survival[position] = duration[position] = Fraction(0)
        else:
            survival[position] = sum((survival[position + roll]
                                      for roll in range(1, sides + 1)),
                                     Fraction(0)) / sides
            duration[position] = 1 + sum((duration[position + roll]
                                         for roll in range(1, sides + 1)),
                                        Fraction(0)) / sides
    return survival[0], duration[0]


def check_rounding(multiplier, denominator, rounded, scale):
    """Certify nearest rounding for multiplier*phi/denominator by squaring."""
    lower = rounded - Fraction(1, 2 * scale)
    upper = rounded + Fraction(1, 2 * scale)
    root_lower = 2 * denominator * lower / multiplier - 1
    root_upper = 2 * denominator * upper / multiplier - 1
    require(0 < root_lower < root_upper and root_lower ** 2 < 5 < root_upper ** 2,
            "quoted decimal rounding is wrong")


def main():
    fibonacci = [0, 1]
    for _ in range(14):
        fibonacci.append(fibonacci[-1] + fibonacci[-2])
    targets = set(fibonacci[1:])
    require(0 not in targets and sorted(x for x in targets if x <= 21)
            == [1, 2, 3, 5, 8, 13, 21], "positive Fibonacci targets")
    require(fibonacci[7:11] == [13, 21, 34, 55], "Fibonacci base values")
    maximum = fibonacci[15]
    hit = {s: unrestricted_flow(s, maximum) for s in (4, 6)}

    # Independently enumerate every composition for each seed and earlier entry.
    expected = {4: (7, (6665, 26925, 102625, 418661)),
                6: (1, (1, 7, 49, 343, 2401, 16807))}
    compositions_checked = 0
    for sides, (start, numerators) in expected.items():
        end = start + len(numerators) - 1
        for distance in range(end + 1):
            require(composition_probability(distance, sides) == hit[sides][distance],
                    f"composition/flow mismatch: {sides}, {distance}")
            compositions_checked += 1
        for distance, numerator in enumerate(numerators, start):
            require(hit[sides][distance] == Fraction(numerator, sides ** distance),
                    f"seed table mismatch: {sides}, {distance}")
        # Test all computed entries, not just the window that proves induction.
        for distance in range(start, maximum + 1):
            bound_ok = (hit[sides][distance] >= Fraction(25, 64) if sides == 4
                        else hit[sides][distance] <= Fraction(4, 11))
            require(bound_ok, f"one-target bound fails: {sides}, {distance}")
        for distance in range(1, maximum + 1):
            predecessors = (hit[sides][distance - roll] if distance >= roll
                            else Fraction(0) for roll in range(1, sides + 1))
            require(hit[sides][distance] == sum(predecessors, Fraction(0)) / sides,
                    "forward flow does not satisfy the first-roll identity")
    print(f"PASS: {compositions_checked} composition enumerations; both seed tables; "
          f"one-target bounds through distance {maximum}.")

    words = 0
    for sides in (4, 6):
        for cutoff in sorted(x for x in targets if x <= 21):
            brute_survival, brute_duration, count = stopped_words(sides, cutoff, targets)
            flow_survival, flow_duration, _ = absorbing_flow(sides, cutoff, targets)
            backward = paper_backward(sides, cutoff, targets)
            require((brute_survival, brute_duration) == backward
                    == (flow_survival, flow_duration),
                    f"small stopped process mismatch: {sides}, {cutoff}")
            words += count
    print(f"PASS: {words} exhaustive stopped words at all Fibonacci cutoffs <=21, "
          "agreeing with forward flow and the paper's backward equations.")

    upper_miss = 1 - Fraction(25, 64)
    lower_miss = 1 - Fraction(4, 11)
    require((upper_miss, lower_miss) == (Fraction(39, 64), Fraction(7, 11)),
            "miss probabilities")
    base_survival = {}
    for sides in (4, 6):
        ledgers = {}
        for k in range(8, 16):
            cutoff = fibonacci[k]
            ledgers[k] = absorbing_flow(sides, cutoff, targets)
            require(ledgers[k][:2] == paper_backward(sides, cutoff, targets),
                    "large cutoff forward/backward mismatch")
        base_survival[sides] = ledgers[8][0]
        for k in range(8, 15):
            current, following = fibonacci[k:k + 2]
            gap = following - current
            require(gap == fibonacci[k - 1] and gap >= 13, "gap identity/base")
            require(gap - (sides - 1) >= 8, "crossing-distance minimum")
            # Include every possible crossing position, even zero-mass ones.
            for overshoot in range(sides):
                distance = following - (current + overshoot)
                miss = 1 - hit[sides][distance]
                require(miss <= upper_miss if sides == 4 else miss >= lower_miss,
                        "conditional bound fails at an overshoot")
            p, _, distribution = ledgers[k]
            require(distribution[current + sides] == 0,
                    "surviving crossing exceeds the maximum overshoot")
            conditioned = sum((mass * (1 - hit[sides][following - position])
                               for position, mass in distribution.items()), Fraction(0))
            p_next = ledgers[k + 1][0]
            require(conditioned == p_next, "crossing-conditioning identity fails")
            require(p_next <= upper_miss * p if sides == 4
                    else p_next >= lower_miss * p, "one-step survival bound")
        for k in range(8, 16):
            p = ledgers[k][0]
            require(p <= upper_miss ** (k - 8) if sides == 4 else
                    p >= ledgers[8][0] * lower_miss ** (k - 8),
                    "iterated survival bound")
    print("PASS: exact survival and every crossing overshoot for k=8..14; "
          "iterated survival bounds through F_15=610.")

    position = 0
    for roll, expected_sum in zip((4, 6, 6, 6), (4, 10, 16, 22)):
        require(1 <= roll <= 6, "invalid six-sided prefix")
        position += roll
        require(position == expected_sum and position not in targets,
                "six-sided prefix hits a target")
    require(position > fibonacci[8] and base_survival[6] >= Fraction(1, 6 ** 4),
            "six-sided positive survival certificate")

    r, a = Fraction(13, 8), Fraction(8, 5)
    first_gap = fibonacci[9] - fibonacci[8]
    second_gap = fibonacci[10] - fibonacci[9]
    require(first_gap == 13 and second_gap == 21 and second_gap <= first_gap * r,
            "upper geometric bases")
    require(r ** 2 >= r + 1 and r * upper_miss == Fraction(507, 512) < 1,
            "upper geometric induction/ratio")
    upper_mean = fibonacci[8] + first_gap / (1 - r * upper_miss)
    require(upper_mean == Fraction(6761, 5), "claimed upper mean bound")
    require(fibonacci[9] >= fibonacci[8] * a and 1 + a >= a ** 2,
            "lower geometric bases/induction")
    require(a * lower_miss == Fraction(56, 55) > 1, "divergent lower ratio")
    require(Fraction(fibonacci[8], 6) * Fraction(1, 6 ** 4) == Fraction(21, 6 ** 5),
            "lower mean coefficient")
    for j in range(101):
        # Check both geometric growth comparisons well beyond the probability tests.
        k = 8 + j
        while len(fibonacci) <= k + 1:
            fibonacci.append(fibonacci[-1] + fibonacci[-2])
        require(fibonacci[k + 1] - fibonacci[k] <= first_gap * r ** j,
                "upper Fibonacci growth")
        require(fibonacci[k] >= 21 * a ** j, "lower Fibonacci growth")
    check_rounding(3, 5, Fraction(9708, 10000), 10000)
    check_rounding(5, 7, Fraction(11557, 10000), 10000)
    require(Fraction(9708, 10000) + Fraction(1, 20000) < 1
            < Fraction(11557, 10000) - Fraction(1, 20000), "quoted ratio signs")
    print("PASS: surviving six-sided prefix, all rational constants, Fibonacci "
          "growth bases (and 101 instances), and both quoted decimal roundings.")
    print(f"Four-sided mean upper bound: {upper_mean}; upper ratio: 507/512.")
    print("Six-sided mean lower bound: (21/6^5)*(56/55)^j, unbounded as j grows.")
    print("ALL CHECKS PASSED. Infinite-window and expectation arguments still require "
          "the mathematical proof, reviewed separately in REVIEW.md.")


if __name__ == "__main__":
    main()
