"""Independent exact audit of PROOF.md; standard library only.

No solver code is imported or executed.  The game engine implements the
paper's uniform choice of a cell, not the proposed pair recurrence.  It
stores n! times the win probability as an integer.  Geometric bit masks
provide a separate engine for exhaustive orders and the pair tests.
"""
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations
from math import comb, factorial


FACT = tuple(factorial(n) for n in range(101))
WEIGHT = tuple(tuple(FACT[n - 1] // FACT[m] for m in range(n))
               for n in range(1, 101))


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def diagrams(n):
    """Iterative partition succession; every Ferrers diagram, no exclusions."""
    if n == 0:
        yield ()
        return
    parts = [n]
    while True:
        yield tuple(parts)
        residue = 0
        while parts and parts[-1] == 1:
            residue += parts.pop()
        if not parts:
            return
        parts[-1] -= 1
        residue += 1
        while residue > parts[-1]:
            residue -= parts[-1]
            parts.append(parts[-1])
        parts.append(residue)


@cache
def winning_orders(shape):
    """n! P(shape), from paper equation (2), including P(empty)=1.

    For a successor with m cells its probability is W/m!.  Thus its
    contribution to n! P is (n-1)! - ((n-1)!/m!) W.  This is integer
    arithmetic even though uniform move histories have unequal weights.
    """
    n = sum(shape)
    if n == 0:
        return 1
    result = FACT[n]
    weights = WEIGHT[n - 1]
    for row in range(1, len(shape) + 1):
        for column in range(1, shape[row - 1] + 1):
            # Keep precisely cells above this row OR left of this column.
            kept = []
            m = 0
            for r, width in enumerate(shape, 1):
                remaining = width if r < row else min(width, column - 1)
                if remaining:
                    kept.append(remaining)
                    m += remaining
            result -= weights[m] * winning_orders(tuple(kept))
    require(0 <= result <= FACT[n], ('invalid probability', shape, result))
    return result


def bias(shape):
    n = sum(shape)
    return Fraction(FACT[n] - 2 * winning_orders(shape), FACT[n])


def eligible(shape):
    return len(shape) >= 2 and shape[0] >= 2


def check_bounds(shape):
    n = sum(shape)
    d = bias(shape)
    if not eligible(shape):
        require(d == (1 if n == 1 else 0), ('line', shape, d))
        return d
    gap = d / 2
    require(Fraction(1, n * (n - 1)) <= gap <= Fraction(1, 2 * n),
            ('main gap bounds', shape, gap))
    require(0 < Fraction(1, 2 * n * n) < gap < Fraction(1, n),
            ('strict conjecture envelopes', shape, gap))
    # The sharp family and its transpose, tested without assuming equality.
    if shape == (n - 1, 1) or shape == (2,) + (1,) * (n - 2):
        require(gap == Fraction(1, n * (n - 1)), ('sharpness', shape))
    return d


def geometry(shape):
    cells = tuple((r, c) for r, width in enumerate(shape, 1)
                  for c in range(1, width + 1))
    upper = tuple(sum(1 << j for j, (s, t) in enumerate(cells)
                      if s >= r and t >= c) for r, c in cells)
    return cells, upper


def play_order(order, upper, alive):
    moves = 0
    for cell in order:
        if alive & (1 << cell):
            moves += 1
            alive &= ~upper[cell]
    return moves


def shape_of_mask(cells, mask):
    rows = {}
    for i, (r, c) in enumerate(cells):
        if mask & (1 << i):
            rows[r] = rows.get(r, 0) + 1
    result = tuple(rows[r] for r in sorted(rows))
    # In these tests all surviving sets must really be origin-anchored downsets.
    actual = {p for i, p in enumerate(cells) if mask & (1 << i)}
    rebuilt = {(r, c) for r, width in enumerate(result, 1)
               for c in range(1, width + 1)}
    require(actual == rebuilt, ('not a downset', actual))
    return result


def exhaustive_orders():
    boards = orders = swapped = 0
    for n in range(1, 9):
        for shape in diagrams(n):
            cells, upper = geometry(shape)
            full = (1 << n) - 1
            wins = 0
            for order in permutations(range(n)):
                moves = play_order(order, upper, full)
                wins += int(moves % 2 == 0)
                orders += 1
                if n >= 2:
                    a, b = order[:2]
                    other = (b, a) + order[2:]
                    other_moves = play_order(other, upper, full)
                    comparable = bool(upper[a] & (1 << b) or upper[b] & (1 << a))
                    require((abs(moves - other_moves) == 1) if comparable
                            else (moves == other_moves),
                            ('first-pair swap', shape, order))
                    if not comparable:
                        remainder = full & ~(upper[a] | upper[b])
                        require(remainder & 1, ('lost poison', shape, a, b))
                        require(moves == 2 + play_order(order[2:], upper, remainder),
                                ('incomparable suffix', shape, order))
                    swapped += 1
            require(wins == winning_orders(shape), ('order law', shape, wins))
            boards += 1
    print(f'Exhaustive orders: {boards} boards through 8 cells, {orders} orders; '
          f'{swapped} first-pair swaps verified.', flush=True)


def pair_recursion():
    values = {(1,): Fraction(1)}
    boards = pairs = 0
    for n in range(2, 19):
        for shape in diagrams(n):
            cells, upper = geometry(shape)
            full = (1 << n) - 1
            total = Fraction(0)
            for a, b in combinations(range(n), 2):
                pairs += 1
                if upper[a] & (1 << b) or upper[b] & (1 << a):
                    continue
                remainder = full & ~(upper[a] | upper[b])
                require(remainder & 1, ('pair poison', shape, a, b))
                after = shape_of_mask(cells, remainder)
                require(0 < sum(after) < n, ('pair induction', shape, after))
                total += values[after]
            candidate = total / comb(n, 2)
            require(candidate == bias(shape), ('pair identity', shape, candidate))
            values[shape] = candidate
            check_bounds(shape)
            boards += 1
    print(f'Pair recursion: {boards + 1} boards through 18 cells; '
          f'{pairs} unordered pairs; exact agreement with uniform moves.', flush=True)


def searches():
    old = new = all_new = 0
    for n in range(1, 37):
        for shape in diagrams(n):
            if n <= 28:
                d = check_bounds(shape)
                if eligible(shape):
                    old += 1
                    exponent = 0
                    length = max(shape[0], len(shape))
                    while 4 ** (exponent + 1) <= length:
                        exponent += 1
                    require(abs(d) <= Fraction(191, 192) ** exponent,
                            ('old unsigned bound', shape, d))
            else:
                all_new += 1
                # Reconstruct each stated exclusion directly as a geometric count.
                short = len(shape) <= 2 or shape[0] <= 2
                below_first_row = sum(shape[1:])
                right_first_column = sum(width - 1 for width in shape)
                interior = sum(width - 1 for width in shape[1:])
                covered = (short or below_first_row <= 22
                           or right_first_column <= 22 or interior <= 1)
                if not covered:
                    check_bounds(shape)
                    new += 1
    require(old == 18404, ('old search count', old))
    require(new == 24638, ('new search count', new))
    print(f'Searches: all {old} eligible boards through 28 cells; '
          f'{new} uncovered boards among {all_new} partitions of sizes 29..36; '
          'all stated gap and envelope tests pass.', flush=True)


def multiply(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def integral(coefficients):
    return sum((Fraction(c, i + 1) for i, c in enumerate(coefficients)), Fraction(0))


def hooks():
    count = 0
    for horizontal in range(1, 13):
        for vertical in range(1, 13):
            s = horizontal + vertical
            # Conditional-priority integrand, expanded as an ordinary polynomial:
            # (1-t)^(a+b-2) (1-a*t) (1-b*t) [optionally (1-2*t)].
            base = [(-1) ** i * comb(s - 2, i) for i in range(s - 1)]
            poly = multiply(multiply(base, [1, -horizontal]), [1, -vertical])
            denominator = (s - 1) * s * (s + 1)
            k = integral(poly)
            tk = integral([0] + poly)
            require(k == Fraction(2 * horizontal * vertical, denominator),
                    ('hook integral', horizontal, vertical))
            require(tk == Fraction(6 * horizontal * vertical - (s - 1) * (s + 2),
                                   denominator * (s + 2)), ('hook first moment', s))
            for interior in (0, 1):
                shape = (horizontal + 1, interior + 1) + (1,) * (vertical - 1)
                signed_integral = integral(multiply(poly, [1, -2]) if interior else poly)
                numerator = 2 * horizontal * vertical
                divisor = denominator
                if interior:
                    numerator = (2 * horizontal * vertical * (s - 4)
                                 + 2 * (s - 1) * (s + 2))
                    divisor *= s + 2
                d = check_bounds(shape)
                require(d == signed_integral == Fraction(numerator, divisor),
                        ('hook formula', shape, d, signed_integral))
                n = sum(shape)
                require(Fraction(1, n ** 4) <= d <= Fraction(1, n),
                        ('old hook bounds', shape))
                require(0 < Fraction(1, 4 * n ** 4) < d / 2 < Fraction(1, n),
                        ('old hook envelope', shape))
                count += 1
    print(f'Hooks: {count} boards, arms 1..12, with/without (2,2); '
          'expanded-polynomial integrals, closed forms and all bounds agree.', flush=True)


def rank_samples(core):
    cells, upper = geometry(core)
    v = len(cells)
    signed = {}
    for order in permutations(range(v)):
        rank = next(i for i, c in enumerate(order, 1) if cells[c][0] == 1)
        turns = play_order(order, upper, (1 << v) - 1)
        signed[rank] = signed.get(rank, 0) + (1 if turns % 2 else -1)
    for x in range(9):
        n = v + x
        # Shuffle x appended chain cells into a fixed core order. If exactly
        # t precede the first core top-row cell, record parity has expectation
        # +1, -1, 0 for t=0, t=1, t>=2 respectively. Count the two shuffles.
        numerator = 0
        for r, sign_sum in signed.items():
            zero_before = comb(n - r, x)
            one_before = r * comb(n - r - 1, x - 1) if x else 0
            numerator += sign_sum * (zero_before - one_before)
        prediction = Fraction(numerator, FACT[v] * comb(n, x))
        extended = (core[0] + x,) + core[1:]
        require(prediction == bias(extended), ('rank extension', core, x))


def certificates():
    count = samples = ranks = 0
    for m in range(1, 23):
        for lower in diagrams(m):
            width = max(2, lower[0])
            if width + m <= 7:
                rank_samples((width,) + lower)
                ranks += 1
            normalized = []
            for x in range(m + 2):
                shape = (width + x,) + lower
                n = sum(shape)
                d = check_bounds(shape)
                require(Fraction(1, FACT[n]) <= d <= Fraction(1, n),
                        ('old certificate bias bounds', shape))
                require(abs(d) * n * n <= 4 * (width + m) ** 2,
                        ('old certificate decay', shape))
                normalized.append(FACT[n] // FACT[n - m - 2] * d)
                samples += 1
            for degree in range(m + 1):
                coefficient = normalized[0]
                require(coefficient > 0 if degree == 0 else coefficient >= 0,
                        ('Newton coefficient', lower, degree, coefficient))
                normalized = [normalized[i + 1] - normalized[i]
                              for i in range(len(normalized) - 1)]
            require(normalized == [0], ('degree certificate', lower, normalized))
            count += 1
    require(count == 4507, ('certificate count', count))
    print(f'Certificates: {count} lower shapes through size 22, {samples} samples; '
          f'Newton coefficients and bounds pass; {ranks} small-core rank tests '
          '(9 extensions each) pass.', flush=True)


def block_orders():
    successes = 0
    geometries = {k: geometry((4, k) if k else (4,)) for k in range(5)}
    # An order, rather than an array of assigned priorities: top cells 0..3,
    # lower cells (including padding) 4..7. The event fixes its first three.
    for order in permutations(range(8)):
        if order[0] != 5 or set(order[1:3]) != {2, 3}:
            continue
        successes += 1
        exchanged = tuple(3 if c == 2 else 2 if c == 3 else c for c in order)
        for k, (cells, upper) in geometries.items():
            valid = set(range(4 + k))
            before = tuple(c for c in order if c in valid)
            after = tuple(c for c in exchanged if c in valid)
            full = (1 << len(cells)) - 1
            require(abs(play_order(before, upper, full)
                        - play_order(after, upper, full)) == 1,
                    ('old first-block involution', order, k))
    probability = Fraction(successes, FACT[8])
    require(probability == Fraction(1, 168) >= Fraction(1, 192),
            ('block event probability', probability))
    print(f'Block swap: {successes} successful orders, all 5 padded lower lengths; '
          f'exact event probability {probability}.', flush=True)


def main():
    # Explicit, independently recognizable boundary values.
    require(winning_orders(()) == 1, 'empty-board convention')
    require(bias((1,)) == 1, 'singleton')
    require(bias((2, 1)) == Fraction(1, 3), 'smallest eligible board')
    for n in range(1, 68):
        check_bounds((n,))
        check_bounds((1,) * n)
        if n >= 3:
            check_bounds((n - 1, 1))
            check_bounds((2,) + (1,) * (n - 2))
    exhaustive_orders()
    pair_recursion()
    searches()
    hooks()
    block_orders()
    certificates()
    info = winning_orders.cache_info()
    print(f'PASS: every independent finite check survived; {info.currsize} '
          'exact game states. Finite checks do not replace the general proof.', flush=True)


if __name__ == '__main__':
    main()
