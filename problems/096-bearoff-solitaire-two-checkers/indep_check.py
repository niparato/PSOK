"""Independent exact audit of the r=2 claims; run: py -3.12 indep_check.py.

We check the four explicit rule settings in SOLUTION.md.  The public Sulam
source (https://sites.math.rutgers.edu/~zeilberg/tokhniot/Sulam), procedures
Moves, EL and BestMove, implements early bearoff with usual oversize and
minimizes expected duration.  SOLUTION.md proves equality of states and
recurrences; this audit does not run that package.  States here are multisets
of positive distances (off checkers are absent).  No solver code is imported
or read.
"""
from fractions import Fraction
from functools import cache
from itertools import combinations_with_replacement, product


BOUND = 40
PATH_TOTAL = 10


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def state_of(a, b):
    return tuple(sorted(d for d in (a, b) if d > 0))


def successors(position, face, home, any_overshoot):
    """Enumerate moves directly by occupied distance, not by a proposed policy.

    home=True means no removal until every live checker is at distance <=2.
    Otherwise early removal is permitted.  A larger-than-needed roll removes
    only a furthest checker unless any_overshoot=True.
    """
    result = {}
    for distance in set(position):
        if distance <= face:
            if home and position[-1] > 2:
                continue
            if distance < face and not any_overshoot:
                if distance != position[-1]:
                    continue
            landing = 0
        else:
            landing = distance - face
        remaining = list(position)
        remaining.remove(distance)
        if landing:
            remaining.append(landing)
        result[distance] = tuple(sorted(remaining))
    return result


def selected_distance(position, face, home):
    if home and len(position) == 2 and position[0] == 1 and position[1] >= 4:
        return position[1]
    odd = [d for d in position if d % 2]
    if face == 1 and len(odd) == 1:
        return odd[0]
    return position[-1]


def in_strip(position):
    return len(position) == 2 and position[0] == 1 and position[1] >= 4


def both_odd(position):
    return len(position) == 2 and all(d % 2 for d in position)


def pooled_formula(total):
    return Fraction(2 * total, 3) + Fraction(2, 9) * (
        1 - Fraction(-1, 2) ** total
    )


def strip_formula(b):
    return Fraction(1, 6) + Fraction(1, 3) * Fraction(-1, 2) ** (b - 1)


