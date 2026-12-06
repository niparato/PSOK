"""Independent exact audit of PROOF.md, using the rules and listings in paper.txt.

No solver-checker imports.  The board is read from Listing 1, cross-checked
against every face label in Listing 2, and analysed as a finite directed graph.
A full-state first derivative at q=0 checks the limit independently of the
claimed starting-path average.  All numerical checks use integers or Fraction.
"""
from fractions import Fraction
from math import lcm
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parent


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def exact_solve(matrix, rhs):
    """Integer Bareiss elimination, rational back substitution, exact residual."""
    n = len(rhs)
    require(len(matrix) == n and all(len(row) == n for row in matrix),
            "non-square system")
    work = []
    for row, value in zip(matrix, rhs):
        rationals = [Fraction(x) for x in [*row, value]]
        scale = lcm(*(x.denominator for x in rationals))
        work.append([int(x * scale) for x in rationals])
    previous = 1
    for col in range(n - 1):
        pivot_row = next((i for i in range(col, n) if work[i][col]), None)
        require(pivot_row is not None, f"singular system, column {col}")
        work[col], work[pivot_row] = work[pivot_row], work[col]
        pivot = work[col][col]
        for i in range(col + 1, n):
            multiplier = work[i][col]
            for j in range(col + 1, n + 1):
                numerator = pivot * work[i][j] - multiplier * work[col][j]
                quotient, remainder = divmod(numerator, previous)
                require(remainder == 0, "non-exact Bareiss division")
                work[i][j] = quotient
            work[i][col] = 0
        previous = pivot
    require(work[-1][-2] != 0, "singular final pivot")
    result = [Fraction(0) for _ in rhs]
    for i in reversed(range(n)):
        result[i] = (work[i][-1] - sum(work[i][j] * result[j]
                                      for j in range(i + 1, n))) / Fraction(work[i][i])
    require(all(sum(a * x for a, x in zip(row, result)) == b
                for row, b in zip(matrix, rhs)), "linear-system residual")
    return result


def read_board(text):
    raw = text.split('123board = [', 1)[1].split(']', 1)[0]
    # The PDF inserts source line number 124 before the value 67 at square 51.
    raw, count = re.subn(r'^124', '', raw, flags=re.MULTILINE)
    require(count == 1, "Listing 1 continuation marker")
    values = [int(re.sub(r'\s+', '', token)) for token in raw.split(',')]
    require(len(values) == 101, "Listing 1 board length")
    jumps = {i: x for i, x in enumerate(values) if x}
    proof = (ROOT / 'PROOF.md').read_text(encoding='utf-8')
    printed_map = {int(a): int(b) for a, b in re.findall(r'\b(\d+):(\d+)\b', proof)}
    require(jumps == printed_map and len(jumps) == 19, "PROOF landing map")
    require(all(0 < x <= 100 and x not in jumps for x in jumps.values()),
            "jump endpoint is not an end-of-turn square")
    return jumps


def transition_table(jumps):
    states = [s for s in range(100) if s not in jumps]
    transitions = {}
    for square in states:
        destinations = []
        for die in range(1, 7):
            landing = square + die
            if landing > 100:
                destinations.append(square)
            else:
                destinations.append(jumps.get(landing, landing))
        require(all(t in states or t == 100 for t in destinations), "illegal turn end")
        transitions[square] = destinations
    require(len(states) == 81, "transient state count")
    return states, transitions


def check_matrix_listing(text, states, transitions):
    # Parse rows by their printed square comments, not by positional zip alone.
    section = text.split('T =m a t r i x ( [', 1)[1].split('i f o +', 1)[0]
    section = re.sub(r'^\d+\n=== page \d+ ===\n', '', section, flags=re.MULTILINE)
    records = re.findall(r'\[([^\[\]]*)\]\s*(?:\]\s*\))?\s*,?\s*#(\d+)', section)
    require([int(s) for _, s in records] == states, "Listing 2 row-square labels")
    letters = dict(zip('otrfvs', range(1, 7)))
    for raw, label in records:
        square = int(label)
        cells = raw.split(',')
        require(len(cells) == 81, f"Listing 2 row width at {square}")
        found = {}
        for dest, cell in zip(states, cells):
            token = re.sub(r'\s+', '', cell)
            if token == '0':
                continue
            for letter in token.split('+'):
                require(letter in letters, f"unknown matrix token {token}")
                die = letters[letter]
                require(die not in found, f"duplicate face at square {square}")
                found[die] = dest
        for die, dest in enumerate(transitions[square], 1):
            # A missing transient entry must be absorption, not a lost die face.
            require(found.get(die, 100) == dest,
                    f"Listing 2 disagrees at square={square}, face={die}")
    print('Paper board: 19 jumps, 81 transient states, all 486 face outcomes agree with Listing 2.')


