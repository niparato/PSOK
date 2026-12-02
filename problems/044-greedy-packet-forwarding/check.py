"""Exact checks in ordinary (router, time) coordinates. No row-model oracle."""
from collections import defaultdict
from fractions import Fraction
from functools import cache
from heapq import heappop, heappush
from itertools import combinations_with_replacement, product


def small_costs(packets):
    # Packets are (release, source, destination); tuple indices distinguish copies.
    r, s, d = map(tuple, zip(*packets))

    def steps(t, pos, greedy):
        queues = defaultdict(list)
        for j, x in enumerate(pos):
            if r[j] <= t and x < d[j]:
                queues[x].append(j)
        choices = []
        for x, js in queues.items():
            if greedy:
                best = max(t - r[j] + d[j] - x for j in js)
                choices.append([j for j in js if t - r[j] + d[j] - x == best])
            else:
                choices.append(js + [None])
        for sends in product(*choices):
            nxt = list(pos)
            cost = 0
            for j in sends:
                if j is not None:
                    nxt[j] += 1
                    if nxt[j] == d[j]:
                        cost = max(cost, t + 1 - r[j])
            yield tuple(nxt), cost

    @cache
    def worst(t, pos):
        if pos == d:
            return 0
        return max(max(cost, worst(t + 1, nxt)) for nxt, cost in steps(t, pos, True))

    def possible(T):
        @cache
        def visit(t, pos):
            if pos == d:
                return True
            if any(max(t, rel) + dst - x > rel + T
                   for x, rel, dst in zip(pos, r, d) if x < dst):
                return False
            return any(visit(t + 1, nxt) for nxt, _ in steps(t, pos, False))
        ok = visit(min(r), s)
        visit.cache_clear()
        return ok

    G = worst(min(r), s)
    worst.cache_clear()
    opt = next(T for T in range(max(dst - src for src, dst in zip(s, d)), G + 1)
               if possible(T))
    return opt, G