def claimed_value(position, home):
    total = sum(position)
    extra = Fraction(0)
    if home and in_strip(position):
        extra = strip_formula(position[-1])
    elif both_odd(position):
        extra = Fraction(1, 2 ** (total // 2))
    return pooled_formula(total) + extra


def make_values(home, any_overshoot):
    # These three recursions are separate: exhaustive optimal play, the stated
    # policy without assuming optimality, and the alternative max objective.
    @cache
    def optimal(position):
        if not position:
            return Fraction(0)
        continuation = []
        for face in (1, 2):
            moves = successors(position, face, home, any_overshoot)
            require(bool(moves), ("no legal move", position, face, home))
            continuation.append(min(optimal(q) for q in moves.values()))
        return 1 + sum(continuation, Fraction(0)) / 2

    @cache
    def policy(position):
        if not position:
            return Fraction(0)
        continuation = Fraction(0)
        for face in (1, 2):
            moves = successors(position, face, home, any_overshoot)
            distance = selected_distance(position, face, home)
            require(distance in moves, ("illegal policy", position, face, home))
            continuation += policy(moves[distance])
        return 1 + continuation / 2

    @cache
    def longest(position):
        if not position:
            return Fraction(0)
        return 1 + sum(
            (max(longest(q) for q in successors(
                position, face, home, any_overshoot
            ).values()) for face in (1, 2)), Fraction(0)
        ) / 2

    return optimal, policy, longest


def check_scalars():
    # Recompute, rather than initialize from the proposed closed forms.
    renewal = [Fraction(0), Fraction(1)]
    for total in range(2, 201):
        renewal.append(1 + (renewal[-1] + renewal[-2]) / 2)
    for total, value in enumerate(renewal):
        require(value == pooled_formula(total), ("pooled formula", total, value))
    require(2 * Fraction(-1, 2) ** 2 == Fraction(-1, 2) + 1,
            "characteristic root")
    for b in range(1, 201):
        if b <= 3:
            expected = (Fraction(1, 2), Fraction(0), Fraction(1, 4))[b - 1]
        else:
            expected = (strip_formula(b - 1) + strip_formula(b - 2)) / 2
        require(strip_formula(b) == expected, ("strip identity", b))


def check_tables():
    total_states = total_actions = 0
    for home, any_overshoot in product((False, True), repeat=2):
        optimal, policy, longest = make_values(home, any_overshoot)
        for a, b in combinations_with_replacement(range(BOUND + 1), 2):
            position = state_of(a, b)
            expected = claimed_value(position, home)
            require(optimal(position) == expected,
                    ("Bellman/formula", position, home, any_overshoot,
                     optimal(position), expected))
            require(policy(position) == optimal(position),
                    ("policy cost", position, home, any_overshoot))
            total_states += 1
            for face in (1, 2) if position else ():
                moves = successors(position, face, home, any_overshoot)
                for next_position in moves.values():
                    require(1 <= sum(position) - sum(next_position) <= face,
                            ("move distance", position, face, next_position))
                chosen = moves[selected_distance(position, face, home)]
                require(optimal(chosen) == min(optimal(q) for q in moves.values()),
                        ("local optimality", position, face, home))
                if not home or not in_strip(position):
                    require(not home or not in_strip(chosen),
                            ("entered strip", position, face, chosen))
                    require(both_odd(position) or not both_odd(chosen),
                            ("parity invariant", position, face, chosen))
                    wasted_before_end = bool(chosen) and (
                        sum(position) - sum(chosen) < face
                    )
                    require(wasted_before_end == (position == (1, 1) and face == 2),
                            ("waste classification", position, face, chosen))
                total_actions += 1
        # Distinguish the printed 'max' from Sulam's minimization; source
        # correspondence is proved in SOLUTION.md, not inferred from this test.
        if not home and not any_overshoot:
            require(optimal((1, 2)) == Fraction(9, 4), "min diagnostic")
            require(longest((1, 2)) == Fraction(5, 2), "max diagnostic")
    return total_states, total_actions


def earliest_finish(position, rolls):
    # Enumerate all reachable positions on this fixed roll string, allowing
    # even arbitrary oversize removals.  This includes clairvoyant choices and
    # hence tests the lower bound for every legal policy, not just one policy.
    reachable = {position}
    for elapsed in range(len(rolls) + 1):
        if () in reachable:
            return elapsed
        require(elapsed < len(rolls), ("insufficient path horizon", position))
        reachable = {
            q for p in reachable
            for q in successors(p, rolls[elapsed], False, True).values()
        }
    raise AssertionError("unreachable")


def policy_finish(position, rolls, home, any_overshoot):
    elapsed = 0
    while position:
        require(elapsed < len(rolls), ("policy horizon", position, rolls))
        face = rolls[elapsed]
        moves = successors(position, face, home, any_overshoot)
        distance = selected_distance(position, face, home)
        require(distance in moves, ("path legality", position, face, home))
        position = moves[distance]
        elapsed += 1
    return elapsed


def check_paths():
    strings = runs = 0
    rules = tuple(product((False, True), repeat=2))
    for total in range(PATH_TOTAL + 1):
        for a in range(total // 2 + 1):
            position = state_of(a, total - a)
            sums = {rule: 0 for rule in rules}
            pooled_sum = event_count = 0
            for rolls in product((1, 2), repeat=total):
                strings += 1
                accumulated = elapsed = 0
                while accumulated < total:
                    accumulated += rolls[elapsed]
                    elapsed += 1
                event = both_odd(position) and all(
                    face == 2 for face in rolls[:total // 2]
                )
                pooled_sum += elapsed
                event_count += int(event)
                lower_bound = elapsed + int(event)
                require(earliest_finish(position, rolls) == lower_bound,
                        ("all-policy path bound", position, rolls, lower_bound))
                for home, any_overshoot in rules:
                    life = policy_finish(position, rolls, home, any_overshoot)
                    sums[home, any_overshoot] += life
                    runs += 1
                    require(life >= lower_bound, ("path lower bound", position, rolls))
                    if not home or not in_strip(position):
                        require(life == lower_bound,
                                ("path equality", position, rolls, home))
            denominator = 2 ** total
            require(Fraction(pooled_sum, denominator) == pooled_formula(total),
                    ("enumerated pooled mean", total))
            probability = Fraction(1, 2 ** (total // 2)) if both_odd(position) else 0
            require(Fraction(event_count, denominator) == probability,
                    ("enumerated event probability", position))
            for (home, any_overshoot), life_sum in sums.items():
                require(Fraction(life_sum, denominator) == claimed_value(position, home),
                        ("enumerated policy mean", position, home, any_overshoot))
    return strings, runs


def main():
    check_scalars()
    states, actions = check_tables()
    strings, runs = check_paths()
    print(f"PASS: {states} multiset states, {actions} state/roll checks across four rules;")
    print(f"      all pairs 0..{BOUND} (symmetry reduced), exact Bellman minima and policy costs;")
    print("      pooled and strip identities through 200;")
    print(f"      {strings} exhaustive start/string cases through total {PATH_TOTAL},")
    print(f"      all-policy path bounds and {runs} legal policy runs, including home strips.")
    print("Diagnostic: at (1,2), standard early-bearoff min=9/4 but max=5/2.")
    print("Scope: r=2; usual early-bearoff correspondence with Sulam is proved in SOLUTION.md,")
    print("       not by executing that package; all-home is a separate extension, not general r.")


if __name__ == "__main__":
    main()
