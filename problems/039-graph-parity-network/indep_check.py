"""Independent exact review checks, using the definitions in paper.txt.

No solver module is loaded. Supports are sets of formal input variables; the
ordering test uses components of the original G-v, never an elimination graph.
Run from the repository root with: py -3.12 tools/indep_check.py
"""
from collections import Counter
from itertools import combinations, permutations, product
from math import factorial


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def components(adj, deleted=None):
    unseen = set(range(len(adj))) - {deleted}
    result = []
    while unseen:
        seed = min(unseen)
        unseen.remove(seed)
        queue = [seed]
        for u in queue:
            for w in adj[u]:
                if w in unseen:
                    unseen.remove(w)
                    queue.append(w)
        result.append(frozenset(queue))
    return result


def ordering_groups(adj):
    return tuple(
        (v, tuple(adj[v] & component))
        for v in range(len(adj))
        for component in components(adj, v)
        if len(adj[v] & component) >= 2
    )


def is_ordering(order, adj, groups):
    """Literal componentwise definition, evaluated using vertex ranks."""
    rank = [0] * len(order)
    for position, vertex in enumerate(order):
        rank[vertex] = position
    for v, neighbors in groups:
        later = sorted((rank[u], u) for u in neighbors if rank[u] > rank[v])
        for (_, a), (_, b) in zip(later, later[1:]):
            if b not in adj[a]:
                return False
    return True


def reference_ordering(order, adj):
    """Slow separate implementation used to test the enumeration predicate."""
    for position, v in enumerate(order):
        for component in components(adj, v):
            sequence = [u for u in order[position + 1:]
                        if u in adj[v] and u in component]
            if any(sequence[i + 1] not in adj[sequence[i]]
                   for i in range(len(sequence) - 1)):
                return False
    return True