def exhaustive(k, nmax):
    types = [(r, s, d) for r in range(3) for d in range(1, k + 1) for s in range(d)]
    counts = defaultdict(int)
    peaks = defaultdict(Fraction)
    for n in range(1, nmax + 1):
        for ps in combinations_with_replacement(types, n):
            m = len({d for _, _, d in ps})
            opt, G = small_costs(ps)
            assert opt <= G <= opt + (m - 1) * (opt // 2), (ps, opt, G)
            counts[m] += 1
            peaks[m] = max(peaks[m], Fraction(G, opt))
    for m in sorted(counts):
        print(f'{k} routers, up to {nmax} packets, {m} destinations: '
              f'{counts[m]} cases, worst G/T = {peaks[m]}')


def three_batch_search():
    # Three destinations; the 0 -> 3 packets tie at router 0 with 0 -> 1.
    peak = Fraction(0)
    for a, b, e, v in product((3, 4), (1, 2), range(4, 7), range(5, 8)):
        ps = [(0, 0, 1)]*a + [(2, 0, 3)]*b + [(v, 1, 2)] + [(v, 2, 3)]*e
        opt, G = small_costs(ps)
        assert opt <= G <= opt + 2*(opt // 2), (ps, opt, G)
        if (a, b, e, v) == (4, 2, 6, 6):
            assert (opt, G) == (6, 8)
        peak = max(peak, Fraction(G, opt))
    assert peak == Fraction(4, 3)
    print(f'Three-destination batch search: maximum G/T = {peak}')


def lower(h):
    # A, B, D in the proof, using routers 1 and 2.
    ps = [(0, 1, 2)] * h + [(2, 1, 3)] * h + [(h + 3, 2, 3)] * (2 * h)
    for greedy in (False, True):
        pos = [s for _, s, _ in ps]
        trace = defaultdict(list)
        flow = 0
        for t in range(4 * h + 1):
            choices = {}
            for j, (r, _, d) in enumerate(ps):
                x = pos[j]
                if r <= t and x < d:
                    # In the comparison schedule prefer B; in Greedy use pi.
                    key = t - r + d - x if greedy else int(h <= j < 2 * h)
                    if x not in choices or key > choices[x][0]:
                        choices[x] = (key, j)
            for x, (_, j) in choices.items():
                trace[x, min(2, j // h)].append(t)
                pos[j] += 1
                if pos[j] == ps[j][2]:
                    flow = max(flow, t + 1 - ps[j][0])
        assert pos == [d for _, _, d in ps]
        if greedy:
            expected = (range(h), range(h, 2*h), range(h+1, 2*h+1), range(2*h+1, 4*h+1))
            assert flow == 3*h - 2
        else:
            expected = ([0, 1, *range(h+2, 2*h)], range(2, h+2), range(3, h+3),
                        range(h+3, 3*h+3))
            assert flow == 2*h == ps.count((h+3, 2, 3))
        for key, times in zip(((1, 0), (1, 1), (2, 1), (2, 2)), expected):
            assert trace[key] == list(times)


def followup_search():
    types = [(r, s, d) for r in range(3) for d in range(1, 5) for s in range(d)]
    count = peak = 0
    for ps in combinations_with_replacement(types, 5):
        if len({d for _, _, d in ps}) != 4 or max(d-s for _, s, d in ps) < 3:
            continue
        opt, G = small_costs(ps)
        peak = max(peak, Fraction(G, opt))
        count += 1
    assert (count, peak) == (24948, 1)
    print(f'Follow-up multiset search: {count} inputs, maximum G/T = {peak}')


def stages(n, h):
    # Build labelled copies and expand the proposed offline schedule hop by hop.
    def b(i):
        return i*(i-1)//2

    K = b(n+1)
    assert h > K
    packets = []
    releases = defaultdict(list)
    occupied = set()
    offline = last_flow = 0
    for i in range(1, n+1):
        for x in range(b(i), b(i+1)):
            for train in (False, True):
                d = min(K, b(i+2)) if train else x+1
                assert 0 < d-x <= K
                r = x*h + (K if train else 0) + x
                first_O = (x if train else x+1)*h + K + x
                first_G = ((x+i) if train else (b(i+1)-1))*h + x
                for copy in range(h):
                    j = len(packets)
                    packets.append((r, x, d, first_G))
                    releases[r].append(j)
                    t = first_O + copy
                    assert t >= r
                    for y in range(x, d):
                        assert (t, y) not in occupied
                        occupied.add((t, y))
                        t += 1
                    offline = max(offline, t-r)
    assert offline == 2*h + K

    # Independent Greedy simulation: choose by (r-d) in ordinary time. Later
    # labels win ties. Each transmission is checked against its batch interval.
    queues = [[] for _ in range(K)]
    arrivals = defaultdict(list)
    done = t = G = 0
    limit = (K+n+1)*h + K
    while done < len(packets):
        assert t <= limit
        for j in releases.pop(t, ()):
            r, x, d, _ = packets[j]
            heappush(queues[x], (r-d, -j))
        for y, j in arrivals.pop(t, ()):
            r, _, d, _ = packets[j]
            heappush(queues[y], (r-d, -j))
        for y, queue in enumerate(queues):
            if not queue:
                continue
            _, negj = heappop(queue)
            j = -negj
            r, x, d, first = packets[j]
            assert first+y-x <= t < first+y-x+h
            if y+1 < d:
                arrivals[t+1].append((y+1, j))
            else:
                done += 1
                G = max(G, t+1-r)
                if x == K-1 and r == x*h+K+x:
                    last_flow = max(last_flow, t+1-r)
        t += 1
    assert last_flow == (n+1)*h-K
    assert G == (n+1)*h-K+n-1
    if (n, h) == (4, 40):
        assert last_flow == 190 and offline == 90 and last_flow > 2*offline
    return G, offline


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O to enable checks')
    followup_search()
    exhaustive(3, 4)
    exhaustive(4, 4)
    three_batch_search()
    for h in range(4, 65):
        lower(h)
    print('Lower-bound schedules and costs passed for every h from 4 to 64.')
    for n in range(1, 13):
        K = n*(n+1)//2
        for h in (K+1, 4*K):
            G, off = stages(n, h)
            print(f'{n} stages, batch {h}: Greedy {G}, offline certificate {off}')
