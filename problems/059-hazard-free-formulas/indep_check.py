"""Independent exact audit of the *partial* bound in PROOF.md.

Uses paper.txt Definitions 1.1, 1.3, 1.8, 1.19, 1.20 and Section 2.
No solver imports, minimum-formula search, randomness, or floating point.
Constants follow the hardwiring convention of paper Section 1.3.
Run: py -3.12 tools/indep_check.py
"""

from fractions import Fraction
from itertools import permutations, product
from math import comb, factorial


# Explicit Table 1, in the indexing order (0, unstable, 1).
ZERO, U, ONE = 0, 1, 2
AND = ((0, 0, 0), (0, 1, 1), (0, 1, 2))
OR = ((0, 1, 2), (1, 1, 2), (2, 2, 2))
NOT = (2, 1, 0)


def require(condition, context):
    if not condition:
        raise AssertionError(context)


def parameters(n):
    m = n // 3
    h = 0
    power = 1
    while power < m + 1:
        power *= 9
        h += 1
    return m, h


def fold_or(parts):
    if not parts:
        return ('constant', ZERO)
    result = parts[0]
    for part in parts[1:]:
        result = ('or', result, part)
    return result


def formula_from_patterns(primes, depth, n):
    # Partition complete patterns, rather than constructing the solver's trie.
    if not primes:
        return ('constant', ZERO)
    if depth == n:
        require(len(primes) == 1, 'duplicate terminal')
        return ('constant', ONE)
    branches = []
    for digit in (ZERO, U, ONE):
        group = [p for p in primes if p[depth] == digit]
        if not group:
            continue
        branch = formula_from_patterns(group, depth + 1, n)
        if digit != U:
            literal = ('variable', depth)
            if digit == ZERO:
                literal = ('not', literal)
            branch = ('and', literal, branch)
        branches.append(branch)
    return fold_or(branches)


def truth_vector(node, inputs):
    kind = node[0]
    if kind == 'constant':
        return (node[1],) * len(inputs)
    if kind == 'variable':
        return tuple(x[node[1]] for x in inputs)
    left = truth_vector(node[1], inputs)
    if kind == 'not':
        return tuple(NOT[a] for a in left)
    right = truth_vector(node[2], inputs)
    gate = AND if kind == 'and' else OR
    require(kind in ('and', 'or'), ('unknown gate', kind))
    return tuple(gate[a][b] for a, b in zip(left, right))


def inspect_formula(node, seen=None):
    # Count occurrences, check that gates really form a tree, and record constants.
    if seen is None:
        seen = set()
    require(id(node) not in seen, 'shared node in constructed formula')
    seen.add(id(node))
    if node[0] in ('constant', 'variable'):
        return 1, int(node[0] == 'constant')
    leaves, constants = inspect_formula(node[1], seen)
    if node[0] != 'not':
        other_leaves, other_constants = inspect_formula(node[2], seen)
        leaves += other_leaves
        constants += other_constants
    return leaves, constants


def simplify(node):
    kind = node[0]
    if kind in ('constant', 'variable'):
        return node
    a = simplify(node[1])
    if kind == 'not':
        return ('constant', NOT[a[1]]) if a[0] == 'constant' else ('not', a)
    b = simplify(node[2])
    # All constants here are stable. Use only identities valid in Table 1.
    for constant, other in ((a, b), (b, a)):
        if constant[0] == 'constant':
            absorbing = ZERO if kind == 'and' else ONE
            return constant if constant[1] == absorbing else other
    return (kind, a, b)


def check_gate_facts():
    for a, b, c in product(range(3), repeat=3):
        require(AND[a][OR[b][c]] == OR[AND[a][b]][AND[a][c]],
                ('distributivity', a, b, c))
    for a in range(3):
        require(AND[a][ONE] == a and OR[a][ZERO] == a, 'identity')
        require(AND[a][ZERO] == ZERO and OR[a][ONE] == ONE, 'absorption')
    print('Table 1: all 27 distributivity instances and constant identities pass.', flush=True)


