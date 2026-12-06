"""Independent exact audit of PROOF.md; Python 3.12, standard library only.

Rules are implemented directly from standard backgammon (the rules assumed in
paper.txt, section 2). No solver/checker module is read or imported. Full games
with at most two live checkers per color are exhaustive; the 15-checker theorem
is checked through its local inequalities and structural lemmas, not by a claim
of exhaustive enumeration of all full boards.
"""

from functools import cache
from itertools import combinations_with_replacement, product


# Own coordinates, sorted live-checker tuples; omitted checkers are off.
# Each tuple has at most 15 entries. A state is (player to move, opponent).
def valid(a, b):
    return not ({x for x in a if x < 25} & {25 - x for x in b if x < 25})


def steps(a, b, die):
    """All legal single-die results, including bar priority and exact bearoff."""
    if not a:
        return set()
    sources = (25,) if a[-1] == 25 else set(a)
    results = set()
    for source in sources:
        dest = source - die
        if dest <= 0:
            if a[-1] > 6:
                continue
            if dest < 0 and source != a[-1]:
                continue
            dest = 0
        victim = 25 - dest
        if dest and b.count(victim) >= 2:
            continue
        aa, bb = list(a), list(b)
        aa.remove(source)
        if dest:
            aa.append(dest)
            if victim in bb:
                bb.remove(victim)
                bb.append(25)
        result = (tuple(sorted(aa)), tuple(sorted(bb)))
        assert valid(*result)
        results.add(result)
    return results


def turns(a, b, roll):
    """Enumerate complete turns, then impose maximal use and the higher die."""
    dice = (roll[0],) * 4 if roll[0] == roll[1] else tuple(sorted(roll))

    @cache
    def paths(aa, bb, remaining):
        choices = set()
        if aa:
            for die in set(remaining):
                left = list(remaining)
                left.remove(die)
                for na, nb in steps(aa, bb, die):
                    for ea, eb, used in paths(na, nb, tuple(left)):
                        choices.add((ea, eb, (die,) + used))
        if not choices:
            choices.add((aa, bb, ()))
        return frozenset(choices)

    raw = paths(a, b, dice)
    most = max(len(used) for _, _, used in raw)
    raw = {(aa, bb, used) for aa, bb, used in raw if len(used) == most}
    if most == 1 and roll[0] != roll[1]:
        higher = max(used[0] for _, _, used in raw)
        raw = {(aa, bb, used) for aa, bb, used in raw if used[0] == higher}
    return {(aa, bb) for aa, bb, _ in raw}


def finished(a, b):
    return not a or not b


def immobile(a, b):
    return not steps(a, b, 3) and not steps(a, b, 6)


def stuck(a, b):
    return not finished(a, b) and immobile(a, b) and immobile(b, a)


def criterion(a, b):
    return (25 in a and 25 in b
            and all(side.count(x) >= 2 for side in (a, b) for x in (3, 6)))


# Construct the proposed weights by successive differences, rather than using
# the solver's implementation. Independently compare with the printed table.
W = [0] * 26
for index, point in enumerate(range(1, 26, 3), 1):
    W[point] = index
for index, point in enumerate(range(2, 25, 3)):
    W[point] = 9 + index
W[3] = 9
for point in range(6, 25, 3):
    W[point] = W[point - 3] + point // 3


def potential(a, b):
    return sum(W[x] for x in a) + sum(W[x] for x in b)