def classify(states, transitions, preferred):
    """Find recurrent SCCs via mutual reachability of the deterministic graph."""
    successor = {s: transitions[s][preferred - 1] for s in states}
    successor[100] = 100
    reach = {s: {s, successor[s]} for s in successor}
    while True:
        expanded = {s: reach[s] | set().union(*(reach[t] for t in reach[s]))
                    for s in successor}
        if expanded == reach:
            break
        reach = expanded
    remaining = set(states)
    cycles = []
    while remaining:
        s = min(remaining)
        component = {t for t in remaining if t in reach[s] and s in reach[t]}
        remaining -= component
        if len(component) > 1 or successor[s] == s:
            require({successor[t] for t in component} == component, 'cycle permutation')
            cycles.append(tuple(sorted(component)))
    cycles.sort()
    labels = {100: 0}
    for s in states:
        if 100 in reach[s]:
            labels[s] = 0
        else:
            possible = [i for i, cycle in enumerate(cycles, 1) if cycle[0] in reach[s]]
            require(len(possible) == 1, 'nonunique deterministic basin')
            labels[s] = possible[0]
    path = []
    current = 0
    while current != 100:
        require(current not in path, 'starting path does not win')
        path.append(current)
        current = successor[current]
    require(all(labels[s] == 0 for s in path), 'starting path labels')
    # Explicit winning word from every state, validating the 201-roll bound.
    word_lengths = []
    for start in states:
        current, length, seen = start, 0, set()
        while current != 100:
            if labels[current] == 0:
                current = successor[current]
            else:
                exits = [t for r, t in enumerate(transitions[current], 1)
                         if r != preferred and labels[t] == 0]
                if exits:
                    current = exits[0]
                else:
                    require(current not in seen, 'cycle has no exceptional exit to W')
                    seen.add(current)
                    current = successor[current]
            length += 1
            require(length <= 201, 'winning-word bound')
        word_lengths.append(length)
    return successor, cycles, labels, path, max(word_lengths)


def full_zero_derivative(states, transitions, preferred, cycles):
    """Build the full affine system for h=q*m; return h(0), h'(0).

    Each ordinary row is 5(e_s-e_D)+q(5e_D-sum_exceptional e_dest).
    A cycle representative row is replaced by the cycle sum divided by q.
    No cycle-cost unknowns or starting-path counts enter this calculation.
    """
    size = len(states)
    index = {s: i for i, s in enumerate(states)}
    base = [[0] * size for _ in states]
    slope = [[0] * size for _ in states]
    rhs0, rhs1 = [0] * size, [5] * size
    for i, s in enumerate(states):
        base[i][i] += 5
        for die, dest in enumerate(transitions[s], 1):
            if dest == 100:
                continue
            j = index[dest]
            if die == preferred:
                base[i][j] -= 5
                slope[i][j] += 5
            else:
                slope[i][j] -= 1
    for cycle in cycles:
        i = index[cycle[0]]
        base[i] = [0] * size
        slope[i] = [0] * size
        rhs0[i], rhs1[i] = 5 * len(cycle), 0
        for s in cycle:
            base[i][index[s]] += 5
            for die, dest in enumerate(transitions[s], 1):
                if die != preferred and dest != 100:
                    base[i][index[dest]] -= 1
    h0 = exact_solve(base, rhs0)  # Also verifies full rank 81, not just reduced rank 5.
    h1 = exact_solve(base, [b - sum(a * x for a, x in zip(row, h0))
                              for row, b in zip(slope, rhs1)])
    return h0, h1, base, slope, rhs0, rhs1


