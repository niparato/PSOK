"""Independent exact audit of PROOF.md, starting from clauses as sets of integers.

No solver-supplied module is imported. SAT calls use python-sat (Boolean, exact).
Frontiers below use histograms of clause lengths and a best-first grammar search,
not the supplied deficit-vector implementation. This is a finite audit, not a
computer proof of the unrestricted conjecture or of the infinite inequalities.
"""
from collections import Counter
from fractions import Fraction as Q
from functools import lru_cache
from heapq import heappop, heappush
from itertools import combinations, count, product
from math import factorial, prod
from pysat.solvers import Solver


def require(ok, message):
    if not ok:
        raise AssertionError(message)


L = [1]
for width in range(1, 61):
    L.append(sum(factorial(width) // factorial(a) for a in range(width + 1)))


def inspect_formula(formula, cap=None, width=None, minimal=True):
    """Check the actual clauses, UNSAT, and every single-clause deletion."""
    f = [frozenset(c) for c in formula]
    require(len(set(f)) == len(f), 'duplicate clauses')
    occ = Counter(lit for c in f for lit in c)
    variables = set(map(abs, occ))
    require(all(0 not in c and not any(-x in c for x in c) for c in f), 'bad clause')
    require(all(occ[x] <= 1 for x in variables), 'positive cap')
    if cap is not None:
        require(all(occ[-x] <= cap for x in variables), 'negative cap')
    if width is not None:
        require(all(len(c) == width for c in f), 'not exact width')
    require(len(f) - len(variables) == 1, 'deficiency is not one')
    # One selector per clause permits all deletion tests on the same solver.
    offset = max(variables, default=0) + 1
    selectors = [offset + j for j in range(len(f))]
    with Solver(bootstrap_with=[list(c) + [-s] for c, s in zip(f, selectors)]) as sat:
        require(not sat.solve(assumptions=selectors), 'formula has a model')
        if minimal:
            for j in range(len(f)):
                assumptions = [s if i != j else -s for i, s in enumerate(selectors)]
                require(sat.solve(assumptions=assumptions), f'deletion {j} still UNSAT')
                model = set(sat.get_model())
                require(all(bool(c & model) == (i != j) for i, c in enumerate(f)),
                        'deletion model does not satisfy exactly the other clauses')
    return f


def canonical(width, ids):
    if not width:
        return [frozenset()]
    root = [next(ids) for _ in range(width)]
    f = [frozenset(root)]
    for x in root:
        f.extend(c | {-x} for c in canonical(width - 1, ids))
    return f


def construction_tests():
    for k in range(5):
        f = canonical(k, count(1))
        require(len(f) == L[k], 'G size')
        inspect_formula(f, L[k - 1] if k else None, k)
    for g in range(1, 7):
        ids = count(1)
        f = canonical(4, ids)
        roots = sorted(f[0])
        for x in roots:
            leaves = sorted((c for c in f if -x in c and all(t < 0 for t in c)),
                            key=lambda c: tuple(sorted(c)))[:g]
            require(len(leaves) == g, 'too few all-negative leaves')
            for c in leaves:
                f.remove(c)
                z = next(ids)
                f.extend([c.difference({-x}) | {z}, c.difference({-x}) | {-z}])
        require(len(f) == 65 + 4 * g, 'split-leaf size')
        require(sum(all(t > 0 for t in c) for c in f) == 1, 'root count')
        inspect_formula(f, 16 - g, 4)
    print('Actual G_0..G_4 and six leaf-split formulas: degrees, widths, MU, deletions OK')


def all_clauses(n, k):
    for variables in combinations(range(1, n + 1), k):
        for negative in product((False, True), repeat=k):
            yield tuple(-v if s else v for v, s in zip(variables, negative))


def falsifying(c, n):
    result = 0
    for row in range(1 << n):
        if not any(bool(row & (1 << (abs(t) - 1))) == (t > 0) for t in c):
            result |= 1 << row
    return result


def small_search(n, k, saturated_root=False):
    positives, negatives = [], []
    used, initial = 0, 0
    if saturated_root:
        root = tuple(range(1, k + 1))
        used = (1 << k) - 1
        initial = falsifying(root, n)
    for c in all_clauses(n, k):
        p = sum(1 << (x - 1) for x in c if x > 0)
        mask = falsifying(c, n)
        if p == 0:
            negatives.append(mask)
        elif not p & used:
            positives.append((p, mask))
    full = (1 << (1 << n)) - 1
    negative_sets = [(0, 0)]
    if saturated_root:
        negative_sets = [(0, 0)]
        for mask in negatives:
            initial |= mask
    else:
        for mask in negatives:
            negative_sets += [(old | mask, size + 1) for old, size in negative_sets]
    cases, best = 0, None

    def choose(start, taken, covered, size):
        nonlocal cases, best
        for mask, extra in negative_sets:
            cases += 1
            if covered | mask == full:
                value = size + extra
                best = value if best is None else min(best, value)
        for j in range(start, len(positives)):
            p, mask = positives[j]
            if not p & taken:
                choose(j + 1, taken | p, covered | mask, size + 1)
    choose(0, used, initial, int(saturated_root))
    return cases, best


def small_tests():
    for k in range(1, 4):
        cases, best = small_search(4, k)
        require(best is None or best >= L[k], 'small CNF violates factorial bound')
        if k <= 2:
            require(best == L[k], 'small minimum')
        print(f'All clauses/subsets on four variables, width {k}: {cases} cases, min {best}')
    for n, expected in ((4, 104), (5, 260320)):
        require(small_search(n, 4) == (expected, None), 'width-four exhaustive search')
    for n, expected in ((6, 127), (7, 9895)):
        require(small_search(n, 4, True) == (expected, None), 'saturated root search')
    with Solver(bootstrap_with=list(all_clauses(4, 4))) as sat:
        require(not sat.solve(), 'all-sign-pattern example')
    print('Width four: full 4/5-variable and saturated rooted 6/7-variable searches match')


# A histogram stores counts of deficits 1,...,k; full clauses are irrelevant
# to later tags, but remain in the independently maintained grammar cost.
def add_tag(hist, budget):
    out = list(hist)
    for e in range(len(hist), 0, -1):
        amount = min(hist[e - 1], budget)
        budget -= amount
        out[e - 1] -= amount
        if e > 1:
            out[e - 2] += amount
    return tuple(out)


def excess(hist):
    return tuple(sum(number * max(0, e - j) for e, number in enumerate(hist, 1))
                 for j in range(len(hist)))


def split_search(k, q):
    """Best-first weighted closure of the paper's disjoint splitting grammar."""
    base = (0,) * (k - 1) + (1,)
    queue = [(1, excess(base), base)]
    best = {base: (1, None)}
    settled = []
    while queue:
        cost, vector, h = heappop(queue)
        if best[h][0] != cost:
            continue
        if any(oldcost <= cost and all(x <= y for x, y in zip(oldvec, vector))
               for oldcost, oldvec, _ in settled):
            continue
        settled.append((cost, vector, h))
        if not any(h):
            return cost, settled, best
        # All children have smaller cost than a parent, so this enumerates every
        # potentially optimal split before the parent's queue item is settled.
        for othercost, _, other in settled:
            for left, right in ((h, other), (other, h)):
                a, b = add_tag(left, 1), add_tag(right, q)
                parent = tuple(x + y for x, y in zip(a, b))
                total = cost + othercost
                if parent not in best or total < best[parent][0]:
                    best[parent] = (total, (left, right))
                    heappush(queue, (total, excess(parent), parent))
    raise AssertionError('splitting grammar exhausted')


def put_tag(f, literal, budget, k):
    eligible = sorted((j for j, c in enumerate(f) if len(c) < k), key=lambda j: len(f[j]))
    for j in eligible[:budget]:
        f[j] = f[j] | {literal}


def reconstruct(hist, rules, q, k, ids):
    rule = rules[hist][1]
    if rule is None:
        return [frozenset()]
    x = next(ids)
    left = reconstruct(rule[0], rules, q, k, ids)
    right = reconstruct(rule[1], rules, q, k, ids)
    put_tag(left, x, 1, k)
    put_tag(right, -x, q, k)
    return left + right


def compositions(total, length):
    if length == 1:
        yield (total,)
    else:
        for first in range(total + 1):
            for tail in compositions(total - first, length - 1):
                yield (first,) + tail


def frontier_tests():
    for q, expected in ((3, 22), (4, 19), (5, 16)):
        size, _, rules = split_search(3, q)
        require(size == expected, 'paper width-three MU(1) row')
        inspect_formula(reconstruct((0, 0, 0), rules, q, 3, count(1)), q, 3)
    expected = [373, 197, 137, 113, 97, 89, 85, 81, 77, 73, 69, 65]
    grids = [558, 250, 182, 150, 126, 110, 106, 102, 98, 94, 90]
    relaxed = [407, 217, 152, 126, 108, 100, 95, 90, 86]
    for q, target in enumerate(expected, 5):
        size, states, rules = split_search(4, q)
        require(size == target, f'MU(1) optimum at q={q}: {size}')
        checked = {}

        def base(h):
            if h not in checked:
                checked[h] = inspect_formula(reconstruct(h, rules, q, 4, count(1)), q)
                f = checked[h]
                actual = tuple(sum(len(c) == 4 - e for c in f) for e in range(1, 5))
                require(actual == h, 'histogram does not describe actual clauses')
            return checked[h]

        optimal = base((0, 0, 0, 0))
        require(all(len(c) == 4 for c in optimal), 'MU optimum width')
        if q == 9:
            require(sum(all(t > 0 for t in c) for c in optimal) == 1, 'q9 one-root witness')
        if q == 16:
            print(f'q={q}: MU(1) {size}; {len(states)} retained histogram states')
            continue
        slots = {}
        for i, j in product(range(q + 1), repeat=2):
            choices = [(cost, h) for cost, _, h in states if not any(add_tag(add_tag(h, i), j))]
            require(bool(choices), 'no two-tag base')
            cost, h = min(choices)
            f = list(base(h))
            x = max((abs(t) for c in f for t in c), default=0) + 1
            put_tag(f, x, i, 4)
            put_tag(f, x + 1, j, 4)
            require(all(len(c) == 4 for c in f), 'slot width')
            uses = (sum(x in c for c in f), sum(x + 1 in c for c in f))
            require(uses[0] <= i and uses[1] <= j, 'tag budget')
            # Direct SAT projection, rather than assuming minimality suffices.
            with Solver(bootstrap_with=[list(c) for c in f]) as sat:
                for a, b in product((False, True), repeat=2):
                    got = sat.solve(assumptions=[x if a else -x, x + 1 if b else -x - 1])
                    require(got == bool((a and uses[0]) or (b and uses[1])), 'slot truth table')
            slots[i, j] = (cost, tuple(bool(u) for u in uses))

        def root_mask(literals, used):
            return sum(1 << row for row in range(16)
                       if any(on and (bool(row & (1 << (abs(t) - 1))) == (t > 0))
                              for t, on in zip(literals, used)))
        poscost, posuses = slots[1, 1]
        mask = root_mask((1, 2), posuses) & root_mask((3, 4), posuses)
        masks = {(s, t, i, j): root_mask((-s, -t), slots[i, j][1])
                 for s, t in product((1, 2), (3, 4))
                 for i, j in product(range(q + 1), repeat=2)}
        best_grid = None
        for a, b, c, d in product(range(q + 1), repeat=4):
            budgets = ((1, 3, a, c), (1, 4, q - a, d),
                       (2, 3, b, q - c), (2, 4, q - b, q - d))
            truth = mask
            value = 2 * poscost
            for s, t, i, j in budgets:
                truth &= masks[s, t, i, j]
                value += slots[i, j][0]
            require(truth == 0, 'lift has a satisfying root row')
            best_grid = value if best_grid is None else min(best_grid, value)
        require(best_grid == grids[q - 5], 'two-by-two search value')
        if q <= 13:
            # Enumerate all row compositions, including slack, from scratch.
            rows = {a: min(sum(slots[i, q][0] for i in parts[:-1])
                           for parts in compositions(q, a + 1)) for a in range(1, 5)}
            bound = min(2 + (8 - p - ell) * slots[q, 0][0]
                        + max(p * rows[ell], ell * rows[p])
                        for p, ell in product(range(1, 5), repeat=2))
            require(bound == relaxed[q - 5] and bound > size, 'full-root relaxed grid')
        print(f'q={q}: MU(1) {size}, two-by-two {best_grid}; {len(checked)} actual bases checked')


def numeric_tests():
    require(L[:5] == [1, 2, 5, 16, 65], 'L values')
    for k in range(1, 61):
        require(L[k] == 1 + k * L[k - 1], 'factorial sum recurrence')
    for k in range(1, 11):
        values = {}
        for bits in range(1 << max(0, k - 1)):
            s = {0, k} | {j for j in range(1, k) if bits & (1 << (j - 1))}
            values[frozenset(s)] = sum(prod(min(x for x in s if x >= j)
                                           for j in range(a + 1, k + 1)) for a in s)
        for s, value in values.items():
            require(value >= L[k], 'gap bound')
            for j in set(range(1, k)) - s:
                require(value >= values[s | {j}], 'individual gap filling')
    G = {4: 4, 5: 5, 6: 6, 7: 8, 8: 8, 9: 10, 10: 13}
    for k in range(4, 61):
        gmax = G.get(k, 2 * k - 6)
        t, c = L[k - 1], Q(L[k - 2] - 1, factorial(k - 2))
        require(2 <= c < 3 and Q(1, 2) <= 1 - c / k < 1, 'discount range')
        require(gmax <= min(factorial(k - 1), 2 * k - 2), 'leaf/discount domain')
        require(L[k - 2] + factorial(k - 2) <= t - factorial(k - 1), 'inner negative degree')
        require(2 * L[k - 2] + k <= t, 'blocker bound')
        if k >= 5:
            require(t - gmax >= 2 ** k, 'conjectured cap range')
        for j in range(1, k):
            require(k * (L[j - 1] - c * factorial(j - 1) / k) >= L[j], 'marked pool')
        for g in range(1, gmax + 1):
            for m in range(2, g):
                if c * m >= g:
                    continue
                for s in range(k - 1):
                    if factorial(s) <= m:
                        u = L[s] if m == factorial(s) else m
                        require((k * u - g) * factorial(k - 1) >= factorial(s + 1) * t,
                                f'equation (3), k={k},g={g},M={m},s={s}')
            for e in range(1, g + 1):
                if c * e < g:
                    require(2 * (t + g - k * e) + (e + 1) * 2 * L[k - 2] <= 4 * t,
                            'two-sided blocker packing')
    print('Gap subsets through width 10; every g, factorial/guard/blocker bound through width 60 OK')


def two_width_minimum(d, short_price):
    @lru_cache(None)
    def continuation(b, pool):
        options = []
        if b == d:
            options.append(short_price * prod(pool))
        if b == d + 1:
            return prod(pool)
        for ns in range(d + 2 if b < d else 1):
            for nl in range(d + 2):
                entries = sorted(pool + (d - b,) * ns + (d + 1 - b,) * nl)
                if entries:
                    u, *rest = entries
                    options.append(short_price * ns + nl + u * continuation(b + 1, tuple(rest)))
        return min(options)
    return continuation(0, ())


def uniform_cones(k):
    target = L[k] - 1
    c = Q(L[k - 2] - 1, factorial(k - 2))
    discount = 1 - c / k
    visited = set()

    def extend(b, pool, weight, charge):
        state = (b, pool, weight, charge)
        if state in visited:
            return
        visited.add(state)
        if charge >= target or discount * weight * prod(pool) >= target:
            return
        if b == k:
            require(charge + discount * weight * prod(pool) >= target, 'mixed-sink cone discount')
            return
        for multiplicity in range(k + 1):
            entries = sorted(pool + (k - b,) * multiplicity)
            if entries:
                extend(b + 1, tuple(entries[1:]), weight * entries[0], charge + multiplicity * weight)
    for roots in range(2, k + 1):
        extend(1, (k,) * (roots - 1), k, 0)
    return len(visited)


def cone_and_tile_tests():
    for d in range(1, 5):
        require(two_width_minimum(d, 2) == 2 * L[d], 'two-width price-2 cone minimum')
    require(two_width_minimum(3, 3) == 42, 'price-3 cone minimum')
    for k in range(4, 9):
        states = uniform_cones(k)
        print(f'Uniform mixed-sink cone signatures, width {k}: {states} states OK')
    signatures = []
    for ns in product(range(17), repeat=3):
        pool, weight, cost = [4], 4, 0
        for b, number in enumerate(ns, 1):
            cost += number * weight
            pool += [4 - b] * number
            pool.sort()
            if not pool:
                break
            weight *= pool.pop(0)
        else:
            if 2 * cost + weight * prod(pool) <= 128:
                signatures.append(ns)
    require(signatures == [(0, 1, 1), (0, 2, 0), (1, 1, 0)], 'tight signatures')
    require(4 + 16 + 96 // 2 > 64, 'third tight signature exclusion')
    tile = [frozenset((-1, -2, 3, 4)), frozenset((-1, -2, -3, 5)),
            frozenset((-1, -2, -4, 6)), frozenset((-1, -2, -3, -5)),
            frozenset((-1, -2, -4, -6))]
    require(all(len(c) == 4 for c in tile), 'tile width')
    require(sum(-1 in c for c in tile) == sum(-2 in c for c in tile) == 5, 'tile guards')
    for x, y in product((False, True), repeat=2):
        models = [row for row in product((False, True), repeat=4)
                  if all(any(({1: x, 2: y, **dict(zip(range(3, 7), row))}[abs(t)]) == (t > 0)
                             for t in clause) for clause in tile)]
        require(bool(models) == (not (x and y)), 'actual quintet truth table')
    for K, cap in ((20, 11), (21, 10)):
        require(K + cap < 32, 'private branch cap price')
        for e in (1, 2):
            require(2 * (K - 4 * e) + (e + 1) * 10 < 64, 'tight blocker packing')
    require(2 * (21 - 12) + 10 < 32, 'additional private blocker')
    for u, v in product(range(5), repeat=2):
        for tiles in range(min(u * v, 2 * u, 2 * v) + 1):
            require(3 * u * v - 4 * tiles >= -4, 'cap-11 r=2 average')
    require(3 + 4 * (20 + Q(5, 16)) > 84, 'cap-11 r=3 nonempty')
    require(3 + 4 * (20 + Q(4, 4)) > 84, 'cap-11 r=3 empty')
    pairs = list(combinations(range(4), 2))
    for mask in range(1, 1 << len(pairs)):
        edges = [set(e) for j, e in enumerate(pairs) if mask & (1 << j)]
        if all(a & b for a, b in combinations(edges, 2)):
            common = set.intersection(*edges)
            require(bool(common) or len(set.union(*edges)) == 3, 'intersecting-pair classification')
            require((8 if common else 12) < 16, 'tile cover capacity')
    choices = list(product(range(3), range(4)))
    neighbors = [x for x in choices if x != (0, 0)]
    for first, second in combinations(neighbors, 2):
        good = sum(row[first[0]] != first[1] and row[second[0]] != second[1]
                   for row in ((0, i, j) for i, j in product(range(4), repeat=2)))
        require(Q(good, 16) >= Q(1, 2), 'conditional mark probability')
    for r in range(1, 9):
        for n in range(4 * r + 1):
            bound = r + 88 - Q(n, 2) + Q(max(0, 2 * n - 4 * r), 2)
            require(bound >= 88 and (n == 2 * r or bound > 88), 'cap-10 averaged tile bound')
        for a in range(4 * r + 1):
            for b in range(2 * a + 1):
                available = 22 if not a else max(20 * a, 40 if b else 0)
                require(available >= 22 - 2 * a + 4 * b, 'pointwise mark payment')
    # The r=2 equality subcase has uv=4, u,v<=2; hence u=v=2.
    require([(u, v) for u, v in product(range(3), repeat=2) if u * v == 4] == [(2, 2)],
            'cap-10 equality case')
    require(2 * 22 > 22 and Q(6, 16) < 1, 'final equality contradictions')
    require([65 + 4 * g for g in (3, 4, 5, 6)] == [77, 81, 85, 89], 'new common values')
    require(1 + 4 * (42 - 2 * 9) == 97, 'one-root cap nine')
    print('Price-2/3 cones, tight signatures, actual tile truth table, packing and mark arithmetic OK')


def main():
    numeric_tests()
    construction_tests()
    small_tests()
    cone_and_tile_tests()
    frontier_tests()
    print('PASS: all independently recomputed finite claims survived.')
    print('Scope: finite computations and explicit witnesses only; the paper conjecture remains partially open.')


if __name__ == '__main__':
    main()