def local_audit():
    for k in range(1, 9):
        assert W[3 * k] == 9 + (k - 1) * (k + 2) // 2
    assert W == [0, 1, 9, 9, 2, 10, 11, 3, 11, 14, 4, 12, 18,
                 5, 13, 23, 6, 14, 29, 7, 15, 36, 8, 16, 44, 9]
    assert min(W[1:]) == 1 and max(W) == 44 and max(W[:7]) == 11
    tested = 0
    drops = []
    for source, die in product(range(1, 26), (3, 6)):
        dest = source - die
        # A single live checker permits every such bearoff when dest <= 0.
        opponents = [()]
        if dest > 0:
            opponents.append((25 - dest,))
        for b in opponents:
            successors = steps((source,), b, die)
            assert len(successors) == 1
            for a1, b1 in successors:
                change = potential((source,), b) - potential(a1, b1)
                assert change >= 1, (source, die, b, change)
                drops.append(change)
                tested += 1
        if dest > 0:
            # Actual made-point blocking, not just arithmetic on a hit.
            assert not steps((source,), (25 - dest,) * 2, die)
    assert tested == 91 and min(drops) == 1
    # Rule regression cases: oversize cannot remove a nearer checker; cannot
    # bear off outside home; cannot move a home checker while barred.
    assert steps((2, 5), (), 6) == {((2,), ())}
    assert steps((2, 7), (), 3) == {((2, 4), ())}
    assert steps((3, 25), (3, 3), 3) == set()
    assert turns((1, 2), (), (3, 6)) == {((), ())}
    assert turns((1,), (), (3, 6)) == {((), ())}
    # Only one die can be used: bar entries land behind opposing made points.
    # From 25, either entry is possible, but neither subsequent move to 16 is.
    assert turns((25,), (9, 9), (3, 6)) == {((19,), (9, 9))}
    print(f'Local audit: {tested} move/hit/bearoff cases; minimum descent {min(drops)}.')


@cache
def longest(a, b):
    """Worst continuation under R; no assumption of cooperative play."""
    if finished(a, b) or stuck(a, b):
        return 0
    choices = turns(a, b, (3, 6))
    lengths = []
    for na, nb in choices:
        assert not stuck(na, nb), ('created stuck board', a, b, na, nb)
        delta = potential(a, b) - potential(na, nb)
        if (na, nb) == (a, b):
            assert immobile(a, b) and not immobile(b, a)
        else:
            assert delta >= 1
        lengths.append(1 + longest(nb, na))
    result = max(lengths)
    assert result <= 2 * potential(a, b)
    return result


def small_games():
    # All 351 distributions of two checkers over off, points, and bar.
    positions = [tuple(x for x in pair if x) for pair
                 in combinations_with_replacement(range(26), 2)]
    counts = [0, 0]
    maxima = [0, 0]
    edges = 0
    for a, b in product(positions, repeat=2):
        if not valid(a, b):
            continue
        assert stuck(a, b) == criterion(a, b)
        distance = longest(a, b)
        if a and b:
            group = int(len(a) > 1 or len(b) > 1)
            counts[group] += 1
            maxima[group] = max(maxima[group], distance)
        edges += 1
    assert counts[0] == 601
    assert max(maxima) <= 2640
    print(f'Exhaustive small games: {edges} valid ordered states (including wins); '
          f'{counts[0]} one-per-side starts, max {maxima[0]} rolls; '
          f'{counts[1]} other live starts, max {maxima[1]} rolls.')
    longest.cache_clear()


def structural_audit():
    # Both made-point occupancies matter, as do optional entry blots. Enumerate
    # every home-entry occupancy 0/1/2 on the four other lanes, and every allowed
    # target bar count. Unallocated checkers are off, not silently on the board.
    trials = outcomes = 0
    for occupancies in product(range(3), repeat=4):
        b = tuple(sorted((3, 3, 6, 6, 25) + tuple(
            x for x, number in zip((1, 2, 4, 5), occupancies)
            for _ in range(number))))
        assert len(b) <= 15
        for bars, die in product(range(1, 12), (1, 2, 4, 5)):
            a = (3, 3, 6, 6) + (25,) * bars
            assert valid(a, b) and stuck(a, b) and criterion(a, b)
            open_entry = b.count(die) < 2
            ends = turns(a, b, (die, die))
            trials += 1
            for na, nb in ends:
                outcomes += 1
                assert potential(na, nb) <= 1021
                if not open_entry:
                    assert (na, nb) == (a, b)
                elif bars > 4:
                    assert na.count(25) == bars - 4
                    assert stuck(na, nb) and criterion(na, nb)
                    assert nb.count(die) < 2
                else:
                    assert 25 not in na and not stuck(na, nb)
                assert stuck(na, nb) == criterion(na, nb)
    # Witness boards for each number (0, 1, 2) of barred colors, plus made
    # points broken one at a time. Their legal turns are checked, not inferred
    # from criterion. Covers both orientations by explicitly swapping colors.
    configurations = set()
    for ba, bb in product((0, 1), repeat=2):
        for removed in range(5):
            a = [3, 3, 6, 6] + [25] * ba
            b = [3, 3, 6, 6] + [25] * bb
            if removed:
                (a if removed < 3 else b).remove(3 if removed % 2 else 6)
            configurations.add((tuple(a), tuple(b)))
    for a, b in configurations:
        for own, enemy in ((a, b), (b, a)):
            assert stuck(own, enemy) == criterion(own, enemy)
            for na, nb in turns(own, enemy, (3, 6)):
                assert not stuck(na, nb) or stuck(own, enemy)
    # A genuine statically legal but unreachable permanent mutual closeout:
    # it must NOT be counted as a position with a finishing word.
    closed = tuple(x for x in range(1, 7) for _ in range(2)) + (25,)
    assert valid(closed, closed) and stuck(closed, closed)
    for roll in product(range(1, 7), repeat=2):
        assert turns(closed, closed, roll) == {(closed, closed)}
    print(f'Full-board structural cases: {trials} entry trials, {outcomes} legal '
          'outcomes; stuck/no-new-stuck witnesses and permanent-lock exclusion passed.')


