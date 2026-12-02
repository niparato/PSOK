"""Independent exact review of PROOF.md, starting from paper Algorithms 5/6.

No solver modules, stored certificates, network, or non-standard packages are used.
The certificate construction follows the specification in PROOF.md; its validation
uses rational interpolation and a separate formula for the merge probability.
Run: py -3.12 tools/indep_check.py
"""
from collections import Counter, defaultdict
from fractions import Fraction as Rat
from itertools import combinations, product
from time import perf_counter_ns

SCALE = 2**80
LIMIT = 4000
RATIO = Rat(77137, 20000)


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def ceiling(value):
    return -((-value.numerator) // value.denominator)


def chord(values, argument):
    """Rational interpolation, in the integer units of the supplied vector."""
    if argument >= LIMIT:
        return Rat(values[-1])
    index = argument.numerator // argument.denominator
    weight = argument - index
    return values[index] + weight * (values[index + 1] - values[index])


def profile_value(values, argument):
    if argument < 1:
        return Rat(values[1], SCALE) * argument**2
    return chord(values, argument) / SCALE


def merge_probability(a, b, c, d):
    # Disjoint events: some child reaches t, or both equal t-1 and promote.
    return 1 - (1-a)*(1-b) + (c-a)*(d-b)/2


def build_certificate():
    """Reconstruct exactly 35 steps, without a convergence stopping rule."""
    previous = [SCALE if k >= 800 else 0 for k in range(LIMIT + 1)]
    for step in range(1, 36):
        base = [ceiling(chord(previous, RATIO*k)) for k in range(LIMIT+1)]
        upper = base[:]
        # Assign each dilation breakpoint to its containing unit interval.
        corrections = [0] * LIMIT
        for knot in range(1, LIMIT+1):
            x = Rat(knot) / RATIO
            # If x is integral it belongs to the interval on its left.
            interval = ceiling(x) - 1
            discrepancy = ceiling(Rat(previous[knot]) - chord(base, x))
            corrections[interval] = max(corrections[interval], discrepancy)
        for interval, extra in enumerate(corrections):
            targets = (base[interval]+extra, base[interval+1]+extra)
            if targets[1] > SCALE:
                targets = (SCALE, SCALE)
            for offset in (0, 1):
                at = interval + offset
                upper[at] = max(upper[at], targets[offset])
        upper[0] = 0
        upper[1] = max(upper[1], min(SCALE, 4*previous[8]))
        for k in range(1, LIMIT+1):
            upper[k] = max(upper[k], upper[k-1])

        lower = [0, max(1, ceiling(Rat(upper[1]**2, 4*SCALE)))]
        for total in range(2, LIMIT):
            largest = 0
            for left in range(1, (total+1)//2+1):
                right = total-left
                x, y = lower[left], lower[right]
                v, w = upper[left], upper[right]
                # Expanded polynomial for 2 D^2 F, plus the diagonal charge.
                value = ((2*SCALE-w)*x + (2*SCALE-v)*y - x*y + v*w
                         + (v-upper[left-1])*(upper[right+1]-w))
                largest = max(largest, value)
            rounded = -((-largest)//(2*SCALE))
            entry = max(lower[-1], total**2, rounded,
                        4*lower[1] if total == 2 else 0)
            if entry >= SCALE:
                break
            lower.append(entry)
        lower.extend([SCALE] * (LIMIT+1-len(lower)))
        previous = lower
        if step in (1, 10, 20, 30, 35):
            print('Reconstructed step', step, 'first saturated index',
                  lower.index(SCALE), flush=True)
    return lower, upper


def validate_certificate(lower, upper):
    require(len(lower) == len(upper) == LIMIT+1, 'vector lengths')
    for name, vector in (('q', lower), ('u', upper)):
        require(vector[0] == 0 and vector[-1] == SCALE, name+' endpoints')
        require(all(0 <= x <= y <= SCALE for x, y in zip(vector, vector[1:])),
                name+' monotonicity/range')
    require(all(x <= y for x, y in zip(lower, upper)), 'Q <= U at knots')
    require(Rat(upper[1], SCALE)**2 <= 4*Rat(lower[1], SCALE), 'first square')
    require(lower[2] >= 4*lower[1], 'quadratic-to-chord transition')

    # Both sets of breakpoints, evaluated by Fraction rather than construction rounding.
    knots = {Rat(k) for k in range(LIMIT+1)}
    knots.update(Rat(k)/RATIO for k in range(LIMIT+1))
    for x in knots:
        require(chord(lower, RATIO*x) <= chord(upper, x),
                'dilation at x='+str(x))

    split_count = diagonal_count = 0
    first_full = lower.index(SCALE)
    for total in range(2, first_full):
        for a in range(1, (total+1)//2+1):
            b = total-a
            # Separate unexpanded event formula, unlike the construction polynomial.
            event_numerator = (2*(SCALE*SCALE-(SCALE-lower[a])*(SCALE-lower[b]))
                               + (upper[a]-lower[a])*(upper[b]-lower[b]))
            margin = 2*SCALE*lower[total] - event_numerator
            charge = (upper[a]-upper[a-1])*(upper[b+1]-upper[b])
            require(margin >= charge, 'split '+str((total, a, b)))
            split_count += 1

            # Also maximize the actual diagonal quadratic, not just its surplus bound.
            # Here i=a-1, j=b, so x=i+f, y=j+1-f has constant sum total.
            i, j = a-1, b
            def numerator_at(h, k):
                return (2*(SCALE*SCALE-(SCALE-lower[h])*(SCALE-lower[k]))
                        + (upper[h]-lower[h])*(upper[k]-lower[k]))
            start = numerator_at(i, j+1) - 2*SCALE*lower[total]
            end = numerator_at(i+1, j) - 2*SCALE*lower[total]
            dp, dq = lower[i+1]-lower[i], lower[j+1]-lower[j]
            du, dv = upper[i+1]-upper[i], upper[j+1]-upper[j]
            mixed = -2*dp*dq + (du-dp)*(dv-dq)
            require(mixed <= du*dv, 'mixed coefficient bound')
            require(start <= 0 and end <= 0, 'diagonal endpoint')
            linear = end-start+mixed
            # Difference is start + linear*f - mixed*f^2 in units 1/(2 D^2).
            if mixed > 0 and 0 < linear < 2*mixed:
                require(4*mixed*start + linear**2 <= 0, 'interior diagonal maximum')
            diagonal_count += 1

    require(77137**1027 >= 2**2000 * 20000**1027, 'base-two coefficient')
    require(RATIO > 3 and LIMIT < 3**8, 'additive-constant hypotheses')
    require(2*8 + 2 + 2*RATIO/(RATIO-1) < 21, 'additive constant')
    print('PASS certificate:', len(knots), 'dilation knots;', split_count,
          'splits;', diagonal_count, 'exact diagonal maxima; coefficient and +21.', flush=True)


def prefix_components(adjacency, size):
    """Compute components and graph distances directly, without a merge forest."""
    unseen = set(range(size))
    components, distances = [], {}
    while unseen:
        root = min(unseen)
        reached = {root}
        queue = [root]
        for v in queue:
            for w in adjacency[v]:
                if w < size and w not in reached:
                    reached.add(w)
                    queue.append(w)
        unseen.difference_update(reached)
        components.append(reached)
    for source in range(size):
        distance = {source: 0}
        queue = [source]
        for v in queue:
            for w in adjacency[v]:
                if w < size and w not in distance:
                    distance[w] = distance[v]+1
                    queue.append(w)
        distances[source] = distance
    return components, distances


def bipartite(adjacency):
    sides = {}
    for root in range(len(adjacency)):
        if root in sides:
            continue
        sides[root] = 0
        queue = [root]
        for v in queue:
            for w in adjacency[v]:
                if w in sides:
                    if sides[w] == sides[v]:
                        return False
                else:
                    sides[w] = 1-sides[v]
                    queue.append(w)
    return True


def graph_check():
    counts = Counter()
    branch_count = 0
    for n in range(1, 6):
        potential_edges = list(combinations(range(n), 2))
        for mask in range(2**len(potential_edges)):
            adj = [set() for _ in range(n)]
            for bit, (v, w) in enumerate(potential_edges):
                if mask & (1 << bit):
                    adj[v].add(w)
                    adj[w].add(v)
            if not bipartite(adj):
                continue
            counts[n] += 1
            color_law = {(): Rat(1)}
            level_law = {(): Rat(1)}
            for arriving in range(n):
                old_components, _ = prefix_components(adj, arriving)
                _, distances = prefix_components(adj, arriving+1)
                touched = [c for c in old_components if adj[arriving] & c]
                joined = set().union(*touched, {arriving})
                child_roots = [max(c) for c in touched]
                next_colors = defaultdict(Rat)
                for coloring, mass in color_law.items():
                    top = max(((coloring[v]+1)//2 for v in joined if v < arriving), default=0)
                    legal = []
                    if top:
                        for candidate in (2*top-1, 2*top):
                            proposed = coloring + (candidate,)
                            top_vertices = [v for v in joined if proposed[v] in (2*top-1, 2*top)]
                            # The paper's distance-parity definition of "matched".
                            if all((proposed[v] == proposed[w]) == (distances[v][w] % 2 == 0)
                                   for v in top_vertices for w in top_vertices):
                                legal.append(candidate)
                    require(len(legal) <= 1, 'ambiguous matched continuation')
                    choices = legal if legal else (2*top+1, 2*top+2)
                    for candidate in choices:
                        require(all(coloring[v] != candidate for v in adj[arriving] if v < arriving),
                                'improper paper coloring')
                        next_colors[coloring+(candidate,)] += mass/len(choices)
                color_law = next_colors
                next_levels = defaultdict(Rat)
                for levels, mass in level_law.items():
                    if not child_roots:
                        next_levels[levels+(1,)] += mass
                    else:
                        peak = max(levels[c] for c in child_roots)
                        multiplicity = sum(levels[c] == peak for c in child_roots)
                        stay = Rat(1, 2**(multiplicity-1))
                        next_levels[levels+(peak,)] += mass*stay
                        if stay < 1:
                            next_levels[levels+(peak+1,)] += mass*(1-stay)
                level_law = next_levels
                observed = defaultdict(Rat)
                for coloring, mass in color_law.items():
                    levels = tuple((c+1)//2 for c in coloring)
                    require(len(set(coloring)) <= 2*max(levels), 'color/level bound')
                    observed[levels] += mass
                require(dict(observed) == dict(level_law), 'joint prefix level distribution')
                require(sum(color_law.values()) == sum(level_law.values()) == 1, 'probability mass')
            branch_count += len(color_law)
    require(dict(counts) == {1: 1, 2: 2, 3: 7, 4: 41, 5: 376}, 'graph enumeration counts')
    print('PASS paper algorithm: bipartite graphs by size', dict(counts),
          '; final coloring branches', branch_count, '; every prefix joint law.', flush=True)


def binary_join(left_law, right_law):
    result = defaultdict(Rat)
    for x, px in left_law.items():
        for y, py in right_law.items():
            mass = px*py
            if x == y:
                result[x] += mass/2
                result[x+1] += mass/2
            else:
                result[max(x, y)] += mass
    return dict(result)


def merge_reduction_check():
    cases = 0
    for arity in range(1, 7):
        for children in product(range(1, 5), repeat=arity):
            folded = {children[0]: Rat(1)}
            for child in children[1:]:
                folded = binary_join(folded, {child: Rat(1)})
            peak = max(children)
            stay = Rat(1, 2**(children.count(peak)-1))
            original = {peak: stay, peak+1: 1-stay}
            for threshold in range(1, max(folded)+2):
                require(sum(p for t, p in folded.items() if t >= threshold) >=
                        sum(p for t, p in original.items() if t >= threshold),
                        'binary-fold stochastic domination')
            cases += 1
    # Test the fixed-coin monotonicity used to lift stochastic domination.
    for coin, x, y in product((0, 1), range(1, 9), range(1, 9)):
        def outcome(a, b):
            return max(a, b) + (coin if a == b else 0)
        require(outcome(x+1, y) >= outcome(x, y) and
                outcome(x, y+1) >= outcome(x, y), 'fixed-coin monotonicity')
    print('PASS binary reduction:', cases, 'fixed child-level tuples.', flush=True)


def tree_check(lower):
    # Every ordered full binary shape up to 10 leaves, no extremal-shape assumption.
    laws = {1: [{1: Rat(1)}]}
    total_shapes = 0
    for leaves in range(1, 11):
        if leaves > 1:
            laws[leaves] = [binary_join(p, q)
                            for a in range(1, leaves)
                            for p in laws[a] for q in laws[leaves-a]]
        for law in laws[leaves]:
            require(sum(law.values()) == 1, 'tree probability mass')
            for threshold in range(1, max(law)+3):
                tail = sum(p for t, p in law.items() if t >= threshold)
                argument = LIMIT*leaves*RATIO**(1-threshold)
                require(tail <= profile_value(lower, argument), 'tree tail invariant')
            # Recompute F from independent enumeration of child states below.
        total_shapes += len(laws[leaves])
    operator_cases = 0
    for left_size in range(1, 6):
        for right_size in range(1, 6):
            for p in laws[left_size]:
                for q in laws[right_size]:
                    combined = binary_join(p, q)
                    for t in range(2, max(combined)+2):
                        tail = lambda law, threshold: sum(v for k, v in law.items() if k >= threshold)
                        require(tail(combined, t) == merge_probability(
                            tail(p, t), tail(q, t), tail(p, t-1), tail(q, t-1)), 'binary operator')
                        operator_cases += 1
    require(total_shapes == 6918, 'Catalan shape enumeration')
    print('PASS tree tests:', total_shapes, 'ordered shapes through 10 leaves;',
          operator_cases, 'operator/tail identities.', flush=True)


def main():
    start = perf_counter_ns()
    graph_check()
    merge_reduction_check()
    lower, upper = build_certificate()
    validate_certificate(lower, upper)
    tree_check(lower)
    elapsed = (perf_counter_ns()-start)//1_000_000_000
    require(elapsed < 20*60, 'review checker exceeded 20 minutes')
    print('ALL CHECKS PASSED; exact arithmetic only; elapsed seconds:', elapsed, flush=True)


if __name__ == '__main__':
    main()