def check_die(preferred, states, transitions):
    successor, cycles, labels, path, word_bound = classify(states, transitions, preferred)
    # Expected data are the claims in PROOF.md, not input from tools/check.py.
    if preferred == 4:
        expected_cycles = [(60,), (73, 77, 81, 85, 89), (78, 82, 86, 90, 94), (97,), (99,)]
        expected_rows = [[113, 3, 23, 12, 3, 1], [2, 0, 2, 1, 0, 0],
                         [15, 0, 0, 10, 0, 0], [19, 0, 4, 0, 1, 1],
                         [1, 0, 0, 1, 2, 1], [1, 0, 0, 0, 0, 4]]
        expected_h = [Fraction(343, 173), Fraction(285, 173), Fraction(280, 173),
                      Fraction(670, 173), Fraction(5)]
        expected_c, expected_limit, psi = Fraction(13819, 26815), Fraction(40634, 865), 31
        old_c = Fraction(12394, 39209) * Fraction(12394, 6401)
    else:
        expected_cycles = [(6, 11), (73, 78, 83, 88), (96,), (97,), (99,)]
        expected_rows = [[3, 51, 8, 9, 0, 9], [2, 6, 0, 0, 0, 2],
                         [4, 3, 0, 4, 1, 8], [1, 0, 1, 1, 1, 1],
                         [1, 0, 1, 0, 2, 1], [1, 0, 0, 0, 0, 4]]
        expected_h = [Fraction(5)] * 5
        expected_c, expected_limit, psi = Fraction(77, 16), Fraction(93), 16
        old_c = Fraction(77, 93) * 5
    require(cycles == expected_cycles and len(path) == psi, 'cycle list or psi')
    groups = [path, *cycles]
    rows = []
    for group in groups:
        row = [0] * 6
        for s in group:
            for die, dest in enumerate(transitions[s], 1):
                if die != preferred:
                    row[labels[dest]] += 1
        require(sum(row) == 5 * len(group), 'exception count total')
        rows.append(row)
    require(rows == expected_rows, 'a cell of the PROOF count table is wrong')
    require(all(Fraction(row[0], sum(row)) >= Fraction(1, 5) for row in rows[1:]),
            'cycle escape lower bound')
    loop_matrix = [[(sum(row) if i == j else 0) - row[j + 1]
                    for j in range(5)] for i, row in enumerate(rows[1:])]
    h = exact_solve(loop_matrix, [sum(row) for row in rows[1:]])
    require(h == expected_h, 'claimed loop costs')
    c = sum(n * cost for n, cost in zip(rows[0][1:], h)) / (5 * psi)
    limit = psi * (1 + c)
    require(c == expected_c and limit == expected_limit, 'coefficient or limit')
    require(c != old_c and abs(limit - psi * (1 + c)) < abs(limit - psi * (1 + old_c)),
            'strict improvement of limiting approximation')
    if preferred == 4:
        require(Fraction(46975, 1000) < limit < Fraction(46985, 1000), 'rounding 46.98')
    else:
        require(limit != Fraction(8237, 100), 'claimed disagreement with 82.37')

    h0, h1, base, slope, rhs0, rhs1 = full_zero_derivative(states, transitions, preferred, cycles)
    require(h0[0] == 0 and h1[0] == limit, 'full-state derivative gives a different limit')
    require(all(value == (h[labels[s] - 1] if labels[s] else 0)
                for s, value in zip(states, h0)), 'on-ramp or cycle scaled limit')

    # Direct unreduced mean equations at the claimed q=10^-6; integer scaling.
    denominator = 10**6
    scale = 5 * denominator
    index = {s: i for i, s in enumerate(states)}
    raw = [[scale if i == j else 0 for j in range(81)] for i in range(81)]
    for i, s in enumerate(states):
        for die, dest in enumerate(transitions[s], 1):
            if dest != 100:
                raw[i][index[dest]] -= 5 * (denominator - 1) if die == preferred else 1
    means = exact_solve(raw, [scale] * 81)
    require(all(value > 0 for value in means), 'nonpositive mean')
    error = abs(means[0] - limit)
    require(error < Fraction(1, 100), 'finite-bias distance is not less than 1/100')
    q = Fraction(1, denominator)
    scaled_means = [q * value for value in means]
    require(all(sum((a + q * b) * value for a, b, value in zip(row0, row1, scaled_means))
                == b0 + q * b1 for row0, row1, b0, b1 in zip(base, slope, rhs0, rhs1)),
            'modified system is not equivalent at positive q')
    unrolled = sum((1 - q)**k * (1 + sum(scaled_means[index[t]] if t != 100 else 0
                           for die, t in enumerate(transitions[s], 1) if die != preferred) / 5)
                   for k, s in enumerate(path))
    require(unrolled == means[0], 'first-step path identity (PROOF equation 87)')
    error_units = (error.numerator * 10**9 + error.denominator - 1) // error.denominator
    print(f'delta={preferred}: psi={psi}; cycles={cycles}; all 36 table cells and loop costs PASS.')
    print(f'  c={c}; limiting mean={limit}; full zero-system rank=81; derivative agrees.')
    print(f'  Winning words <= {word_bound} rolls (claimed bound 201); q=1/1000000 error <= '
          f'{Fraction(error_units, 10**9)} < 1/100.')


def main():
    text = (ROOT / 'paper.txt').read_text(encoding='utf-8')
    jumps = read_board(text)
    states, transitions = transition_table(jumps)
    check_matrix_listing(text, states, transitions)
    for preferred in (4, 5):
        check_die(preferred, states, transitions)
    print('PASS: every finite claim checked exactly; both claimed coefficients survive.')


if __name__ == '__main__':
    main()
