"""Independent exact review checks, using checker distances rather than counts.

Rules: choose one occupied point, move its checker towards zero by the roll,
with an oversize bearoff allowed only from the highest occupied point. Empty
positions absorb subsequent rolls. One fair die has faces 1 and 2.
No solver code is imported or executed. Run with py -3.12 tools/indep_check.py.
"""

from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb


FACES = (1, 2)


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def successors(position, face):
    """Enumerate legal moves directly on a sorted multiset of distances."""
    if not position:
        return frozenset({()})
    outcomes = set()
    for index, distance in enumerate(position):
        if distance < face and distance != position[-1]:
            continue  # Cannot use an oversize roll on a lower checker.
        remaining = list(position)
        remaining.pop(index)
        if distance > face:
            remaining.append(distance - face)
        outcomes.add(tuple(sorted(remaining)))
    require(bool(outcomes), ("no legal move", position, face))
    return frozenset(outcomes)


def greedy_move(position, face):
    options = successors(position, face)
    bearoffs = [next_position for next_position in options
                if len(next_position) < len(position)]
    if bearoffs:
        require(len(bearoffs) == 1, ("ambiguous bearoff", position, face))
        return bearoffs[0]
    require(len(options) == 1, ("ambiguous non-bearoff", position, face))
    return next(iter(options))


def claimed_value(position):
    # Only this function transcribes the claimed answer, not the calculation
    # of the independently optimized expectation below.
    count, distance = len(position), sum(position)
    answer = Fraction(count)
    for t in range(count, distance):
        answer += Fraction(sum(comb(t, j) for j in range(distance - t)), 1 << t)
    return answer


def positions_through(limit):
    # Ascending total distance is a topological order for all legal moves.
    for distance in range(limit + 1):
        for twos in range(distance // 2 + 1):
            ones = distance - 2 * twos
            yield (1,) * ones + (2,) * twos


def check_roll_lists(limit):
    boards = lists = prefixes = 0
    for position in positions_through(limit):
        boards += 1
        count, distance = len(position), sum(position)
        finishing_counts = Counter()
        # Full-length lists contain every shorter ordered list as a prefix.
        # Branch over ALL legal decisions at each roll, not just greedy ones.
        for rolls in product(FACES, repeat=distance):
            lists += 1
            reachable = {position}
            greedy = position
            first_finish = 0 if not position else None
            face_sum = 0
            twos = 0
            for t in range(distance + 1):
                prefixes += 1
                predicted = t >= count and face_sum >= distance
                require((not greedy) == predicted,
                        ("greedy capacity", position, rolls, t, greedy))
                require((() in reachable) == predicted,
                        ("arbitrary-play capacity", position, rolls, t, reachable))
                # Independently count two-faces, so both forms of (1) are tested.
                require(face_sum == t + twos, ("face count", rolls, t))
                if not greedy and first_finish is None:
                    first_finish = t
                if t == distance:
                    break
                face = rolls[t]
                reachable = {target for current in reachable
                             for target in successors(current, face)}
                greedy = greedy_move(greedy, face)
                face_sum += face
                twos += int(face == 2)
            require(first_finish is not None, ("did not finish", position, rolls))
            finishing_counts[first_finish] += 1
        denominator = 1 << distance
        require(sum(finishing_counts.values()) == denominator,
                ("sample space", position))
        direct_mean = Fraction(sum(t * frequency for t, frequency
                                   in finishing_counts.items()), denominator)
        require(direct_mean == claimed_value(position),
                ("enumerated expectation", position, direct_mean,
                 claimed_value(position)))
        for t in range(distance + 1):
            direct_tail = Fraction(sum(frequency for finish, frequency
                                       in finishing_counts.items() if finish > t),
                                   denominator)
            if t < count:
                predicted_tail = Fraction(1)
            elif t >= distance:
                predicted_tail = Fraction(0)
            else:
                predicted_tail = Fraction(sum(comb(t, j)
                                              for j in range(distance - t)), 1 << t)
            require(direct_tail == predicted_tail,
                    ("finishing-time tail", position, t, direct_tail, predicted_tail))
    return boards, lists, prefixes


def check_expectations(limit):
    optimal = {(): Fraction(0)}
    greedy_expectation = {(): Fraction(0)}
    boards = decisions = boundaries = 0
    for position in positions_through(limit):
        boards += 1
        if position:
            best_sum = Fraction(0)
            greedy_sum = Fraction(0)
            for face in FACES:
                options = successors(position, face)
                for target in options:
                    require(sum(target) < sum(position),
                            ("non-decreasing distance", position, face, target))
                best = min(optimal[target] for target in options)
                chosen = greedy_move(position, face)
                require(optimal[chosen] == best,
                        ("greedy not optimal", position, face, options))
                best_sum += best
                greedy_sum += greedy_expectation[chosen]
                decisions += 1
            optimal[position] = Fraction(1) + best_sum / 2
            greedy_expectation[position] = Fraction(1) + greedy_sum / 2
        value = optimal[position]
        require(value == claimed_value(position),
                ("optimized expectation", position, value, claimed_value(position)))
        require(value == greedy_expectation[position],
                ("greedy expectation", position))
        require(len(position) <= value <= sum(position),
                ("expectation bounds", position, value))
        if 2 not in position:
            boundaries += 1
            require(value == len(position), ("one-point boundary", position, value))
    require(optimal[(2,)] == Fraction(3, 2), "E(0,1)")
    require(optimal[(1, 2)] == Fraction(9, 4), "E(1,1)")
    require(optimal[()] == 0, "E(0,0)")
    return boards, decisions, boundaries


def main():
    boards, lists, prefixes = check_roll_lists(8)
    print(f"PASS: distance <= 8: {boards} boards, {lists} complete roll lists, "
          f"{prefixes} prefix checks (with repetitions).")
    print("PASS: all legal-choice reachability, greedy completion, both capacity "
          "conditions, exact stopping-time distributions and direct means.")
    boards, decisions, boundaries = check_expectations(64)
    print(f"PASS: distance <= 64: {boards} boards, {decisions} roll decisions; "
          "exact independent optimal and greedy expectations equal the formula.")
    print(f"PASS: {boundaries} one-point/empty boundaries, both stated examples "
          "and expectation bounds. This includes the claimed distance <= 32 checks.")
    print("All independent finite checks passed. Finite tests do not prove the "
          "unbounded theorem; see REVIEW.md for the proof audit.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"FAIL: {type(error).__name__}: {error}")
        raise
