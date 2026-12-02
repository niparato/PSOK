"""Exact checks for the remote-transposition theorem in PROOF.md."""

from full import Solver, candidates, model, test
from layers import critical_patterns


def successors(state, d):
    # Endpoints have slots even at color 0; an interior zero can be drawn
    # from an unlimited supply. Two zeros never make a nontrivial move.
    slots = state + tuple(16*k for k in range(1, d))
    for i, c in enumerate(slots):
        if i and slots[i-1] == c:
            continue
        for j, t in enumerate(slots):
            if i == j or (j and slots[j-1] == t and j-1 != i):
                continue
            if abs((c >> 4) - (t >> 4)) > 1:
                continue
            a, b = c ^ (t & 12), t ^ (c & 3)
            if (a, b) == (c, t):
                continue
            changed = [s for k, s in enumerate(state) if k != i and k != j]
            for s in (a, b):
                if s & 15 or (s >> 4) in (0, d):
                    changed.append(s)
            yield tuple(sorted(changed))


def exchange(s):
    return tuple(sorted((v & ~15) | ((v & 5) << 1) | ((v & 10) >> 1) for v in s))


def projected_paths(d, expected_ball, expected_edges):
    r = 3*d - 3
    start = (5, 16*d+10)
    front = {start}
    depth = {start: 0}
    for k in range(1, r+1):
        front = {t for s in front for t in successors(s, d) if t not in depth}
        depth.update(dict.fromkeys(front, k))
    # Any shorter path, or one with a silent move, would give intersecting balls.
    other_ball = {exchange(s) for s in depth}
    if not other_ball.isdisjoint(depth):
        raise AssertionError('projected path of length <= 2r')
    middle = {}
    for s in front:
        mates = other_ball.intersection(successors(s, d))
        if mates:
            middle[s] = mates
    edges = sum(map(len, middle.values()))
    if (len(depth), edges) != (expected_ball, expected_edges):
        raise AssertionError((d, len(depth), edges))
    print(f'd={d}: projected ball {len(depth)}, central edges {edges}', flush=True)

    # Transitions of geodesics leading to/from central edges. The exchange
    # involution and path reversal identify the two sets of half paths.
    forward = [{} for _ in range(2*r+1)]
    forward[r] = middle
    active = set(middle)
    for k in range(r, 0, -1):
        layer = forward[k-1]
        for t in active:
            for s in successors(t, d):
                if depth.get(s) == k-1:
                    layer.setdefault(s, set()).add(t)
                    forward[2*r+1-k].setdefault(exchange(t), set()).add(exchange(s))
        active = layer
    return forward


def check_births(d, layers):
    start = (5, 16*d+10)
    maxima = []
    for h in range(1, d):
        def population(s):
            return sum(v >> 4 == h for v in s)

        scores = {start: 0}
        for layer in layers:
            after = {}
            for s, score in scores.items():
                for t in layer.get(s, ()):
                    birth = max(0, population(t)-population(s))
                    after[t] = max(after.get(t, 0), score+birth)
            scores = after
        if d == 2:
            if scores:
                raise AssertionError(scores)
        else:
            if scores != {exchange(start): 1}:
                raise AssertionError(scores)
            maxima.append(scores[exchange(start)])
    if maxima:
        print(f'  maximum births per interior layer: {maxima}')


def add(rows, c, t):
    out = list(rows)
    out[t] ^= rows[c]
    return tuple(out)


def path_ball(start, d, radius):
    seen = front = {start}
    for _ in range(radius):
        front = {add(s, c, t) for s in front for i in range(d)
                 for c, t in ((i, i+1), (i+1, i))} - seen
        seen = seen | front
    return seen


def path_word(d):
    if d == 2:
        return [(0, 1), (1, 0), (1, 2), (0, 1), (2, 1), (1, 0), (1, 2), (0, 1)]
    swap = [(0, 1), (1, 0), (0, 1)]
    return swap + [(c+1, t+1) for c, t in path_word(d-1)] + swap


