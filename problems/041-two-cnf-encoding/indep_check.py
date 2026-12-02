"""Independent exact review checks, derived from paper.txt Definition 1.

No solver-checker imports. Truth tables are integers: bit k represents the
assignment whose binary expansion is k. Existential projection folds their
high (auxiliary-variable) coordinates by OR. No floating-point arithmetic.
The finite tests support, but do not certify, the asymptotic analytic proof.
"""
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb


TOTALS = {}


def need(condition, context):
    if not condition:
        raise AssertionError(context)


@lru_cache(None)
def universe(n):
    return (1 << (1 << n)) - 1


@lru_cache(None)
def variable(n, i):
    # Alternating runs, constructed without evaluating any clauses.
    step = 1 << i
    run = ((1 << step) - 1) << step
    length = 2 * step
    while length <= (1 << n):
        if length == (1 << n):
            return run
        run |= run << length
        length *= 2
    raise AssertionError((n, i))


def literal(n, signed):
    v = variable(n, abs(signed) - 1)
    return v if signed > 0 else universe(n) ^ v


def truth_table(n, clauses):
    result = universe(n)
    for clause in clauses:
        need(len(clause) == 2 and abs(clause[0]) != abs(clause[1]),
             ('not a legal paper 2-clause', clause))
        result &= literal(n, clause[0]) | literal(n, clause[1])
    return result


def project(n, base, clauses):
    table = truth_table(n, clauses)
    for v in range(n - 1, base - 1, -1):
        half = 1 << v
        table = (table & ((1 << half) - 1)) | (table >> half)
    return table


def legal_clauses(n):
    return [(a * (i + 1), b * (j + 1))
            for i, j in combinations(range(n), 2)
            for a, b in product((-1, 1), repeat=2)]


def normalize(n, relation):
    """Construct the actual output clauses, including restoration and flips."""
    if not relation:
        return n + 2, [(a * (n + 1), b * (n + 2))
                       for a, b in product((-1, 1), repeat=2)], ()
    models = [x for x in range(1 << n) if relation & (1 << x)]
    pivot = models[-1]  # Deliberately not the solver checker's pivot.
    supports = [frozenset(k for k, x in enumerate(models)
                          if ((x ^ pivot) >> i) & 1) for i in range(n)]
    distinct = sorted(set(supports) - {frozenset()},
                      key=lambda a: (len(a), tuple(sorted(a))))
    representatives = [supports.index(a) for a in distinct]
    clauses = []
    top = n

    def flipped_literal(i, positive=True):
        return (i + 1) * (1 if positive != bool((pivot >> i) & 1) else -1)

    for i, support in enumerate(supports):
        if not support:
            top += 1
            required = flipped_literal(i, False)
            clauses.extend([(required, top), (required, -top)])
        elif i != supports.index(support):
            j = supports.index(support)
            a, b = flipped_literal(i), flipped_literal(j)
            clauses.extend([(-a, b), (a, -b)])
    restoration_count = len(clauses)
    colors = []
    for i, j in combinations(representatives, 2):
        pairs = {(((x ^ pivot) >> i) & 1, ((x ^ pivot) >> j) & 1)
                 for x in models}
        need((0, 0) in pairs and (0, 1) in pairs and
             bool(pairs & {(1, 0), (1, 1)}), ('normalization order', pairs))
        if (1, 0) not in pairs:
            colors.append(1)
            clauses.append((-flipped_literal(i), flipped_literal(j)))
        elif (1, 1) not in pairs:
            colors.append(2)
            clauses.append((-flipped_literal(i), flipped_literal(j, False)))
        else:
            colors.append(0)
    need(restoration_count <= 2 * n, 'restoration budget')
    return top, clauses, tuple(colors)


