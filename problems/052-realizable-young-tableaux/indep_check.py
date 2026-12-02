"""Independent exact audit of the finite claims in SOLUTION.md.

The input object is read from SOLUTION.md, not from the solver's checker.
Paper definitions: ranks of distinct increasing outer sums; a forbidden pair
consists of disjoint, equally sized cell sets with a rank-increasing matching
and identical row and column marginals (Conjecture 4.1).

Completeness of the exhaustive search: additive auxiliary scores are weakly
rank-increasing. Balanced marginals force total score difference zero, so every
matched pair must have equal score. We inspect ALL rank-increasing pairs before
restricting the search. For this object all equal-score classes are doubletons,
so subsets of their unique oriented pairs exhaust all possible witnesses.
"""
from fractions import Fraction
from itertools import product
from math import gcd, lcm
from pathlib import Path
import re


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def kernel(matrix):
    """Right nullspace by rational Gauss-Jordan elimination, no numerical solver."""
    a = [[Fraction(x) for x in row] for row in matrix]
    width = len(a[0])
    pivots = []
    for col in range(width):
        pivot = next((r for r in range(len(pivots), len(a)) if a[r][col]), None)
        if pivot is None:
            continue
        r = len(pivots)
        a[r], a[pivot] = a[pivot], a[r]
        divisor = a[r][col]
        a[r] = [x / divisor for x in a[r]]
        for other in range(len(a)):
            if other != r:
                factor = a[other][col]
                a[other] = [x - factor * y for x, y in zip(a[other], a[r])]
        pivots.append(col)
    basis = []
    for free in range(width):
        if free not in pivots:
            v = [Fraction(0)] * width
            v[free] = Fraction(1)
            for r, pivot in enumerate(pivots):
                v[pivot] = -a[r][free]
            basis.append(v)
    return basis, len(pivots)