def check_word(d, length):
    unit = tuple(1 << i for i in range(d+1))
    goal = (unit[-1], *unit[1:-1], unit[0])
    word = path_word(d)
    if len(word) != length or length != 6*d-4:
        raise AssertionError(word)
    s = unit
    for c, t in word:
        if abs(c-t) != 1 or min(c, t) < 0 or max(c, t) > d:
            raise AssertionError((c, t))
        s = add(s, c, t)
    if s != goal:
        raise AssertionError(s)
    return unit, goal


def check_path(d, length):
    unit, goal = check_word(d, length)
    r = 3*d-3
    if not path_ball(unit, d, r).isdisjoint(path_ball(goal, d, r+1)):
        raise AssertionError('shorter full-matrix path circuit')
    print(f'  exact full-matrix path cost: {length}')


def six_path_search():
    d = 5
    unit, goal = check_word(d, 26)
    # Four bit planes of width six, in the order used by the color search.
    s0 = 1 | (32 << 6) | (1 << 12) | (32 << 18)
    g0 = 32 | (1 << 6) | (32 << 12) | (1 << 18)
    gates = [(c,t) for i in range(d) for c,t in ((i,i+1),(i+1,i))]
    def moves(s):
        for c,t in gates:
            yield s ^ (((s >> c) & 65) << t) ^ (((s >> t) & (65 << 12)) << c)
    dist = {g0: 0}
    front = [g0]
    for k in range(1, 26):
        after = []
        for s in front:
            for u in moves(s):
                if u not in dist:
                    dist[u] = k
                    after.append(u)
        front = after
    if dist.get(s0) != 25:
        raise AssertionError(('projection distance', dist.get(s0)))
    exhausted = set()
    def visit(s, rows, rem, word):
        if (rows, rem) in exhausted:
            return
        exhausted.add((rows, rem))
        if rows == goal:
            raise AssertionError(('counterexample', word))
        if rem:
            for gate, u in zip(gates, moves(s)):
                if dist.get(u, 26) < rem:
                    visit(u, add(rows, *gate), rem-1, word+[gate])
    visit(s0, unit, 25, [])
    print('No path counterexample for six wires; projected distance', dist.get(s0), flush=True)


def universal_check():
    # Positive controls: force labels from legal circuits, both on single
    # wires and after merging several wires into a block.
    for d, cuts in ((2, (0,1)), (5, (0,2,4))):
        cols = [5] + [0]*(d-1) + [10]
        words = {h: [] for h in cuts}
        for c,t in path_word(d):
            x,z = cols[c]&3, cols[t]>>2
            if min(c,t) in cuts:
                words[min(c,t)].append(16*(c>t)+4*z+x)
            cols[c] ^= z<<2
            cols[t] ^= x
        labels = [tuple(words[h]) for h in cuts]
        p = tuple(map(len,labels))
        if max(p) <= 5 and any(w not in s for w,s in zip(labels,candidates(p))):
            raise AssertionError('lost legal word')
        with Solver(name='g4',bootstrap_with=model(p,[{w} for w in labels]).cl) as sol:
            if sol.solve() is not True:
                raise AssertionError('SAT encoding rejected legal word')
    expected = {(5,3,5): [2,2,2], (4,5,5,5): [2,8,8,2],
                (5,4,5,5): [2,10,20,2], (5,5,4,5): [2,20,10,2],
                (5,5,5,4): [2,8,8,2], (5,)*5: [14,84,60,84,14]}
    if critical_patterns() != expected.keys():
        raise AssertionError('critical pattern list')
    for pattern,counts in expected.items():
        if test(pattern) != counts:
            raise AssertionError('candidate word counts')


if __name__ == '__main__':
    six_path_search()
    for d, length, size, edges in ((2, 8, 117, 0), (3, 14, 11069, 12),
                                   (4, 20, 786050, 144)):
        layers = projected_paths(d, size, edges)
        check_births(d, layers)
        check_path(d, length)
    universal_check()
    print('All checks passed. Exact cost 6d-4 for every distance d > 1.')
