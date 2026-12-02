"""Independent exact audit of Conjecture 6.1's proposed counterexample.

No imports from the submitted checker. Graph copies are recognized by connected
components, small graph classes by degree-ordered canonical adjacency matrices,
and colourings by partitions into copy-free edge subsets. All checks use integers.
Run: py -3.12 tools/indep_check.py
"""
from functools import cache
from itertools import combinations, permutations, product


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def indices(mask):
    return (i for i in range(mask.bit_length()) if (mask >> i) & 1)


def component_data(n, edges, mask):
    """Return (vertices, edge count, degrees) for nonisolated components."""
    adj = [set() for _ in range(n)]
    for i in indices(mask):
        u, v = edges[i]
        adj[u].add(v)
        adj[v].add(u)
    unseen = {v for v in range(n) if adj[v]}
    result = []
    while unseen:
        pending = [min(unseen)]
        vertices = set()
        while pending:
            v = pending.pop()
            if v in vertices:
                continue
            vertices.add(v)
            pending.extend(adj[v] - vertices)
        unseen.difference_update(vertices)
        degrees = tuple(sorted(len(adj[v]) for v in vertices))
        result.append((frozenset(vertices), sum(degrees) // 2, degrees))
    return result


def is_two_paths(n, edges, mask):
    # A connected simple graph with degrees (1,1,2) is exactly P_3.
    return sum(degrees == (1, 1, 2)
               for _, _, degrees in component_data(n, edges, mask)) == 2


def colouring_solver(forbidden):
    """Return actual colour classes, or None after exhausting all partitions.

    The class containing the least remaining edge is enumerated first. This
    removes colour-name symmetry without losing any partition. Empty classes
    are permitted, so 'q colours' does not mean that all colours must occur.
    """
    @cache
    def partition(remaining, q):
        if not forbidden[remaining]:
            return (remaining,) + (0,) * (q - 1)
        if q == 1:
            return None
        anchor = remaining & -remaining
        rest = remaining ^ anchor
        subset = rest
        while True:
            first = subset | anchor
            if not forbidden[first]:
                tail = partition(remaining ^ first, q - 1)
                if tail is not None:
                    return (first,) + tail
            if subset == 0:
                return None
            subset = (subset - 1) & rest
    return partition


def validate_colouring(host, classes, forbidden):
    used = 0
    for colour in classes:
        require(not (used & colour) and not forbidden[colour],
                'invalid avoiding colour class')
        used |= colour
    require(used == host, 'colouring omits a host edge')


def game_solver(forbidden, bias):
    """Full alternating game, including every partial Breaker reply and pass."""
    @cache
    def solve(mine, free, maker_turn):
        if forbidden[mine]:
            return True
        if not free:
            return False
        if maker_turn:
            return any(solve(mine | (1 << i), free ^ (1 << i), False)
                       for i in indices(free))
        available = tuple(indices(free))
        for amount in range(min(bias, len(available)), -1, -1):
            for chosen in combinations(available, amount):
                take = sum(1 << i for i in chosen)
                if not solve(mine, free ^ take, True):
                    return False
        return True
    return solve


def check_counterexample():
    # Four disjoint blocks, with centre the LAST vertex in each block.
    edges = tuple((5 * c + leaf, 5 * c + 4)
                  for c in range(4) for leaf in range(4))
    full = (1 << len(edges)) - 1
    require(len(set(edges)) == 16 and len(set(sum(edges, ()))) == 20,
            'host vertex/edge count')
    components = component_data(20, edges, full)
    require(len(components) == 4 and
            all(deg == (1, 1, 1, 1, 4) for _, _, deg in components),
            'host is not four disjoint K_1,4s')
    target_edges = ((0, 1), (1, 2), (3, 4), (4, 5))
    require(is_two_paths(6, target_edges, 15), 'target is not two P_3s')

    # Enumerate four-edge subgraphs and recognize H by its components, not by
    # selecting pairs of stars or using the claimed scoring criterion.
    copies = []
    for chosen in combinations(range(16), 4):
        mask = sum(1 << i for i in chosen)
        if is_two_paths(20, edges, mask):
            copies.append(mask)
    require(len(copies) == 216, 'copy count differs from 216')
    forbidden = bytearray(full + 1)
    for mask in range(full + 1):
        forbidden[mask] = any(mask & h == h for h in copies)
    boxes = tuple(sum(1 << i for i, (u, v) in enumerate(edges)
                      if v == 5 * c + 4) for c in range(4))
    for mask in range(full + 1):
        require(bool(forbidden[mask]) ==
                (sum((mask & box).bit_count() >= 2 for box in boxes) >= 2),
                'scoring criterion disagrees with subgraph containment')

    # Literal enumeration of all 3^16 labelled edge colourings. Local tuples
    # retain multiplicity; no identification of colours or edge permutations.
    local = tuple(product(range(3), repeat=4))
    repeated = [sum(1 << c for c in range(3) if word.count(c) >= 2)
                for word in local]
    colourings = 0
    for a, b, c, d in product(repeated, repeat=4):
        require(bool((a & b) | (a & c) | (a & d) |
                     (b & c) | (b & d) | (c & d)),
                'a three-colouring avoids two vertex-disjoint paths')
        colourings += 1
    require(colourings == 3 ** 16, 'not all labelled colourings were tested')

    # Enumerate the actual labelled moves against precisely the written policy.
    # guarded is a set of boxes; active is the exceptional pair A,D. Once the
    # pair is resolved, only guards require any further Breaker claims.
    transitions = 0
    terminals = 0

    @cache
    def follow(mine, free, active, guarded, forked):
        nonlocal transitions, terminals
        if not free:
            terminals += 1
        for move in indices(free):
            transitions += 1
            edge = 1 << move
            after_mine = mine | edge
            left = free ^ edge
            require(not forbidden[after_mine], 'Maker defeats the written policy')
            box = next(j for j, mask in enumerate(boxes) if mask & edge)
            new_active, new_guarded, new_forked = active, guarded, forked
            take = 0
            if box in guarded:
                take = left & boxes[box]
            elif active and box in active:
                a, d = active
                if forked:
                    other = d if box == a else a
                    take = left & boxes[other]
                    new_active = ()
                elif box == a:
                    candidates = tuple(indices(left & boxes[d]))
                    require(bool(candidates), 'untouched D has no edge')
                    take = 1 << candidates[0]
                    new_guarded = tuple(sorted(guarded + (d,)))
                    new_active = ()
                else:
                    for j in active:
                        candidates = tuple(indices(left & boxes[j]))
                        require(bool(candidates), 'fork reply lacks an edge')
                        take |= 1 << candidates[0]
                    new_forked = True
            require(take & ~left == 0 and take.bit_count() <= 2,
                    'illegal written-policy Breaker move')
            follow(after_mine, left ^ take, new_active, new_guarded, new_forked)

    for move in range(16):
        a = next(j for j, mask in enumerate(boxes) if mask & (1 << move))
        b, c, d = (j for j in range(4) if j != a)
        take = sum(1 << min(indices(boxes[j])) for j in (b, c))
        require(take.bit_count() == 2 and not take & (1 << move), 'opening reply')
        follow(1 << move, full ^ (1 << move) ^ take, (a, d), (b, c), False)

    # Independent unrestricted minimax on edge-symmetric box states. The
    # exhaustive predicate comparison above certifies that these counts retain
    # the actual graph winning condition. All distributions of 0..2 Breaker
    # edges are tried, not just the proposed policy.
    @cache
    def box_game(state, maker_turn):
        if sum(m >= 2 for m, f in state) >= 2:
            return True
        if not any(f for m, f in state):
            return False
        if maker_turn:
            for j, (m, f) in enumerate(state):
                if f:
                    child = list(state)
                    child[j] = (m + 1, f - 1)
                    if box_game(tuple(sorted(child)), False):
                        return True
            return False
        for takes in product(*(range(min(2, f) + 1) for m, f in state)):
            if sum(takes) <= 2:
                child = tuple(sorted((m, f - t) for (m, f), t in zip(state, takes)))
                if not box_game(child, True):
                    return False
        return True

    require(not box_game(((0, 4),) * 4, True), 'unrestricted minimax is a Maker win')
    print('Counterexample: 20 vertices, 16 edges, 216 copies; all 65,536 edge subsets checked.')
    print(f'Ramsey: all {colourings:,} labelled 3-colourings contain H.')
    print(f'Policy: all 16 openings; {follow.cache_info().currsize:,} labelled states, '
          f'{transitions:,} Maker moves, {terminals:,} terminal states; all replies legal.')
    print(f'Unrestricted minimax: Breaker wins; {box_game.cache_info().currsize:,} symmetry states.')


def canonical_graph(n, edges, mask):
    rows = [0] * n
    for i in indices(mask):
        u, v = edges[i]
        rows[u] |= 1 << v
        rows[v] |= 1 << u
    degrees = [r.bit_count() for r in rows]
    groups = [tuple(v for v in range(n) if degrees[v] == d)
              for d in sorted(set(degrees))]
    best = None
    for groups_ordered in product(*(permutations(g) for g in groups)):
        order = sum(groups_ordered, ())
        code = sum(((rows[order[u]] >> order[v]) & 1) << i
                   for i, (u, v) in enumerate(edges))
        if best is None or code < best:
            best = code
    return best


def check_six_vertex_search():
    edges = tuple(combinations(range(6), 2))
    full = (1 << 15) - 1
    classes = {}
    representatives = []
    class_id = []
    for mask in range(full + 1):
        code = canonical_graph(6, edges, mask)
        if code not in classes:
            classes[code] = len(representatives)
            representatives.append(mask)
        class_id.append(classes[code])
    require(len(classes) == 156, 'six-vertex isomorphism class count')

    # All non-induced subgraph types, by deleting edges one at a time. This is
    # not an embedding list or a relabelling-orbit copy table.
    contains = [0] * (full + 1)
    for mask in range(full + 1):
        types = 1 << class_id[mask]
        for i in indices(mask):
            types |= contains[mask ^ (1 << i)]
        contains[mask] = types
    positive = {}
    searched = 0
    for target_id, target in enumerate(representatives):
        if not target:
            continue
        incident = [set(edges[i]) for i in indices(target)]
        if set.intersection(*incident):
            continue  # precisely a single star, disregarding isolates
        searched += 1
        forbidden = bytearray(bool(types & (1 << target_id)) for types in contains)
        partition = colouring_solver(forbidden)
        for q in range(3, 16):
            witness = partition(full, q)
            if witness is not None:
                validate_colouring(full, witness, forbidden)
                break
            solve = game_solver(forbidden, q - 1)
            count = 0
            for host in representatives:
                witness = partition(host, q)
                if witness is not None:
                    validate_colouring(host, witness, forbidden)
                else:
                    count += 1
                    require(solve(0, host, True),
                            f'six-vertex counterexample: host={host}, target={target}, q={q}')
            signature = tuple(sorted(d for _, _, ds in component_data(6, edges, target)
                                     for d in ds))
            positive[signature, q - 1] = count
            solve.cache_clear()
        else:
            raise AssertionError('distinct edge colours should avoid a nonstar target')
        partition.cache_clear()
    require(searched == 150, 'nonstar target count')
    require(positive == {((1, 1, 1, 1), 2): 13, ((1, 1, 2, 2), 2): 2},
            f'unexpected small-search results: {positive}')
    print('Six-vertex search: all 32,768 labelled graphs classified into 156 types; '
          '150 nonstar targets. Only positive Ramsey counts: 2K2, b=2: 13; P4, b=2: 2. '
          'All 15 are Maker wins, including partial Breaker replies.')


def star_table(n, edges, r):
    incident = [sum(1 << i for i, e in enumerate(edges) if v in e) for v in range(n)]
    return bytearray(any((mask & inc).bit_count() >= r for inc in incident)
                     for mask in range(1 << len(edges)))


def check_archived_regressions():
    # These are ancillary assertions in NOTES.md, not premises of the disproof.
    edges = tuple(combinations(range(5), 2))
    size = 1 << len(edges)
    degrees = [[sum(v in edges[i] for i in indices(mask)) for v in range(5)]
               for mask in range(size)]
    proper = star_table(5, edges, 2)
    lemma_cases = 0
    for d in range(1, 6):
        partition = colouring_solver(proper)
        for host, deg in enumerate(degrees):
            adjacent_max = any(deg[u] == deg[v] == d
                               for i, (u, v) in enumerate(edges) if host & (1 << i))
            if max(deg) <= d and not adjacent_max:
                witness = partition(host, d)
                require(witness is not None, 'archived edge-colouring lemma fails')
                validate_colouring(host, witness, proper)
                lemma_cases += 1
    comparisons = 0
    for r in range(1, 6):
        forbidden = star_table(5, edges, r)
        for bias in range(1, 4):
            partition = colouring_solver(forbidden)
            solve = game_solver(forbidden, bias)
            threshold = (bias + 1) * (r - 1)
            for host, deg in enumerate(degrees):
                witness = partition(host, bias + 1)
                ramsey = witness is None
                if witness is not None:
                    validate_colouring(host, witness, forbidden)
                win = solve(0, host, True)
                sufficient = max(deg) > threshold or any(
                    deg[u] == deg[v] == threshold
                    for i, (u, v) in enumerate(edges) if host & (1 << i))
                require(not ramsey or sufficient, 'archived degree alternative fails')
                require(not sufficient or win, 'archived star strategy fails')
                require(not ramsey or win, 'archived star implication fails')
                comparisons += 1
            partition.cache_clear()
            solve.cache_clear()
    require(comparisons == 15360, 'star comparison count')

    subdivided = tuple(e for e in combinations(range(4), 2) if e != (0, 1)) + ((0, 4), (1, 4))
    f = star_table(5, subdivided, 2)
    full = (1 << len(subdivided)) - 1
    matching_number = max(mask.bit_count() for mask in range(full + 1) if not f[mask])
    max_degree = max(sum(v in e for e in subdivided) for v in range(5))
    require(len(subdivided) == 7 and matching_number == 2 and max_degree == 3,
            'subdivided K4 counts')
    require(colouring_solver(f)(full, 3) is None and game_solver(f, 2)(0, full, True),
            'subdivided K4 Ramsey/game assertion')
    star = ((0, 1), (0, 2), (0, 3))
    f = star_table(4, star, 2)
    require(colouring_solver(f)(7, 3) is not None, 'contrasting star is not colourable')
    joined = ((0, 1),) + tuple((0, v) for v in range(2, 7)) + tuple((1, v) for v in range(7, 12))
    require(all(sum(v in e for e in joined) == 6 for v in (0, 1)), 'joined-centre degrees')
    f = star_table(12, joined, 3)
    require(game_solver(f, 2)(1, ((1 << len(joined)) - 1) ^ 1, False),
            'joined-centre opening loses')
    print(f'Archived regressions: {lemma_cases:,} lemma antecedents on all 1,024 boards; '
          f'{comparisons:,} exact star Ramsey/game comparisons; subdivision, contrasting star, '
          'and joined-centre opening all pass.')


def main():
    check_counterexample()
    check_six_vertex_search()
    check_archived_regressions()
    print('PASS: the claimed counterexample survives every independent finite check.')


if __name__ == '__main__':
    main()
