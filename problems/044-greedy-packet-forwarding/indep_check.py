"""Independent exact review checks, derived from paper.txt's physical-slot rules.

No solver module is imported. Small instances use forward reachable-state sets
(including idle actions for OPT), not an assumed optimum or a row schedule.
The large certificates are expanded into labelled, unit-time transmissions.
"""
from collections import defaultdict, deque
from fractions import Fraction
from itertools import combinations_with_replacement, product


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


class SmallInstance:
    def __init__(self, packets):
        self.packets = tuple(sorted(packets))
        self.release = tuple(p[0] for p in self.packets)
        self.start = tuple(p[1] for p in self.packets)
        self.end = tuple(p[2] for p in self.packets)
        self.groups = []
        a = 0
        while a < len(packets):
            b = a + 1
            while b < len(packets) and self.packets[b] == self.packets[a]:
                b += 1
            if b - a > 1:
                self.groups.append((a, b))
            a = b

    def successors(self, time, state, greedy):
        # Indistinguishable copies are represented by sorted positions. At a
        # router it suffices to choose one representative of each packet type.
        waiting = defaultdict(list)
        seen = set()
        for j, x in enumerate(state):
            if self.release[j] <= time and x < self.end[j]:
                signature = (self.packets[j], x)
                if signature not in seen:
                    seen.add(signature)
                    waiting[x].append(j)
        choices = []
        for x, js in waiting.items():
            if greedy:
                priority = max(time - self.release[j] + self.end[j] - x for j in js)
                choices.append(tuple(j for j in js
                                     if time - self.release[j] + self.end[j] - x == priority))
            else:
                choices.append((None, *js))
        for selection in product(*choices):
            new = list(state)
            flow = 0
            for j in selection:
                if j is not None:
                    new[j] += 1
                    if new[j] == self.end[j]:
                        flow = max(flow, time + 1 - self.release[j])
            for a, b in self.groups:
                new[a:b] = sorted(new[a:b])
            yield tuple(new), flow

    def worst_greedy(self):
        frontier = {self.start: 0}
        answer = 0
        # A nonempty system makes at least one hop each slot after last release.
        limit = max(self.release) + sum(d - s for _, s, d in self.packets) + 1
        for time in range(min(self.release), limit):
            following = {}
            for state, cost in frontier.items():
                if state == self.end:
                    answer = max(answer, cost)
                    continue
                for new, flow in self.successors(time, state, True):
                    value = max(cost, flow)
                    if value > following.get(new, -1):
                        following[new] = value
            frontier = following
            if not frontier:
                return answer
        raise AssertionError('Greedy did not terminate within total-work horizon')

    def feasible(self, bound):
        frontier = {self.start}
        for time in range(min(self.release), max(self.release) + bound + 1):
            if self.end in frontier:
                return True
            following = set()
            for state in frontier:
                # Even continuous forwarding from now must meet each deadline.
                if any(x < d and max(time, r) + d - x > r + bound
                       for x, (r, _, d) in zip(state, self.packets)):
                    continue
                for new, _ in self.successors(time, state, False):
                    if all(x == d or max(time + 1, r) + d - x <= r + bound
                           for x, (r, _, d) in zip(new, self.packets)):
                        following.add(new)
            frontier = following
            if not frontier:
                return False
        return False

    def costs(self):
        greedy = self.worst_greedy()
        low = max(d - s for _, s, d in self.packets)
        high = greedy
        while low < high:
            mid = (low + high) // 2
            if self.feasible(mid):
                high = mid
            else:
                low = mid + 1
        require(self.feasible(low), ('no offline schedule', self.packets, low))
        return low, greedy


