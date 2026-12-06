"""Independent exact review of PROOF.md; no solver-checker imports.

The planner uses deterministic time/state policy maps as in paper eq. (1),
then executes only a maximizing first action and replans as in eq. (37).
For n <= 3, difference constraints enumerate *all* first-action comparison
cells, including equality faces, rather than relying on a sampled value grid.
"""
from fractions import Fraction
from itertools import combinations, permutations, product

F = Fraction
STATS = dict(graphs=0, tables=0, policies=0, episodes=0, ties=0, cells=0)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def make_environment(n, arcs):
    vertices = tuple(('v', i) for i in range(n))
    root, sink = ('start',), ('terminal',)
    branches = tuple((('option', i), ('payment', i)) for i in range(len(arcs)))
    states = (root, sink) + vertices + tuple(s for pair in branches for s in pair)
    epsilon = F(1, 2 * n)

    def empty_array():
        return {(s, a): (F(0), sink) for s in states for a in (0, 1)}

    middle = empty_array()
    first_law = []
    for i, (u, v) in enumerate(arcs):
        option, payment = branches[i]
        array = empty_array()
        array[root, 0] = (F(0), option)
        array[root, 1] = (epsilon, payment)
        first_law.append((F(1, len(arcs)), array))
        middle[option, 0] = (F(0), vertices[u])
        middle[option, 1] = (F(0), vertices[v])
        for a in (0, 1):
            middle[payment, a] = (F(0), vertices[v])
    third_law = []
    for vertex in vertices:
        array = empty_array()
        for a in (0, 1):
            array[vertex, a] = (F(1), sink)
        third_law.append((F(1, n), array))
    laws = (first_law, [(F(1), middle)], third_law)
    require(len(states) == n + 2 * len(arcs) + 2, 'state count')
    require(tuple(len(law) for law in laws) == (len(arcs), 1, n), 'support sizes')
    for law in laws:
        require(sum(p for p, _ in law) == 1, 'probability normalization')
        for p, array in law:
            require(p > 0 and len(array) == 2 * len(states), 'explicit array size')
            for (s, a), (r, successor) in array.items():
                require(s in states and a in (0, 1), 'array domain')
                require(isinstance(r, F) and 0 <= r <= 1, 'reward bounds/exactness')
                require(successor in states, 'successor domain')
            require(all(array[sink, a] == (0, sink) for a in (0, 1)), 'absorbing state')
    return states, vertices, root, sink, laws


def observed_trajectories(state, window):
    """Enumerate local deterministic Markov policies, not independent path choices."""
    layer = {state}
    keys = []
    for t, array in enumerate(window):
        keys.extend((t, s) for s in sorted(layer))
        layer = {array[s, a][1] for s in layer for a in (0, 1)}
    trajectories = set()
    for assignment in product((0, 1), repeat=len(keys)):
        policy = dict(zip(keys, assignment))
        s = state
        trace = []
        for t, array in enumerate(window):
            a = policy[t, s]
            r, successor = array[s, a]
            trace.append((s, a, r, successor))
            s = successor
        trajectories.add(tuple(trace))
    return trajectories


def plan_scores(trajectories, boundary):
    result = {}
    for trace in trajectories:
        score = sum(step[2] for step in trace) + boundary[trace[-1][3]]
        action = trace[0][1]
        if action not in result or score > result[action]:
            result[action] = score
    return result


def realized_returns(state, time, realization, table):
    """All actual returns under every maximizing tie choice at subsequent replans."""
    if time == 3:
        return {F(0)}
    depth = min(2, 3 - time)
    traces = observed_trajectories(state, realization[time:time + depth])
    scores = plan_scores(traces, table[time + depth])
    best = max(scores.values())
    outcomes = set()
    for a, score in scores.items():
        if score == best:
            reward, successor = realization[time][state, a]
            outcomes.update(reward + tail for tail in
                            realized_returns(successor, time + 1, realization, table))
    return outcomes


