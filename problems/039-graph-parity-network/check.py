"""Exact circuit replay and exhaustive perfect-cancellation ordering test."""
from itertools import combinations, permutations
from math import factorial


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def components(vertices, neighbors):
    remaining = set(vertices)
    parts = []
    while remaining:
        found = {remaining.pop()}
        stack = list(found)
        while stack:
            new = remaining & neighbors[stack.pop()]
            remaining -= new
            found.update(new)
            stack.extend(new)
        parts.append(found)
    return parts


def check(multiplicities):
    # Vertex 0 is h. Label the type vertices consecutively starting at 4.
    types = [pair for pair, count in zip(combinations((1, 2, 3), 2),
                                         multiplicities, strict=True)
             for _ in range(count)]
    n = 4 + len(types)
    vertices = set(range(n))
    edges = {(0, v) for v in range(1, n)}
    edges.update((v, t) for t, pair in enumerate(types, 4) for v in pair)
    adj = [set() for _ in range(n)]
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    c = len(components(vertices, adj))
    require(c == 1, 'disconnected graph')

    gates = [(i, t) for t, (i, j) in enumerate(types, 4)]
    for k in (1, 2, 3):
        gates.append((k, 0))
        gates.extend((0, t) for t, pair in enumerate(types, 4) if k in pair)
        gates.append((k, 0))
    gates.extend((j, t) for t, (i, j) in enumerate(types, 4))
    inputs = [1 << v for v in range(n)]
    wires = inputs.copy()
    seen = set()
    for u, v in gates:
        require(u != v and u in vertices and v in vertices, 'invalid CNOT')
        wires[v] ^= wires[u]
        seen.add(wires[v])
    edge_masks = {inputs[u] | inputs[v] for u, v in edges}
    require(edge_masks == {x for x in seen if x.bit_count() == 2}, 'edge mismatch')
    require(wires == inputs, 'network did not restore the inputs')
    require(len(gates) == len(edges) + n - c, 'wrong gate count')
    if multiplicities == (2, 2, 2):
        require((n, len(edges), len(gates)) == (10, 21, 30), 'wrong witness size')
        for v in vertices:
            expected = 4 if v >= 4 else 6 if v == 0 else 0
            require(sum(b == v for a, b in gates) == expected, 'target count')

    # Precompute N(v) intersected with each component of G-v, but
    # restrict those sets to later vertices separately for each permutation.
    groups = [[part & adj[v] for part in components(vertices - {v}, adj)]
              for v in range(n)]
    require(all(len(g) == 1 for g in groups), 'unexpected cut vertex')

    def linked_order(order):
        for idx, v in enumerate(order):
            for group in groups[v]:
                prev = None
                for u in order[idx + 1:]:
                    if u in group:
                        if prev is not None and u not in adj[prev]:
                            return False
                        prev = u
        return True

    good = total = 0
    for order in permutations(range(n)):
        total += 1
        good += linked_order(order)
    require(total == factorial(n), 'incomplete enumeration')
    require((good == 0) == (multiplicities == (2, 2, 2)), 'ordering result mismatch')
    print(f'{multiplicities}: n={n}, m={len(edges)}, {len(gates)} gates verified; '
          f'{good}/{total} orders pass')


if __name__ == '__main__':
    for copies in ((1, 1, 1), (1, 1, 2), (1, 2, 2), (2, 2, 2)):
        check(copies)
    print('Counterexample verified.')