def self_test():
    # All labeled simple graphs up through four vertices, including disconnected
    # graphs and cut vertices, and all their orders. This tests the component
    # quantifier rather than assuming all deletion graphs are connected.
    tested = 0
    for n in range(1, 5):
        pairs = tuple(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            adj = [set() for _ in range(n)]
            for bit, (u, v) in enumerate(pairs):
                if mask & (1 << bit):
                    adj[u].add(v)
                    adj[v].add(u)
            groups = ordering_groups(adj)
            for order in permutations(range(n)):
                require(is_ordering(order, adj, groups)
                        == reference_ordering(order, adj),
                        f'ordering self-test failed: {adj}, {order}')
                tested += 1
    # C4 is explicitly a non-example in the paper, its universal extension is
    # an example. Include C5 and the empty graph as boundary checks.
    for size, hub, expected in ((4, False, False), (4, True, True),
                                (5, False, False)):
        n = size + int(hub)
        adj = [set() for _ in range(n)]
        for u, v in combinations(range(n), 2):
            if (u < size and v < size and (v - u in (1, size - 1))) or (
                    hub and v == size):
                adj[u].add(v)
                adj[v].add(u)
        groups = ordering_groups(adj)
        exists = any(is_ordering(order, adj, groups)
                     for order in permutations(range(n)))
        require(exists == expected, f'cycle/hub sanity test: {size}, {hub}')
    require(is_ordering((), [], ()), 'empty-order convention')
    print(f'Self-tests: {tested} graph/order comparisons and cycle/hub checks passed.')


def build_witness(copies):
    # Names carry incidence data, so adjacency is determined by a pairwise
    # predicate rather than by duplicating the solver's edge insertion loops.
    labels = ['h', '1', '2', '3']
    endpoints = {}
    for pair, count in zip(('12', '13', '23'), copies, strict=True):
        for copy in range(count):
            name = pair + chr(ord('a') + copy)
            labels.append(name)
            endpoints[name] = frozenset(pair)
    index = {name: i for i, name in enumerate(labels)}
    adj = [set() for _ in labels]
    for a, b in combinations(labels, 2):
        adjacent = ('h' in (a, b) or a in endpoints.get(b, ())
                    or b in endpoints.get(a, ()))
        if adjacent:
            adj[index[a]].add(index[b])
            adj[index[b]].add(index[a])

    # Translate the three specified stages to named CNOTs, without reading any
    # data or routines from tools/check.py.
    gates = [(min(pair), t) for t, pair in endpoints.items()]
    for leaf in '123':
        gates += [(leaf, 'h')]
        gates += [('h', t) for t, pair in endpoints.items() if leaf in pair]
        gates += [(leaf, 'h')]
    gates += [(max(pair), t) for t, pair in endpoints.items()]
    return labels, adj, gates, endpoints


def circuit_check(labels, adj, gates, endpoints):
    n = len(labels)
    m = sum(map(len, adj)) // 2
    c = len(components(adj))
    require(c == 1, 'witness is not connected')
    require(all(len(components(adj, v)) == 1 for v in range(n)),
            'unexpected disconnection after deleting a vertex')
    require(len(gates) == m + n - c, 'network is not perfect')
    terms = {name: frozenset((name,)) for name in labels}
    history = {name: [terms[name]] for name in labels}
    produced = Counter()
    target_counts = Counter()
    for control, target in gates:
        require(control in terms and target in terms and control != target,
                'illegal CNOT')
        terms[target] = terms[target].symmetric_difference(terms[control])
        history[target].append(terms[target])
        produced[terms[target]] += 1
        target_counts[target] += 1
    edges = {frozenset((labels[u], labels[v]))
             for u in range(n) for v in adj[u] if u < v}
    require(all(produced[edge] == 1 for edge in edges),
            'missing or repeated required binary term')
    require({term for term in produced if len(term) == 2} == edges,
            'unexpected binary term')
    require(all(terms[v] == frozenset((v,)) for v in labels),
            'inputs not restored on their original wires')
    require(all(len(term) in (1, 2) for term in produced),
            'unexpected support size')
    for t, pair in endpoints.items():
        i, j = sorted(pair)
        expected = [frozenset(s) for s in ((t,), (t, i), (t, 'h'), (t, j), (t,))]
        require(history[t] == expected, f'wrong support history on {t}')
        require(target_counts[t] == 4, f'wrong target count on {t}')
    require(target_counts['h'] == 6, 'wrong hub target count')
    require(all(target_counts[v] == 0 for v in '123'), 'numbered wire targeted')
    # An extra, fully exhaustive Boolean replay checks identity on all 2^n
    # assignments. Edge coverage is certified symbolically above, not inferred
    # from coincident values on individual assignments.
    for bits in product((0, 1), repeat=n):
        values = dict(zip(labels, bits, strict=True))
        for control, target in gates:
            values[target] ^= values[control]
        require(tuple(values[v] for v in labels) == bits, 'Boolean identity failed')
    return n, m, len(gates)


def main():
    self_test()
    total_orders = 0
    # All eight assignments of one/two copies, not just isomorphism classes.
    expected_counts = {0: 264, 1: 520, 2: 1040, 3: 0}
    for copies in product((1, 2), repeat=3):
        labels, adj, gates, endpoints = build_witness(copies)
        n, m, gate_count = circuit_check(labels, adj, gates, endpoints)
        groups = ordering_groups(adj)
        good = examined = 0
        for order in permutations(range(n)):
            examined += 1
            if is_ordering(order, adj, groups):
                good += 1
        require(examined == factorial(n), 'incomplete permutation enumeration')
        require(good == expected_counts[copies.count(2)],
                f'unexpected ordering count for {copies}: {good}')
        if copies == (2, 2, 2):
            require((n, m, gate_count, good) == (10, 21, 30, 0),
                    'claimed counterexample failed')
        total_orders += examined
        print(f'{copies}: n={n}, m={m}, gates={gate_count}; '
              f'{good}/{examined} perfect cancellation orders; '
              f'all {1 << n} Boolean inputs restored.')
    print(f'PASS: {total_orders} vertex orders checked; exact 10-vertex '
          'counterexample to Conjecture 1 survives every check.')


if __name__ == '__main__':
    main()
