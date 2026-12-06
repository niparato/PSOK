"""Independent exact review checker; standard library only.

Build the actual merged state graphs using T and N^2 in paper (1.15)--(1.19),
not a tree of bit histories. Exhaust all outcome assignments and, separately,
all state-based Bob strategies. No solver code or data is imported/read.
"""
from fractions import Fraction
from itertools import product
from math import comb


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def graph(game, rounds):
    # A coordinate is either a word over {1,2}, or the pair of move counts.
    root = tuple(() if letter.isupper() else (0, 0) for letter in game)
    layers = [[root]]
    edges = {}
    for depth in range(2 * rounds):
        player = depth % 2
        following = set()
        for state in layers[-1]:
            children = []
            for move in (1, 2):
                coordinates = list(state)
                old = coordinates[player]
                if game[player].isupper():
                    coordinates[player] = old + (move,)
                else:
                    counts = list(old)
                    counts[move - 1] += 1
                    coordinates[player] = tuple(counts)
                child = tuple(coordinates)
                children.append(child)
                following.add(child)
            edges[state] = tuple(children)
        layers.append(sorted(following))
    return layers, edges


def exhaust(game, rounds):
    layers, edges = graph(game, rounds)
    terminals = layers[-1]
    m = len(terminals)
    vertices = [v for layer in layers for v in layer]
    ids = {v: i for i, v in enumerate(vertices)}
    instructions = [
        (ids[v], ids[edges[v][0]], ids[edges[v][1]], depth % 2)
        for depth in reversed(range(2 * rounds)) for v in layers[depth]
    ]
    terminal_ids = [ids[v] for v in terminals]
    table = bytearray(1 << m)
    histogram = [0] * (m + 1)
    middle = [0, 0, 0]
    for mask in range(1 << m):
        values = [0] * len(vertices)
        for j, node in enumerate(terminal_ids):
            values[node] = (mask >> j) & 1
        for node, left, right, bob_turn in instructions:
            values[node] = (values[left] | values[right]) if bob_turn else (
                values[left] & values[right])
        win = values[0]
        table[mask] = win
        histogram[mask.bit_count()] += win

        # Check the proof's complete characterization of three-mark outcomes,
        # including losing triples, rather than just its two reported counts.
        if rounds == 2 and game in ('ab', 'aB') and mask.bit_count() == 3:
            rows = [[] for _ in range(3)]
            for j, (alice, bob) in enumerate(terminals):
                if mask & (1 << j):
                    rows[alice[1]].append(bob)
            predicted = False
            if all(len(row) == 1 for row in rows):
                c = [row[0] for row in rows]
                if game == 'ab':
                    predicted = all(abs(c[i][1] - c[i + 1][1]) <= 1
                                    for i in (0, 1))
                    middle[c[1][1]] += win
                else:
                    predicted = c[0][0] == c[1][0] == c[2][0]
            require(win == predicted, f'{game}: triple characterization {mask}')

    # Independent definition (1.6)--(1.8): enumerate every Bob strategy on
    # merged states. Propagate ALL Alice replies to compute each outcome set.
    bob_nodes = [v for depth in range(1, 2 * rounds, 2) for v in layers[depth]]
    terminal_bit = {v: 1 << j for j, v in enumerate(terminals)}
    supports = set()
    for decisions in product((0, 1), repeat=len(bob_nodes)):
        strategy = dict(zip(bob_nodes, decisions))
        reachable = {layers[0][0]}
        for depth in range(2 * rounds):
            if depth % 2:
                reachable = {edges[v][strategy[v]] for v in reachable}
            else:
                reachable = {child for v in reachable for child in edges[v]}
        supports.add(sum(terminal_bit[v] for v in reachable))
    by_strategy = bytearray(1 << m)
    for support in supports:
        by_strategy[support] = 1
    # Every superset of a strategy's possible outcomes is a Bob-winning marking.
    for j in range(m):
        bit = 1 << j
        for mask in range(1 << m):
            if mask & bit:
                by_strategy[mask] |= by_strategy[mask ^ bit]
    require(table == by_strategy, f'{game} n={rounds}: state-strategy disagreement')
    require(table[0] == 0 and table[-1] == 1, 'endpoint winner mismatch')
    require(sum(comb(m, k) for k in range(m + 1)) == len(table), 'coverage')
    require(all(0 <= h <= comb(m, k) for k, h in enumerate(histogram)), 'histogram')
    if rounds == 2 and game == 'ab':
        require(middle == [4, 9, 4], 'middle-row breakdown')
    print(f'n={rounds} {game}: states={len(vertices)}, labels={m}, '
          f'markings={len(table)}, Bob strategies={1 << len(bob_nodes)}')
    print(f'  winning histogram by number of marks: {histogram}')
    return histogram


