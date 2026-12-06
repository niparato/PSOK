"""Exhaustive small-graph checks for the reduction (Python 3.12)."""
from fractions import Fraction as Q
from itertools import permutations, product


def instance(n, edges):
    # States 0..n-1 are vertices; start=n, sink=n+1; then two states per arc.
    m = len(edges)
    size = n + 2*m + 2
    start, sink = n, n+1
    eps = Q(1, 2*n)

    def blank():
        return [((0, sink), (0, sink)) for _ in range(size)]

    first, last = [], []
    middle = blank()
    for i, (u, v) in enumerate(edges):
        g = n+2+2*i
        arr = blank()
        arr[start] = ((0, g), (eps, g+1))
        first.append((Q(1, m), arr))
        middle[g] = ((0, u), (0, v))
        middle[g+1] = ((0, v), (0, v))
    for j in range(n):
        arr = blank()
        arr[j] = ((1, sink), (1, sink))
        last.append((Q(1, n), arr))
    laws = (first, [(Q(1), middle)], last)
    assert tuple(map(len, laws)) == (m, 1, n)
    for law in laws:
        assert sum(p for p, _ in law) == 1
        for p, arr in law:
            assert p > 0 and len(arr) == size
            assert all(len(row) == 2 for row in arr)
            assert all(0 <= r <= 1 and 0 <= s < size for row in arr for r, s in row)
    return laws


def scores(s, window, terminal):
    """Eq. (37), grouped by first action. Each time appears once per path."""
    best = [None, None]
    for actions in product(range(2), repeat=len(window)):
        t, reward = s, 0
        for arr, a in zip(window, actions):
            r, t = arr[t][a]
            reward += r
        score = reward + terminal[t]
        a = actions[0]
        if best[a] is None or score > best[a]:
            best[a] = score
    return best


def conditional_totals(start, first, middle, last, zero):
    # Force each initial action, then execute MPC with the updated windows.
    totals = []
    for reward, s in first[start]:
        total = 0
        for p, arr in last:
            q = scores(s, (middle, arr), zero)
            r2, t = middle[s][q.index(max(q))]
            q = scores(t, (arr,), zero)
            r3, end = arr[t][q.index(max(q))]
            assert end == start+1
            total += p * (reward + r2 + r3)
        totals.append(total)
    return totals


def min_deletions(n, edges):
    # Enumerate every kept subset; independently detect cycles by DFS.
    best = len(edges)
    for keep in product((False, True), repeat=len(edges)):
        adj = [[] for _ in range(n)]
        for take, (u, v) in zip(keep, edges):
            if take:
                adj[u].append(v)
        color = [0]*n

        def cycle(u):
            if color[u]:
                return color[u] == 1
            color[u] = 1
            if any(cycle(v) for v in adj[u]):
                return True
            color[u] = 2
            return False

        if not any(cycle(u) for u in range(n)):
            best = min(best, keep.count(False))
    return best


def check_graph(n, edges):
    m = len(edges)
    eps, good, bad = Q(1, 2*n), Q(2, n), Q(3, 2*n)
    assert 0 < eps <= Q(1, 4) and bad == eps + Q(1, n) and good-bad == eps
    first, [(_, middle)], last = instance(n, edges)
    zero = [0]*len(middle)
    returns = [conditional_totals(n, arr, middle, last, zero) for _, arr in first]
    assert all(pair == [good, bad] for pair in returns)

    def forward(order):
        return sum(order.index(u) < order.index(v) for u, v in edges)

    F = max(map(forward, permutations(range(n))))
    deleted = min_deletions(n, edges)
    assert F == m-deleted
    best_return = Q(0)
    ties = 0
    for ticks in product(range(2*n-1), repeat=n):
        x = [t*eps for t in ticks]
        table = x + zero[n:]
        order = sorted(range(n), key=x.__getitem__, reverse=True)
        count = forward(order)
        rank_table = sorted(ticks) == list(range(0, 2*n, 2))
        if rank_table:
            assert all(x[w] == Q(n-1-i, n) for i, w in enumerate(order))
        sums, counts = [Q(0), Q(0)], [0, 0]
        for i, ((u, v), (p, arr)) in enumerate(zip(edges, first)):
            qg, qb = scores(n, (arr, middle), table)
            assert (qg, qb) == (max(x[u], x[v]), eps+x[v])
            ties += int(qg == qb)
            if rank_table:
                assert qg != qb and (qg > qb) == (order.index(u) < order.index(v))
            for rule, choose_g in enumerate((qg >= qb, qg > qb)):
                assert not choose_g or x[u] > x[v]
                sums[rule] += p * returns[i][0 if choose_g else 1]
                counts[rule] += choose_g
        for value, c in zip(sums, counts):
            assert value == bad + Q(c, 2*n*m) and c <= count <= F
            if rank_table:
                assert c == count
            if value == bad + Q(F, 2*n*m):
                assert m-count == deleted
            best_return = max(best_return, value)
    assert ties > 0 and best_return == bad + Q(F, 2*n*m)
    for k in range(m+1):
        assert (best_return >= bad + Q(m-k, 2*n*m)) == (deleted <= k)


def main():
    if not __debug__:
        raise RuntimeError('Run without -O to enable checks')
    for n in (2, 3):
        arcs = list(permutations(range(n), 2))
        graphs = 0
        for present in product((False, True), repeat=len(arcs)):
            edges = [e for e, take in zip(arcs, present) if take]
            if edges:
                check_graph(n, edges)
                graphs += 1
        assert graphs == 2**(n*(n-1))-1
        print(f'n={n}: {graphs} digraphs, {(2*n-1)**n} tables per graph, both tie rules: OK')
    print('Exact MPC returns, order extraction, and feedback-arc thresholds verified.')


if __name__ == '__main__':
    main()