def check_all_functions(n):
    inputs = tuple(product((ZERO, U, ONE), repeat=n))
    booleans = tuple(product((ZERO, ONE), repeat=n))
    index = {p: i for i, p in enumerate(inputs)}
    resolution_sets = [frozenset(j for j, y in enumerate(booleans)
                                 if all(a == U or a == b for a, b in zip(p, y)))
                       for p in inputs]
    # Find maximal all-one subcubes by *all* strict containments, independently
    # of the single-erasure characterization used to state Definition 1.20.
    supersets = [[j for j, q in enumerate(resolution_sets) if r < q]
                 for r in resolution_sets]
    erased = [[index[p[:i] + (U,) + p[i + 1:]]
               for i in range(n) if p[i] != U] for p in inputs]
    ranks = [sum(a != U for a in p) for p in inputs]
    widths = [sum(k == rank for k in ranks) for rank in range(n + 1)]
    require(widths == [comb(n, k) * 2**k for k in range(n + 1)], ('ranks', n))

    # Enumerate the actual n! 2^n chains, not just the proposed probability.
    chain_masks = []
    visits = [0] * len(inputs)
    for order in permutations(range(n)):
        for bits in booleans:
            p = [U] * n
            chain = [index[tuple(p)]]
            for coordinate in order:
                p[coordinate] = bits[coordinate]
                chain.append(index[tuple(p)])
            chain_masks.append(sum(1 << i for i in chain))
            for i in chain:
                visits[i] += 1
    chain_total = factorial(n) * 2**n
    require(len(chain_masks) == chain_total, ('chain count', n))
    for i, k in enumerate(ranks):
        require(visits[i] * widths[k] == chain_total, ('chain probability', n, i))

    # Evaluate every possible flat term once, directly with the gate tables.
    terms = []
    for p in inputs:
        values = []
        for x in inputs:
            value = ONE
            for coordinate, digit in enumerate(p):
                if digit != U:
                    literal = x[coordinate] if digit == ONE else NOT[x[coordinate]]
                    value = AND[value][literal]
            covers = resolution_sets[index[x]] <= resolution_sets[index[p]]
            disjoint = resolution_sets[index[x]].isdisjoint(resolution_sets[index[p]])
            require((value == ONE) == covers and (value == ZERO) == disjoint,
                    ('term semantics', n, p, x))
            values.append(value)
        terms.append(tuple(values))

    m, h = parameters(n)
    max_leaves = max_simplified = max_primes = 0
    table_count = 1 << len(booleans)
    for table in range(table_count):
        context = (n, table)
        expected = []
        for resolutions in resolution_sets:
            outcomes = {(table >> j) & 1 for j in resolutions}
            expected.append(ONE if outcomes == {1} else ZERO if outcomes == {0} else U)
        expected = tuple(expected)
        prime_ids = [i for i, value in enumerate(expected)
                     if value == ONE and not any(expected[j] == ONE for j in supersets[i])]
        definition_ids = [i for i, value in enumerate(expected)
                          if value == ONE and all(expected[j] == U for j in erased[i])]
        require(prime_ids == definition_ids, ('Definition 1.20', context))
        primes = [inputs[i] for i in prime_ids]
        M = len(primes)
        prime_mask = sum(1 << i for i in prime_ids)
        require(all((chain & prime_mask).bit_count() <= 1 for chain in chain_masks),
                ('chain antichain', context))
        require(sum(visits[i] for i in prime_ids) <= chain_total and M <= max(widths),
                ('chain width bound', context))
        for i, value in enumerate(expected):
            if value == ONE:
                require(any(resolution_sets[i] <= resolution_sets[j] for j in prime_ids),
                        ('prime cover', context, inputs[i]))

        flat = (ZERO,) * len(inputs)
        for i in prime_ids:
            flat = tuple(OR[a][b] for a, b in zip(flat, terms[i]))
        require(flat == expected, ('flat DNF', context))
        formula = formula_from_patterns(primes, 0, n)
        require(truth_vector(formula, inputs) == expected, ('factored formula', context))
        size, constant_count = inspect_formula(formula)
        cleaned = simplify(formula)
        clean_size, clean_constants = inspect_formula(cleaned)
        require(truth_vector(cleaned, inputs) == expected, ('constant elimination', context))
        require(clean_size <= size, ('simplified leaf count', context))
        if table not in (0, table_count - 1):
            require(clean_constants == 0, ('internal constants remain', context))
        else:
            require(clean_size == clean_constants == 1, ('constant function', context))

        fixed_edges = [len({p[:depth] for p in primes if p[depth - 1] != U})
                       for depth in range(1, n + 1)]
        require(all(edges <= M and edges <= 2 * 3**depth
                    for depth, edges in enumerate(fixed_edges)), ('layer bound', context))
        if M:
            require(constant_count == M and size == M + sum(fixed_edges),
                    ('raw leaf accounting', context))
            split_bound = (h + 1) * M + 3**(n - h) - 1
            require(size <= split_bound, ('prefix split', context))
            require(split_bound**2 * (m + 1) <= (h + 2)**2 * 9**n,
                    ('split to final bound', context))
        else:
            require(table == 0 and size == 1, ('empty DNF', context))
        require(size**2 * (m + 1) <= (h + 2)**2 * 9**n,
                ('claimed bound', context))
        max_leaves = max(max_leaves, size)
        max_simplified = max(max_simplified, clean_size)
        max_primes = max(max_primes, M)
    print(f'n={n}: all {table_count} functions, {len(inputs)} ternary inputs each, '
          f'{chain_total} chains/function; maxima primes={max_primes}, '
          f'raw leaves={max_leaves}, simplified leaves={max_simplified}.', flush=True)
    return table_count, table_count * len(inputs)