def probability(histogram, p):
    m = len(histogram) - 1
    return sum((Fraction(h) * p**k * (1 - p)**(m - k)
                for k, h in enumerate(histogram)), Fraction(0))


def power_coefficients(histogram):
    # Expand sum h[k] p^k (1-p)^(m-k), using integer arithmetic.
    m = len(histogram) - 1
    coefficients = [0] * (m + 1)
    for k, h in enumerate(histogram):
        for j in range(m - k + 1):
            coefficients[k + j] += h * comb(m - k, j) * (-1)**j
    return coefficients


def bernstein_coefficients(power, degree):
    # Normalized Bernstein basis C(d,k) p^k (1-p)^(d-k).
    return [sum((Fraction(power[j] * comb(k, j), comb(degree, j))
                 for j in range(min(k, len(power) - 1) + 1)), Fraction(0))
            for k in range(degree + 1)]


def main():
    results = {(n, game): exhaust(game, n)
               for n in (1, 2) for game in ('AB', 'Ab', 'aB', 'ab')}
    first = results[1, 'AB']
    require(all(results[1, g] == first for g in ('Ab', 'aB', 'ab')),
            'one-round equality in law')
    require(first == [0, 0, 4, 4, 1], 'one-round direct value')
    ab, aB = results[2, 'ab'], results[2, 'aB']
    require(len(ab) - 1 == 9 and len(aB) - 1 == 12, 'label counts')
    require(ab[:4] == [0, 0, 0, 17], 'ab sparse wins')
    require(aB[:4] == [0, 0, 0, 16], 'aB sparse wins')
    require((9 - 3, 12 - 3) == (6, 9), 'unmarked labels')
    require(comb(12, 4) == 495 and 17 * 6 + 495 == 597, 'bound constants')

    # Verify each union bound as a polynomial certificate on the ENTIRE [0,1].
    # P_ab - 17 p^3 q^6 has nonnegative unnormalized Bernstein coefficients.
    require(all(h >= 0 for h in ab[4:]), 'ab lower bound')
    # For k marks, C(k,4) is the number of all-marked four-element subsets.
    # C(12,k) C(k,4) thus gives the union-bound coefficients for 495 p^4.
    union_residual = [comb(12, k) * (comb(k, 4) if k >= 4 else 0)
                      - (aB[k] if k >= 4 else 0) for k in range(13)]
    require(all(c >= 0 for c in union_residual), 'four-mark union bound')
    q6_minus_tangent = [(-1)**j * comb(6, j) for j in range(7)]
    q6_minus_tangent[0] -= 1
    q6_minus_tangent[1] += 6
    bernoulli = bernstein_coefficients(q6_minus_tangent, 6)
    require(all(c >= 0 for c in bernoulli), 'q^6 >= 1-6p on [0,1]')
    # 1-q^9 is nonnegative: its degree-9 Bernstein coefficients are 0,1,...,1.
    one_minus_q9 = [0] + [(-1)**(j + 1) * comb(9, j) for j in range(1, 10)]
    require(bernstein_coefficients(one_minus_q9, 9) == [0] + [1] * 9,
            'q^9 <= 1 on [0,1]')

    # Additional direct certificate for the full claimed difference bound.
    pa, pb = power_coefficients(ab), power_coefficients(aB)
    difference = [(pa[j] if j < len(pa) else 0) - pb[j] for j in range(13)]
    residual = difference.copy()
    residual[3] -= 1
    residual[4] += 597
    require(all(c >= 0 for c in bernstein_coefficients(residual, 12)),
            'global difference lower bound')
    print(f'P_ab(2,p) - P_aB(2,p), ascending power coefficients: {difference}')
    print('Exact nonnegative Bernstein certificates verify the bound on [0,1].')

    p = Fraction(1, 1000)
    values = {game: probability(results[2, game], p)
              for game in ('AB', 'Ab', 'aB', 'ab')}
    for game, value in values.items():
        print(f'P_{game}(2,1/1000) = {value}')
    require(values['Ab'] <= values['AB'] <= values['aB'], 'Proposition 1 control')
    require(values['ab'] >= 17 * p**3 * (1 - p)**6, 'numeric ab bound')
    require(values['aB'] <= 16 * p**3 * (1 - p)**9 + 495 * p**4,
            'numeric aB bound')
    lower = p**3 * (1 - 597 * p)
    gap = values['ab'] - values['aB']
    require(0 < p < Fraction(1, 597), 'counterexample parameter')
    require(lower == Fraction(403, 10**12) and gap >= lower > 0,
            'claimed strict reversal')
    print(f'Exact reversal: {gap} >= {lower} > 0.')
    print('PASS: all 74,304 markings, all state strategies, triple cases, '
          'and exact interval/numerical bounds checked.')


if __name__ == '__main__':
    main()