def comparison_cells(n):
    """One exact representative of every realizable sign(x[u]-x[v]-epsilon).

    Constraints have integral multiples of epsilon as constants. If strict
    constraints are feasible, replacing each strict bound by a margin
    epsilon/(n+1) preserves feasibility: a simple cycle has <= n edges;
    a positive integral slack is >= epsilon. Zero-slack cycles containing a
    strict edge were already infeasible. Bellman-Ford detects negative cycles.
    """
    arcs = tuple(permutations(range(n), 2))
    epsilon = F(1, 2 * n)
    margin = epsilon / (n + 1)
    representatives = []
    for signs in product((-1, 0, 1), repeat=len(arcs)):
        constraints = []  # (source, target, c) means x[target] <= x[source] + c
        for (u, v), sign in zip(arcs, signs):
            if sign <= 0:
                constraints.append((v, u, epsilon - (margin if sign < 0 else 0)))
            if sign >= 0:
                constraints.append((u, v, -epsilon - (margin if sign > 0 else 0)))
        distances = [F(0)] * n
        feasible = True
        for iteration in range(n):
            changed = False
            for source, target, c in constraints:
                if distances[target] > distances[source] + c:
                    distances[target] = distances[source] + c
                    changed = True
            if not changed:
                break
            if iteration == n - 1:
                feasible = False
        if feasible:
            values = tuple(x - min(distances) for x in distances)
            actual = tuple((values[u] - values[v] > epsilon) -
                           (values[u] - values[v] < epsilon) for u, v in arcs)
            require(actual == signs, 'difference-cell representative')
            representatives.append(values)
    STATS['cells'] += len(representatives)
    return representatives


def deletion_optimum(n, arcs):
    """Delete subsets; detect cycles through transitive closure, not vertex orders."""
    for count in range(len(arcs) + 1):
        for deleted in combinations(range(len(arcs)), count):
            deleted = set(deleted)
            reach = [[False] * n for _ in range(n)]
            for i, (u, v) in enumerate(arcs):
                if i not in deleted:
                    reach[u][v] = True
            for k in range(n):
                for i in range(n):
                    for j in range(n):
                        reach[i][j] |= reach[i][k] and reach[k][j]
            if not any(reach[i][i] for i in range(n)):
                return count
    raise AssertionError('deleting all arcs must work')