def check_small_searches():
    for routers, expected in ((3, 7314), (4, 46375)):
        types = [(r, s, d) for r in range(3)
                 for s in range(routers) for d in range(s + 1, routers + 1)]
        count = 0
        peak = Fraction(0)
        for size in range(1, 5):
            for packets in combinations_with_replacement(types, size):
                opt, greedy = SmallInstance(packets).costs()
                destinations = len({d for _, _, d in packets})
                require(opt <= greedy <= opt + (destinations - 1) * (opt // 2),
                        ('previous finite inequality', packets, opt, greedy))
                peak = max(peak, Fraction(greedy, opt))
                count += 1
        require((count, peak) == (expected, 1), ('small search', routers, count, peak))
        print(f'PASS: {routers} routers, <=4 packets: {count} inputs, worst ratio {peak}', flush=True)

    types = [(r, s, d) for r in range(3) for s in range(4) for d in range(s + 1, 5)]
    count = 0
    peak = Fraction(0)
    for packets in combinations_with_replacement(types, 5):
        if {d for _, _, d in packets} != {1, 2, 3, 4}:
            continue
        if all(d - s <= 2 for _, s, d in packets):
            continue
        opt, greedy = SmallInstance(packets).costs()
        count += 1
        peak = max(peak, Fraction(greedy, opt))
    require((count, peak) == (24948, 1), ('five-packet search', count, peak))
    print(f'PASS: five-packet search: {count} inputs, worst ratio {peak}', flush=True)

    peak = Fraction(0)
    count = 0
    for short, long, release, right in product((3, 4), (1, 2), (4, 5, 6), (5, 6, 7)):
        packets = ([(0, 0, 1)] * short + [(2, 0, 3)] * long
                   + [(release, 1, 2)] + [(release, 2, 3)] * right)
        opt, greedy = SmallInstance(packets).costs()
        require(opt <= greedy <= opt + 2 * (opt // 2), ('batch grid', packets, opt, greedy))
        if (short, long, release, right) == (4, 2, 6, 6):
            require((opt, greedy) == (6, 8), ('named small example', opt, greedy))
        peak = max(peak, Fraction(greedy, opt))
        count += 1
    require((count, peak) == (36, Fraction(4, 3)), ('batch grid summary', count, peak))
    print(f'PASS: {count} three-destination batch inputs, worst ratio {peak}', flush=True)


def validate_schedule(packets, paths):
    """Check all capacity, release, route, and precedence constraints literally."""
    require(len(paths) == len(packets), 'missing packet paths')
    occupied = set()
    maximum = 0
    hops = 0
    for (release, source, destination), path in zip(packets, paths):
        require(0 <= release and 0 <= source < destination, 'invalid packet')
        require(len(path) == destination - source, 'wrong path length')
        ready = release
        for offset, (time, router) in enumerate(path):
            require(router == source + offset and time >= ready,
                    ('release/precedence/route violation', release, source, destination, path))
            require((time, router) not in occupied, ('capacity violation', time, router))
            occupied.add((time, router))
            ready = time + 1
            hops += 1
        maximum = max(maximum, ready - release)
    return maximum, hops


def simulate_greedy(packets, routers, reverse_copies=False):
    """Physical slots, simultaneous sends, priority t-r+remaining length.

    Batch queues only merge identical (release, source, destination) packets.
    Copies remain labelled and receive separately validated full hop histories.
    """
    types = sorted(set(packets))
    type_id = {packet: i for i, packet in enumerate(types)}
    releases = defaultdict(list)
    for j, packet in enumerate(packets):
        releases[packet[0]].append(j)
    queues = [defaultdict(deque) for _ in range(routers)]
    paths = [[] for _ in packets]
    arriving = []
    completed = 0
    time = min(releases)
    limit = max(releases) + sum(d - s for _, s, d in packets) + 1
    while completed < len(packets):
        require(time <= limit, 'simulation horizon exceeded')
        for router, j in arriving:
            queues[router][type_id[packets[j]]].append(j)
        for j in releases.get(time, ()):
            queues[packets[j][1]][type_id[packets[j]]].append(j)
        arriving = []
        for router, batches in enumerate(queues):
            if not batches:
                continue
            best = max(batches, key=lambda b: time - types[b][0] + types[b][2] - router)
            j = batches[best].pop() if reverse_copies else batches[best].popleft()
            if not batches[best]:
                del batches[best]
            paths[j].append((time, router))
            if router + 1 == packets[j][2]:
                completed += 1
            else:
                arriving.append((router + 1, j))
        time += 1
    return paths


def check_paper_regression():
    # Proposition 1 in paper.txt, routers relabelled 0,1,2. The delayed
    # length-one batch at router 1 alone proves OPT >= 2h.
    for h in range(4, 65):
        packets = [(0, 0, 1)] * h + [(2, 0, 2)] * h + [(h + 3, 1, 2)] * (2 * h)
        paths = []
        short_slots = list(range(2)) + list(range(h + 2, 2 * h))
        for t in short_slots:
            paths.append([(t, 0)])
        for t in range(2, h + 2):
            paths.append([(t, 0), (t + 1, 1)])
        for t in range(h + 3, 3 * h + 3):
            paths.append([(t, 1)])
        offline, _ = validate_schedule(packets, paths)
        greedy, _ = validate_schedule(packets, simulate_greedy(packets, 2))
        require((offline, greedy) == (2 * h, 3 * h - 2), ('paper regression', h, offline, greedy))
    print('PASS: paper Proposition 1, h=4..64; schedules and matching OPT load bound', flush=True)


def check_family(n, h, reverse=False):
    # Build groups by successive sizes rather than using the proposed trace.
    groups = []
    right = 0
    for size in range(1, n + 1):
        groups.append(tuple(range(right, right + size)))
        right += size
    K = right
    require(h > K, ('invalid batch size', n, h))
    packets, metadata, offline_paths = [], [], []
    batch_keys = []
    for index, sources in enumerate(groups):
        destination = groups[index + 1][-1] + 1 if index + 1 < n else K
        for source in sources:
            for crossing in (False, True):
                release = source * h + source + (K if crossing else 0)
                dest = destination if crossing else source + 1
                batch_keys.append(release - dest)
                for copy in range(h):
                    packets.append((release, source, dest))
                    metadata.append((index + 1, crossing))
                    start = source * h + K + (0 if crossing else h) + copy
                    offline_paths.append([(start + router, router) for router in range(source, dest)])
    require(all(a < b for a, b in zip(batch_keys, batch_keys[1:])), 'cross-batch priority tie/order')
    offline, hops = validate_schedule(packets, offline_paths)
    require(offline == 2 * h + K, ('offline maximum', n, h, offline))
    paths = simulate_greedy(packets, K, reverse)
    greedy, greedy_hops = validate_schedule(packets, paths)
    require(hops == greedy_hops, 'hop count mismatch')
    trace = defaultdict(list)
    for j, ((_, source, _), path, (group, crossing)) in enumerate(zip(packets, paths, metadata)):
        start_row = ((source + group) if crossing else (groups[group - 1][-1])) * h
        for time, router in path:
            require(start_row <= time - router < start_row + h,
                    ('claimed trace interval', n, h, j, time, router))
            if crossing:
                require(time - router == path[0][0] - source, ('through packet waited', j))
            trace[source, crossing, router].append(time - router)
    for (source, crossing, router), rows in trace.items():
        group = metadata[2 * source * h][0]
        first = ((source + group) if crossing else groups[group - 1][-1]) * h
        require(sorted(rows) == list(range(first, first + h)), ('incomplete batch interval', source, router))
    expected = (n + 1) * h - K + n - 1
    require(greedy == expected, ('Greedy maximum', n, h, greedy, expected))
    if (n, h) == (4, 40):
        require((greedy, offline) == (193, 90) and greedy > 2 * offline, 'named counterexample')
    return len(packets), hops, greedy, offline


def check_families():
    cases = {(n, h) for n in range(1, 13)
             for h in (n * (n + 1) // 2 + 1, 2 * n * (n + 1))}
    cases.add((4, 40))
    total_packets = total_hops = 0
    for n, h in sorted(cases):
        packets, hops, greedy, offline = check_family(n, h)
        total_packets += packets
        total_hops += hops
        print(f'PASS: family n={n}, h={h}: {packets} packets, {hops} hops per schedule; '
              f'G={greedy}, certificate={offline}, ratio>={Fraction(greedy, offline)}', flush=True)
    # Explicitly vary equal-copy choices. Unequal batches cannot tie, as checked.
    for n in range(1, 5):
        check_family(n, n * (n + 1) // 2 + 1, reverse=True)
    # Exact checks of the displayed affine gap and its positive slope. The
    # all-h limit itself is an algebraic argument, not a finite experiment.
    for n in range(2, 13):
        K = n * (n + 1) // 2
        c = Fraction(n + 1, 2) - Fraction(1, 7)
        slope = n + 1 - 2 * c
        require(slope > 0, 'nonpositive gap slope')
        for h in (K + 1, 4 * K):
            gap = (n + 1) * h - K + n - 1 - c * (2 * h + K)
            require(gap == slope * h - (1 + c) * K + n - 1, 'gap identity')
    print(f'PASS: {len(cases)} family cases; {total_packets} labelled packets and '
          f'{total_hops} hops per schedule, plus 4 reverse-copy runs', flush=True)


def main():
    check_small_searches()
    check_paper_regression()
    check_families()
    print('ALL INDEPENDENT EXACT CHECKS PASSED. The universal trace and limiting '
          'argument still require the mathematical review, not finite testing.', flush=True)


if __name__ == '__main__':
    main()