def normalization_checks():
    presentations = 0
    functions = 0
    # Exhaust ALL legal syntactic inputs through three variables.
    for n in range(4):
        clauses = legal_clauses(n)
        for choice in product((False, True), repeat=len(clauses)):
            source = [c for c, take in zip(clauses, choice) if take]
            relation = truth_table(n, source)
            top, output, _ = normalize(n, relation)
            need(project(top, n, output) == relation,
                 ('normalization/projection', n, source, output))
            presentations += 1
    # Also exhaust every DISTINCT 2-CNF function on four variables, not just
    # sampled formulas. Successively closing under conjunction with each legal
    # clause enumerates the functions of every subset of these clauses.
    n = 4
    relations = {universe(n)}
    for clause in legal_clauses(n):
        allowed = truth_table(n, [clause])
        relations |= {r & allowed for r in relations}
    for relation in sorted(relations):
        top, output, _ = normalize(n, relation)
        need(project(top, n, output) == relation,
             ('four-variable normalization', relation, output))
        functions += 1
    TOTALS['syntactic inputs through n=3'] = presentations
    TOTALS['distinct four-variable 2-CNF functions'] = functions


def triangle_checks():
    # Derive allowed edge types directly from every relation containing 000,
    # including relations not assumed to be 2-CNF. Types are sets of bit pairs.
    types = (frozenset(product((0, 1), repeat=2)),
             frozenset(((0, 0), (0, 1), (1, 1))),
             frozenset(((0, 0), (0, 1), (1, 0))))
    allowed = set()
    for r in range(1, 256, 2):
        rows = [x for x in range(8) if r & (1 << x)]
        projections = [frozenset(((x >> i) & 1, (x >> j) & 1) for x in rows)
                       for i, j in ((0, 1), (0, 2), (1, 2))]
        if all(p in types for p in projections):
            allowed.add(tuple(types.index(p) for p in projections))
    palettes = [tuple(c for c in range(3) if mask & (1 << c))
                for mask in range(1, 8)]
    compatible = set()
    for ids in product(range(7), repeat=3):
        a, b, c = (palettes[k] for k in ids)
        if all(triple in allowed for triple in product(a, b, c)):
            compatible.add(ids)
            sizes = tuple(map(len, (a, b, c)))
            if sizes[0] == sizes[1] == 3:
                need(c == (0,), ('two full palettes, left center', ids))
            if sizes[1] == sizes[2] == 3:
                need(a == (2,), ('two full palettes, right center', ids))
            need(not sizes[0] == sizes[2] == 3,
                 ('two full palettes, middle center', ids))
    TOTALS['realizable closed triangle types'] = len(allowed)
    TOTALS['triangle palette products tested'] = 7 ** 3

    # A finite weighted version of the charging argument, including bad edges.
    # A -1 label denotes a bad rectangle; within-part pairs are also bad.
    edges = list(combinations(range(4), 2))
    lookup = {e: k for k, e in enumerate(edges)}
    triangles = [tuple(lookup[e] for e in ((i, j), (i, k), (j, k)))
                 for i, j, k in combinations(range(4), 3)]
    valid = 0
    for labels in product(range(-1, 7), repeat=6):
        if any(-1 not in (ls := tuple(labels[e] for e in tri)) and
               ls not in compatible for tri in triangles):
            continue
        valid += 1
        for weights in ((1, 1, 1, 1), (1, 2, 3, 2)):
            m = sum(weights)
            bad = sum(w * (w - 1) // 2 for w in weights)
            full = single = 0
            exponent_product = 1
            for (i, j), label in zip(edges, labels):
                area = weights[i] * weights[j]
                if label == -1:
                    bad += area
                else:
                    a = len(palettes[label])
                    exponent_product *= a ** (2 * area)
                    full += area * (a == 3)
                    single += area * (a == 1)
            need(2 * full <= 2 * (single + bad) + m,
                 ('weighted charging', labels, weights))
            need(exponent_product <= 2 ** (m * m),
                 ('weighted log-alphabet bound', labels, weights))
    TOTALS['compatible four-part palette/bad labelings'] = valid


def graph_checks():
    checked = 0
    for n in range(7):
        edges = list(combinations(range(n), 2))
        for mask in range(1 << len(edges)):
            neighbors = [set() for _ in range(n)]
            for index, (i, j) in enumerate(edges):
                if mask & (1 << index):
                    neighbors[i].add(j)
                    neighbors[j].add(i)
            # Count distance-two pairs directly, rather than via degree bounds.
            pairs = {(i, j) for i, j in edges if neighbors[i] & neighbors[j]}
            need(2 * len(pairs) >= 2 * mask.bit_count() - n,
                 ('common-neighbor inequality', n, mask))
            checked += 1
    TOTALS['graphs through six vertices'] = checked


def regularity_checks():
    # Check the energy-increment step for every symmetric three-coloring on
    # four vertices and every partition. The lemma works for general epsilon;
    # use 1/5 here so nontrivial increments occur at this small order.
    eps = Fraction(1, 5)
    n = 4
    edges = list(combinations(range(n), 2))

    def partitions(items):
        if not items:
            yield ()
            return
        first, *rest = items
        for p in partitions(rest):
            yield (frozenset((first,)),) + p
            for k in range(len(p)):
                yield p[:k] + (p[k] | {first},) + p[k + 1:]

    def subsets(block):
        order = sorted(block)
        return [frozenset(order[k] for k in range(len(order)) if mask & (1 << k))
                for mask in range(1, 1 << len(order))]

    tested = increments = 0
    for colors in product(range(3), repeat=len(edges)):
        table = {(i, i): 0 for i in range(n)}
        for (i, j), c in zip(edges, colors):
            table[i, j] = table[j, i] = c

        def density(a, b, c):
            return Fraction(sum(table[i, j] == c for i in a for j in b),
                            len(a) * len(b))

        def energy(p):
            return sum(Fraction(len(a) * len(b), n * n) *
                       sum(density(a, b, c) ** 2 for c in range(3))
                       for a in p for b in p)

        for p in partitions(list(range(n))):
            tested += 1
            cuts = [[] for _ in p]
            irregular = 0
            for i, j in combinations(range(len(p)), 2):
                a, b = p[i], p[j]
                witness = next(((aa, bb) for aa in subsets(a) for bb in subsets(b)
                                if len(aa) >= eps * len(a) and
                                len(bb) >= eps * len(b) and
                                any(abs(density(aa, bb, c) - density(a, b, c)) > eps
                                    for c in range(3))), None)
                if witness:
                    irregular += len(a) * len(b)
                    cuts[i].append(witness[0])
                    cuts[j].append(witness[1])
            refinement = []
            for block, witnesses in zip(p, cuts):
                cells = {}
                for v in block:
                    signature = tuple(v in w for w in witnesses)
                    cells.setdefault(signature, set()).add(v)
                refinement.extend(cells.values())
            before, after = energy(p), energy(refinement)
            need(0 <= before <= after <= 1, ('energy', colors, p))
            need(len(refinement) <= len(p) * 2 ** len(p), 'refinement size')
            if irregular > eps * n * n:
                need(after - before > eps ** 5, ('energy increment', colors, p))
                increments += 1
    TOTALS['coloring/partition energy checks'] = tested
    TOTALS['nontrivial energy increments'] = increments


def matrix_encoding(matrix, columns, base, r, b, q, palette, t):
    """Build clause sets independently, retaining used dictionaries only."""
    rows = len(matrix)
    width = len(columns)
    clauses = []
    top = base
    pair_nodes = {}
    word_nodes = {}
    main = fallback = tail = output = preparation = 0
    off_palette = sum(c not in palette for row in matrix for c in row)
    atypical = 0

    def fresh():
        nonlocal top
        top += 1
        return top

    def arc(source, target):
        clauses.append((-source, target))

    groups = [list(range(start, min(start + q, rows)))
              for start in range(0, rows, q)]
    for group_id, group in enumerate(groups):
        for i, j in combinations(group, 2):
            z = pair_nodes[group_id, i, j] = fresh()
            arc(i + 1, z)
            arc(j + 1, z)
            preparation += 2

    def dictionary(start, word, kind):
        nonlocal output
        key = kind, start, tuple(word)
        if key not in word_nodes:
            z = word_nodes[key] = fresh()
            for offset, c in enumerate(word):
                if c:
                    arc(z, columns[start + offset] * (1 if c == 1 else -1))
                    output += 1
        return word_nodes[key]

    for start in range(0, width, r):
        end = min(width, start + r)
        if end - start < r:
            for i, row in enumerate(matrix):
                for chunk in range(start, end, b):
                    word = row[chunk:min(chunk + b, end)]
                    arc(i + 1, dictionary(chunk, word, 'fallback'))
                    tail += 1
            continue
        typical = {}
        for i, row in enumerate(matrix):
            word = tuple(row[start:end])
            if t * sum(c not in palette for c in word) <= r:
                typical.setdefault(word, []).append(i)
            else:
                atypical += 1
                for chunk in range(start, end, b):
                    part = row[chunk:min(chunk + b, end)]
                    arc(i + 1, dictionary(chunk, part, 'fallback'))
                    fallback += 1
        for word, requesters in typical.items():
            node = dictionary(start, word, 'main')
            for group_id, group in enumerate(groups):
                selected = [i for i in group if i in requesters]
                for offset in range(0, len(selected) - 1, 2):
                    i, j = selected[offset:offset + 2]
                    arc(pair_nodes[group_id, i, j], node)
                    main += 1
                if len(selected) % 2:
                    arc(selected[-1] + 1, node)
                    main += 1

    dictionary_size = sum(comb(r, j) * (3 - len(palette)) ** j *
                          len(palette) ** (r - j) for j in range(r // t + 1))
    strips = width // r
    need(main <= Fraction(rows * width, 2 * r) +
         strips * len(groups) * dictionary_size, 'main link count')
    need(atypical * r <= off_palette * t, 'rare-position charge')
    need(fallback <= off_palette * t * (Fraction(1, r) + Fraction(1, b)),
         'fallback link count')
    need(tail <= rows * (1 + Fraction(r, b)), 'tail link count')
    need(preparation <= rows * q, 'pair preparation count')
    # Outputs of the two independent dictionary collections are accounted
    # separately, exactly as in PROOF.md lines 53 and 55.
    need(output <= width * (dictionary_size + 3 ** b), 'dictionary outputs')
    need(len(clauses) == main + fallback + tail + output + preparation,
         'all clauses charged')
    return top, clauses


def matrix_relation(matrix, columns, base):
    wanted = 0
    for assignment in range(1 << base):
        ok = True
        for i, row in enumerate(matrix):
            if assignment & (1 << i):
                for c, v in zip(row, columns):
                    if c and bool(assignment & (1 << (v - 1))) != (c == 1):
                        ok = False
        if ok:
            wanted |= 1 << assignment
    return wanted


def dictionary_checks():
    checked = 0
    palettes = [frozenset(c for c in range(3) if mask & (1 << c))
                for mask in range(1, 8)]
    for flat in product(range(3), repeat=6):
        matrix = [flat[2 * i:2 * i + 2] for i in range(3)]
        for columns, base in (((4, 5), 5), ((1, 2), 3)):
            wanted = matrix_relation(matrix, columns, base)
            for palette in palettes:
                for q in (1, 2, 3):
                    # t=16 is a genuine proof parameter. t=2 additionally tests
                    # the gadget when a typical word contains a rare symbol.
                    for t in (2, 16):
                        top, clauses = matrix_encoding(matrix, columns, base,
                                                       2, 1, q, palette, t)
                        need(project(top, base, clauses) == wanted,
                             ('dictionary projection', matrix, columns, palette, q, t))
                        checked += 1
    # Exhaust three-column matrices with r=2: a full strip and a short tail,
    # reusing pair nodes and fallback words. Includes interval-square overlap.
    for flat in product(range(3), repeat=9):
        matrix = [flat[3 * i:3 * i + 3] for i in range(3)]
        for columns, base in (((4, 5, 6), 6), ((1, 2, 3), 3)):
            palette = frozenset((0, 1))
            top, clauses = matrix_encoding(matrix, columns, base,
                                           2, 1, 3, palette, 16)
            need(project(top, base, clauses) == matrix_relation(matrix, columns, base),
                 ('tail projection', matrix, columns))
            checked += 1
    # Two FULL strips, four rows, several row groups and signed outputs. These
    # are deterministic extra tests, not claimed exhaustive four-by-four tests.
    for seed in range(81):
        matrix = [[(seed // (3 ** ((i + j) % 4)) + i * j) % 3
                   for j in range(4)] for i in range(4)]
        for q in (1, 2, 3, 4):
            for columns, base in (((5, 6, 7, 8), 8), ((1, 2, 3, 4), 4)):
                top, clauses = matrix_encoding(matrix, columns, base,
                                               2, 1, q, frozenset((0, 1, 2)), 16)
                need(project(top, base, clauses) == matrix_relation(matrix, columns, base),
                     ('pair reuse across full strips', seed, q, columns))
                checked += 1
    TOTALS['brute-force projected dictionary encodings'] = checked


def arithmetic_checks():
    counts = widths = parameters = 0
    for s in range(4, 11):
        t = 1 << s
        alpha = Fraction(s + 8, t)
        delta = Fraction(1, t ** 3)
        eps = delta / 4
        eta = Fraction(1, t)
        need(alpha <= 1 and delta - eps > eps and 3 * delta < 1,
             ('parameters', s))
        need((1 + Fraction(3, t)) ** (t // 8) <= Fraction(8, 5) < 2,
             ('binomial estimate', s))
        for r in sorted({1, 2, 3, 8, 15, 16, 17, t - 1, t, t + 1, 2 * t + 3}):
            for a in (1, 2, 3):
                exact = sum(comb(r, j) * (3 - a) ** j * a ** (r - j)
                            for j in range(r // t + 1))
                crude = a ** r * sum(comb(r, j) * 3 ** j
                                    for j in range(r // t + 1))
                # Avoid logs and fractional powers by raising to t.
                need(exact <= crude and
                     crude ** t <= a ** (r * t) * 2 ** ((s + 8) * r),
                     ('typical-word inequality', s, r, a))
                if r <= 8:
                    enumeration = sum(t * sum(c >= a for c in w) <= r
                                      for w in product(range(3), repeat=r))
                    need(exact == enumeration, ('word enumeration', s, r, a))
                counts += 1
        for L in (8, 17, 64, 127):
            n = 1 << L
            rhs = n ** (t - 1)
            # r=floor((1-1/t)*L/(lg(a)+(s+8)/t)). The inequality
            # (a^t*2^(s+8))^r <= n^(t-1) defines it exactly.
            for a in (1, 2, 3):
                radix = a ** t * 2 ** (s + 8)
                power, r = 1, 0
                while power * radix <= rhs:
                    power *= radix
                    r += 1
                need(power <= rhs < power * radix, ('width floor', s, L, a))
                typical = sum(comb(r, j) * (3 - a) ** j * a ** (r - j)
                              for j in range(r // t + 1))
                need(typical ** t <= rhs, ('dictionary cap', s, L, a))
                widths += 1
        bound = ((1 + alpha) / 4 + Fraction(1, t) + 2 * eps +
                 Fraction(15, 2) * delta * t) / (1 - eta)
        # An explicit envelope tending to 1/4, independently simplifying (66).
        need(Fraction(1, 4) < bound <= Fraction(1, 4) + Fraction(s + 20, t),
             ('final constant envelope', s, bound))
        parameters += 1
    # Bad-pair and interval-square estimates, including small m and dropped
    # empty intervals. The asymptotic proof uses K=t, but this holds for all K.
    intervals = 0
    for m in range(65):
        for K in range(1, 33):
            size = (m + K - 1) // K
            blocks = [min(size, m - i) for i in range(0, m, max(1, size))]
            bad = sum(h * (h - 1) // 2 for h in blocks)
            area = sum(h * h for h in blocks)
            need(2 * bad <= Fraction(m * m, K), ('interval pairs', m, K))
            need(area == 2 * bad + m, ('interval area', m, K))
            intervals += 1
    TOTALS['exact typical-word counts/bounds'] = counts
    TOTALS['exact logarithmic-width computations'] = widths
    TOTALS['parameter scales / interval counts'] = (parameters, intervals)


def main():
    for check in (normalization_checks, triangle_checks, graph_checks,
                  regularity_checks, dictionary_checks, arithmetic_checks):
        print('Running ' + check.__name__ + ' ...', flush=True)
        check()
    for description, count in TOTALS.items():
        print(f'{description}: {count}')
    print('PASS: every independent finite check survived. The limit still relies on the written proof.')


if __name__ == '__main__':
    main()