def schedules():
    # Recalculate constants without treating any printed bound as an input.
    cap = 2 * 15 * max(W)
    run = cap * 2
    trial_cap = 8 * max(W[:7]) + W[25] + (30 - 8 - 1) * max(W)
    suffix = 2 * trial_cap
    assert (cap, run, trial_cap, suffix) == (1320, 2640, 1021, 2042)
    largest_prefix = 0
    for n, align in product(range(1, 12), (0, 1)):
        bars, turns_used = n, align
        while bars:
            bars = max(0, bars - 4)
            turns_used += 1
            if bars:
                turns_used += 1
        largest_prefix = max(largest_prefix, turns_used)
        assert turns_used + suffix <= run
    assert largest_prefix == 6

    # Build the literal word and extract its doubles and their actual turn
    # indices. This independently checks parity, padding, and word length.
    r = (3, 6)
    word = [r] * run
    for side in range(2):
        if side:
            word.append(r)
        for die in (1, 2, 4, 5):
            for repetition in range(3):
                word.append((die, die))
                word.extend([r] * (suffix + 1))
    assert len(word) == 51697 and len(word) < 54064
    trial_times = [(t, roll[0]) for t, roll in enumerate(word) if roll != r]
    assert len(trial_times) == 24
    for index, (t, die) in enumerate(trial_times):
        assert t % 2 == index // 12
        assert all(x == r for x in word[t + 1:t + 1 + suffix + 1])
    assert 54064 == 9 * 6000 + 64  # Source's old universal-word arithmetic.
    # All possible nonempty open-entry masks and BOTH target bar counts.
    # Prior closed entries have no effect. Stop only when a bar clears and
    # the following R suffix invokes the proved potential/no-new-stuck result.
    cases = 0
    lanes = (1, 2, 4, 5)
    for mask, bars0, bars1 in product(range(1, 256), range(1, 12), range(1, 12)):
        bars = [bars0, bars1]
        cleared = False
        for t, die in trial_times:
            side = t % 2
            bit = side * 4 + lanes.index(die)
            if mask & (1 << bit):
                bars[side] = max(0, bars[side] - 4)
                if bars[side] == 0:
                    assert t + 1 + suffix <= len(word)
                    cleared = True
                    break
        assert cleared, (mask, bars0, bars1)
        cases += 1
    print(f'Schedules: position-dependent prefix <= {largest_prefix}; '
          f'{cases} masks/bar-count pairs; fixed word {len(word)} rolls.')


def main():
    if not __debug__:
        raise SystemExit('Run without -O: this audit requires assertions.')
    local_audit()
    small_games()
    structural_audit()
    schedules()
    print('PASS: all independent exact checks survived. General 15-checker '
          'coverage rests on the reviewed lemmas, not small-game extrapolation.')


if __name__ == '__main__':
    main()