def check_graph(n, arcs, cell_values):
    states, vertices, root, sink, laws = make_environment(n, arcs)
    m = len(arcs)
    epsilon, good, bad = F(1, 2 * n), F(2, n), F(3, 2 * n)
    require(0 < epsilon <= F(1, 4) and good - bad == epsilon, 'constants')
    first, middle_law, third = laws
    middle = middle_law[0][1]
    observations = [observed_trajectories(root, (array, middle)) for _, array in first]
    require(len(set(map(frozenset, observations))) == m, 'initial observation identifies arc')
    order_counts = {}
    rank_values = []
    for order in permutations(range(n)):
        position = {v: i for i, v in enumerate(order)}
        order_counts[order] = sum(position[u] < position[v] for u, v in arcs)
        rank_values.append(tuple(F(n - 1 - position[v], n) for v in range(n)))
    maximum_forward = max(order_counts.values())
    deleted = deletion_optimum(n, arcs)
    require(deleted == m - maximum_forward, 'feedback arc/order equivalence')
    expected_optimum = bad + F(maximum_forward, 2 * n * m)
    best_seen = F(0)

    # Nonzero irrelevant entries test that no hidden zero-table assumption is used.
    table = [{s: F((i + t) % 7, 3) for i, s in enumerate(states)} for t in range(4)]
    table[3][sink] = F(5, 7)  # common boundary constant cancels from every late plan
    branch_returns = []
    for i, (_, first_array) in enumerate(first):
        averages = [F(0), F(0)]
        for p_j, third_array in third:
            realization = (first_array, middle, third_array)
            # The initial window cannot expose third-step rewards or depend on J.
            require(observed_trajectories(root, realization[:2]) == observations[i],
                    'nonanticipation of initial observation')
            for action in (0, 1):
                reward, successor = first_array[root, action]
                tails = realized_returns(successor, 1, realization, table)
                require(len(tails) == 1, 'later ties must not change actual reward')
                total = reward + next(iter(tails))
                u, v = arcs[i]
                predicted = (int(third_array[vertices[u], 0][0] == 1 or
                                 third_array[vertices[v], 0][0] == 1) if action == 0
                             else epsilon + third_array[vertices[v], 0][0])
                require(total == predicted, 'realized replanning return')
                averages[action] += p_j * total
                STATS['episodes'] += 1
        require(averages == [good, bad], 'conditional branch expectation')
        branch_returns.append(averages)

    for values in cell_values + rank_values:
        STATS['tables'] += 1
        table[2].update(zip(vertices, values))
        choices = []
        for i, ((u, v), traces) in enumerate(zip(arcs, observations)):
            scores = plan_scores(traces, table[2])
            require(scores == {0: max(values[u], values[v]), 1: epsilon + values[v]},
                    'eq. (37) branch scores')
            options = tuple(a for a in (0, 1) if scores[a] == max(scores.values()))
            choices.append(options)
            STATS['ties'] += len(options) == 2
            require(0 not in options or values[u] > values[v], 'strict order implication')
        order = tuple(sorted(range(n), key=lambda v: (-values[v], v)))
        forward = order_counts[order]
        for actions in product(*choices):
            STATS['policies'] += 1
            count = actions.count(0)
            actual = sum(first[i][0] * branch_returns[i][a] for i, a in enumerate(actions))
            require(actual == bad + F(count, 2 * n * m), 'expected actual return identity')
            require(count <= forward <= maximum_forward, 'sorted-table upper bound')
            require(actual <= expected_optimum, 'global optimality upper bound')
            if actual == expected_optimum:
                require(m - forward == deleted, 'extract optimum order from output table')
            best_seen = max(best_seen, actual)
        # A genuinely randomized tie rule; its value is a convex combination.
        probabilities = [F(1) if c == (0,) else F(0) if c == (1,) else F(1, 3)
                         for c in choices]
        randomized = sum(first[i][0] * (p * branch_returns[i][0] +
                         (1 - p) * branch_returns[i][1]) for i, p in enumerate(probabilities))
        require(randomized == bad + epsilon * sum(probabilities) / m,
                'randomized tie return')
        require(sum(probabilities) <= forward, 'randomized tie upper bound')
    require(best_seen == expected_optimum, 'rank-table attainment and exact optimum')
    for order, values in zip(order_counts, rank_values):
        position = {v: i for i, v in enumerate(order)}
        require(all((values[u] - values[v] > epsilon) == (position[u] < position[v])
                    and values[u] - values[v] != epsilon for u, v in arcs), 'strict rank implementation')
        require(all(0 <= x <= 1 for x in values), 'bounded witness table')
    for k in range(-1, m + 2):
        threshold = bad + F(m - k, 2 * n * m)
        require((best_seen >= threshold) == (deleted <= k), 'decision reduction threshold')
    STATS['graphs'] += 1


def main():
    for n in (2, 3):
        cells = comparison_cells(n)
        all_arcs = tuple(permutations(range(n), 2))
        before = STATS['graphs']
        for mask in range(1, 1 << len(all_arcs)):
            arcs = tuple(e for i, e in enumerate(all_arcs) if mask & (1 << i))
            check_graph(n, arcs, cells)
        print(f'n={n}: all {STATS["graphs"] - before} nonempty simple digraphs; '
              f'{len(cells)} complete comparison cells plus every rank table: PASS')
    # Larger structural cases: isolated vertices, disjoint cycles, antiparallel
    # pairs, a DAG, a directed cycle, a tournament, and the complete digraph.
    larger = (
        ((0, 1),),
        ((0, 1), (1, 0), (2, 3), (3, 2)),
        tuple((u, v) for u in range(4) for v in range(u + 1, 4)),
        ((0, 1), (1, 2), (2, 3), (3, 0)),
        ((0, 1), (1, 2), (2, 0), (3, 0), (1, 3), (2, 3)),
        tuple(permutations(range(4), 2)),
    )
    extra_values = [tuple(F(t, 8) for t in ticks)
                    for ticks in product((0, 1, 3), repeat=4)]
    for arcs in larger:
        check_graph(4, arcs, extra_values)
    require(STATS['ties'] > 0, 'equality cases were exercised')
    print('n=4: six structural graphs, 81 additional tables and all 24 orders: PASS')
    print('Exact counts: ' + ', '.join(f'{key}={value}' for key, value in STATS.items()))
    print('PASS: explicit laws, policy observations, replanning, all tie choices, '
          'order extraction, deletion optima, and thresholds. No floating-point arithmetic.')
    print('Finite checks support the claim; arbitrary-size hardness still uses the written reduction.')


if __name__ == '__main__':
    main()