def main():
    text = (Path(__file__).resolve().parent / 'SOLUTION.md').read_text(encoding='utf-8')
    blocks = re.findall(r'```\s*\n(.*?)```', text, re.S)
    require(len(blocks) == 2, 'Expected tableau and score-list blocks')
    board = [list(map(int, row.split())) for row in blocks[0].strip().splitlines()]
    printed_offsets = [list(map(int, row.split())) for row in blocks[1].strip().splitlines()]
    labels = []
    for name in ('R', 'C'):
        match = re.search(r'\b' + name + r'=\(([^)]+)\)', text)
        require(match is not None, f'Missing {name} labels')
        labels.append(list(map(int, match[1].split(','))))
    row_labels, col_labels = labels
    height, width = len(board), len(board[0])
    require((height, width) == (8, 10), 'Claimed dimensions')
    require(len(row_labels) == height and len(col_labels) == width, 'Label dimensions')
    require(all(len(row) == width for row in board), 'Rectangular tableau')
    require(sorted(x for row in board for x in row) == list(range(1, height * width + 1)),
            'Ranks must be exactly 1,...,mn')
    for i in range(height):
        for j in range(width):
            require(j == 0 or board[i][j-1] < board[i][j], 'Row is not increasing')
            require(i == 0 or board[i-1][j] < board[i][j], 'Column is not increasing')
    for seq in labels:
        require(all(seq[i] < seq[i+1] for i in range(len(seq)-1)), 'Labels not increasing')

    positions = [None] * (height * width + 1)
    for i in range(height):
        for j in range(width):
            positions[board[i][j]] = (i, j)
    scores = [None] + [row_labels[i] + col_labels[j] for i, j in positions[1:]]
    ties = {}
    for rank in range(1, len(positions)):
        ties.setdefault(scores[rank], []).append(rank)
    require(all(len(cell_class) <= 2 for cell_class in ties.values()), 'A tie is not a doubleton')
    edges = sorted(tuple(group) for group in ties.values() if len(group) == 2)
    tested_pairs = 0
    equal_pairs = []
    for earlier in range(1, len(positions)):
        for later in range(earlier + 1, len(positions)):
            tested_pairs += 1
            require(scores[earlier] <= scores[later], 'Auxiliary score reverses rank order')
            if scores[earlier] == scores[later]:
                equal_pairs.append((earlier, later))
    require(edges == equal_pairs and len(edges) == 10, 'All and only ten candidate comparisons')
    require(all(b == a + 1 for a, b in edges), 'Tied ranks are not adjacent')
    require(len({rank for edge in edges for rank in edge}) == 20, 'Tied pairs share a cell')

    # Verify the printed score lists by actually sorting each two-column block.
    require(len(printed_offsets) == 5, 'Number of printed score lists')
    for block in range(5):
        start = 2 * block
        ranks = sorted(board[i][j] for i in range(height) for j in (start, start+1))
        require(ranks == list(range(16*block+1, 16*block+17)), 'Block rank range')
        offsets = [scores[k] - col_labels[start] for k in ranks]
        require(offsets == printed_offsets[block], 'Printed score list differs')
        require(max(offsets) <= 32 and min(offsets) == 0, 'Block offset bounds')
        require(col_labels[start] == 40 * block, 'Block start spacing')

    # Incidence columns encode later-minus-earlier formal outer sums in all
    # independent row AND column variables, not in the auxiliary scores.
    vectors = []
    for earlier, later in edges:
        v = [0] * (height + width)
        for rank, sign in ((earlier, -1), (later, 1)):
            i, j = positions[rank]
            v[i] += sign
            v[height+j] += sign
        vectors.append(v)

    # Read the five printed polynomials as claims, then recompute them from cells.
    groups = []
    printed_polynomials = []
    for line in text.splitlines():
        fields = [x.strip() for x in line.strip('|').split('|')]
        if len(fields) != 4 or not fields[0].isdigit():
            continue
        require(int(fields[0]) == len(groups)+1, 'Group numbering')
        starts = list(map(int, fields[1].split(',')))
        group = [(k, k+1) for k in starts]
        require(len(group) == 2 and all(edge in edges for edge in group), 'Printed tie group')
        used_columns = set(map(int, fields[2].split(',')))
        directions = []
        for a, b in group:
            ja, jb = positions[a][1], positions[b][1]
            require({col_labels[ja], col_labels[jb]} == used_columns, 'Group column labels')
            directions.append(jb - ja)
        require(sorted(directions) == [-1, 1], 'Arrows do not cross opposite ways')
        expr = fields[3].strip('$').replace(' ', '')
        tokens = list(re.finditer(r'([+-]?)(\d*)x_(?:\{(\d+)\}|(\d+))', expr))
        require(''.join(t[0] for t in tokens) == expr, 'Unparsed polynomial text')
        expected = [0] * (height + width)
        for term in tokens:
            label = int(term[3] or term[4])
            coefficient = int(term[2] or '1') * (-1 if term[1] == '-' else 1)
            expected[row_labels.index(label)] += coefficient
        actual = [sum(vectors[edges.index(edge)][k] for edge in group)
                  for k in range(height + width)]
        require(actual == expected, f'Group {fields[0]} polynomial incorrect')
        groups.append(group)
        printed_polynomials.append(expected)
    require(len(groups) == 5 and sorted(edge for group in groups for edge in group) == edges,
            'Printed groups do not partition all tied comparisons')
    first_group = [[tuple((row_labels[positions[k][0]], col_labels[positions[k][1]]))
                    for k in edge] for edge in groups[0]]
    require(first_group == [[(0, 1), (1, 0)], [(2, 0), (1, 1)]], 'Printed first-group example')

    equations = [[v[k] for v in vectors] for k in range(height + width)]
    basis, matrix_rank = kernel(equations)
    require(len(basis) == 1, 'Expected a one-dimensional dependence space')
    scale = lcm(*(x.denominator for x in basis[0]))
    weights = [int(x * scale) for x in basis[0]]
    common = gcd(*weights)
    weights = [x // common for x in weights]
    if all(x < 0 for x in weights):
        weights = [-x for x in weights]
    require(all(x > 0 for x in weights), 'No strictly positive dependence certificate')
    require(all(sum(w * a for w, a in zip(weights, row)) == 0 for row in equations),
            'Exact non-realizability certificate fails')
    for group, weight in zip(groups, (1, 1, 1, 1, 2)):
        require(all(weights[edges.index(edge)] == weight for edge in group), 'Claimed identity weights')
    first_four = [sum(p[k] for p in printed_polynomials[:4]) for k in range(height + width)]
    expected_four = [0] * (height + width)
    for label, value in ((1, 2), (18, 2), (7, -2), (12, -2)):
        expected_four[row_labels.index(label)] = value
    require(first_four == expected_four, 'Printed first-four-polynomial identity')

    # Actual set conditions, rather than just the claimed binary equations.
    trials = balanced = column_balanced = 0
    for chosen in product((False, True), repeat=len(edges)):
        trials += 1
        selected = [edge for use, edge in zip(chosen, edges) if use]
        a = {positions[edge[0]] for edge in selected}
        b = {positions[edge[1]] for edge in selected}
        require(len(a) == len(b) == len(selected) and not a.intersection(b), 'Disjoint-set condition')
        row_balance = all(sum(i == r for i, j in a) == sum(i == r for i, j in b)
                          for r in range(height))
        col_balance = all(sum(j == c for i, j in a) == sum(j == c for i, j in b)
                          for c in range(width))
        paired = all(chosen[edges.index(group[0])] == chosen[edges.index(group[1])]
                     for group in groups)
        require(col_balance == paired, 'Column balance does not force both-or-neither')
        column_balanced += col_balance
        if row_balance and col_balance:
            balanced += 1
            require(not selected, f'Conjecture witness found: {selected}')
    require((trials, column_balanced, balanced) == (1024, 32, 1), 'Exhaustive counts differ')

    print(f'PASS: {height}x{width} standard Young tableau; {tested_pairs} ordered rank pairs checked.')
    print('PASS: five printed score lists, ten doubleton ties, five formal polynomials and column cancellations.')
    print(f'PASS: rational incidence rank {matrix_rank}, nullity 1; positive integer weights {weights}.')
    print('PASS: exact positive zero-sum certificate proves non-realizability, with no floating point.')
    print(f'PASS: all {trials} subsets checked against disjoint sets and row/column marginals;')
    print(f'      {column_balanced} column-balanced, {balanced} fully balanced (empty only).')
    print('CLAIM SURVIVES: non-realizable tableau has no nonempty Conjecture 4.1 witness.')


if __name__ == '__main__':
    main()