def check_arithmetic():
    # Generate ranks by adding each ternary coordinate; compare to the closed form.
    row = [1]
    previous_max_probability = Fraction(1)
    for n in range(301):
        if n:
            next_row = [0] * (len(row) + 1)
            for k, count in enumerate(row):
                next_row[k] += count
                next_row[k + 1] += 2 * count
            row = next_row
        m, h = parameters(n)
        require(row == [comb(n, k) * 2**k for k in range(n + 1)], ('rank formula', n))
        total = sum(row)
        require(total == 3**n, ('rank total', n))
        probability = Fraction(max(row), total)
        require(probability <= previous_max_probability, ('convolution maximum', n))
        previous_max_probability = probability
        require(max(row)**2 * (m + 1) <= total**2, ('rank estimate', n))
        if n == 3 * m:
            require(row.index(max(row)) == 2 * m, ('mode', n))
        require(0 <= h <= n and 9**h >= m + 1 and (h == 0 or 9**(h - 1) < m + 1),
                ('minimal split', n))
        require(9**n >= n + 1 >= m + 1, ('split domain', n))
        require(sum(2 * 3**(depth - 1) for depth in range(1, n - h + 1))
                == 3**(n - h) - 1, ('geometric sum', n))
        require(3**(2 * h) >= m + 1, ('early-depth bound', n))
        if h:
            require(Fraction(2 * (h + 3), 3 * (h + 2)) <= 1, ('limit ratio', n))

    for m in range(301):
        def mode_probability(t):
            return Fraction(factorial(3 * t) * 4**t,
                            factorial(2 * t) * factorial(t) * 27**t)
        a, b = mode_probability(m), mode_probability(m + 1)
        ratio = Fraction(2 * (3 * m + 1) * (3 * m + 2), 9 * (m + 1) * (2 * m + 1))
        middle = Fraction(2 * m + 1, 2 * m + 2)
        require(b / a == ratio and ratio <= middle, ('factorial recurrence', m))
        require(middle**2 <= Fraction(m + 1, m + 2), ('square-root comparison', m))
        require(9 * (2 * m + 1)**2 - 4 * (3 * m + 1) * (3 * m + 2) == 1,
                ('first polynomial identity', m))
        require(4 * (m + 1)**3 - (2 * m + 1)**2 * (m + 2) == 3 * m + 2,
                ('second polynomial identity', m))
        require(a**2 * (m + 1) <= 1, ('mode induction bound', m))
    # Large h transitions need only integer split computations, not huge ranks.
    for exponent in range(1, 13):
        threshold = 9**exponent
        for m in (threshold - 2, threshold - 1, threshold):
            _, h = parameters(3 * m)
            require(9**(h - 1) < m + 1 <= 9**h, ('large split transition', m))
    print('Exact rank/split arithmetic n=0..300; factorial recurrence m=0..300; '
          'split transitions through 9^12 pass.', flush=True)


def main():
    check_gate_facts()
    check_arithmetic()
    functions = evaluations = 0
    for n in range(5):
        count, cases = check_all_functions(n)
        functions += count
        evaluations += cases
    print(f'PASS: {functions} truth tables, {evaluations} table/input pairs; '
          'all finite checks of the stated partial bound survived.', flush=True)
    print('This does NOT establish the 2^{n+o(n)} bound of Question 7.1.', flush=True)


if __name__ == '__main__':
    main()
