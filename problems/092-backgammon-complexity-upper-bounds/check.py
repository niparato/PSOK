"""Exact finite checks for PROOF.md. Run with Python 3.12."""
from itertools import product


def check(condition, msg):
    if not condition:
        raise AssertionError(msg)


def attractor(rows, existential, target, loss):
    """rows[v][r] lists all turn successors for public roll r."""
    ranks = dict.fromkeys(target, 0)
    while True:
        level = {v for v, rolls in rows.items() if v not in ranks and v not in loss
                 and all((any if v in existential else all)(w in ranks for w in moves)
                         for moves in rolls)}
        if not level:
            return ranks
        k = max(ranks.values()) + 1
        ranks.update(dict.fromkeys(level, k))


def tiny_arenas():
    # 0: proponent moves, 1: opponent moves, 2: target. Two possible rolls.
    subsets = [tuple(i for i in range(3) if mask >> i & 1) for mask in range(1, 8)]
    count = 0
    for a, b, c, d in product(subsets, repeat=4):
        rows = {0: (a, b), 1: (c, d)}
        ranks = attractor(rows, {0}, {2}, set())
        # Independent oracle: try every stationary roll-dependent proponent
        # policy, branch over every adverse choice, reject non-target cycles.
        won = {2}
        for x, y in product(a, b):
            edges = {0: {x, y}, 1: set(c + d)}

            def all_end(v, seen):
                if v == 2:
                    return True
                if v in seen:
                    return False
                return all(all_end(w, seen | {v}) for w in edges[v])

            won.update(v for v in edges if all_end(v, set()))
        check(set(ranks) == won, rows)

        # Compare two different algorithms for an exogenous prescribed word:
        # on the product use unbounded reachability, on boards use a horizon.
        face, step = (0, 0, 1), (1, 2, 1)
        prod_rows = {(v, i): [[(w, step[i]) for w in rolls[face[i]]]]
                     for v, rolls in rows.items() for i in range(3)}
        prod_ranks = attractor(prod_rows, {(0, i) for i in range(3)},
                               {(2, i) for i in range(3)}, set())
        back = {2}
        for t in reversed(range(3*3)):
            phase = 0
            for _ in range(t):
                phase = step[phase]
            back = {2} | {v for v, rolls in rows.items() if
                          (any if v == 0 else all)(w in back for w in rolls[face[phase]])}
        check(back == {v for v in range(3) if (v, 0) in prod_ranks}, 'clock horizon')
        count += 1
    check(count == 7**4, 'arena count')
    return count


N = 12
HOME = 6
OFF = N + 1
ROLLS = tuple(product(range(1, 7), repeat=2))


def moves(state, roll, n=N):
    """One piece per side; coordinates increase along that side's route."""
    off = n+1
    x, y, side = state
    if side:
        x, y = y, x
    a, b = roll
    orders = ((a,)*4,) if a == b else ((a, b), (b, a))
    leaves = []
    for order in orders:
        u, v = x, y
        used = []
        for die in order:
            if u == off:
                break
            dest = u + die  # from the bar (0) this is entry
            if dest >= off:
                check(u > n - HOME, 'bearing outside home')
                # Only one checker, hence always the farthest back.
                u = off
            else:
                u = dest
                if 1 <= v <= n and u + v == off:
                    v = 0
            used.append(die)
        end = (v, u, 0) if side else (u, v, 1)
        leaves.append(((len(used), used[0] if len(used) == 1 else 0), end))
    best = max(key for key, _ in leaves)
    return frozenset(end for key, end in leaves if key == best)


def backgammon():
    states = {(x, y, side) for x, y, side in product(range(OFF+1), range(OFF+1), range(2))
              if not (1 <= x <= N and 1 <= y <= N and x+y == OFF)
              and (x, y) != (OFF, OFF)}
    target = {v for v in states if v[0] == OFF}
    loss = {v for v in states if v[1] == OFF}
    live = states - target - loss
    rows = {v: tuple(moves(v, r) for r in ROLLS) for v in live}
    check(len(ROLLS) == 36, 'roll count')
    check(all(m and m <= states for rolls in rows.values() for m in rolls), 'illegal successor')
    own = {v for v in live if not v[2]}
    ranks = attractor(rows, own, target, loss)
    # Check the exact minimax distance equations: None is infinity.
    def low(ds):
        return min((d for d in ds if d is not None), default=None)

    def high(ds):
        return None if None in ds else max(ds)

    for v, rolls in rows.items():
        d = high([(low if v in own else high)([ranks.get(w) for w in m]) for m in rolls])
        check(ranks.get(v) == (None if d is None else d+1), ('distance', v))
    p = 2
    dense = 1 + 2*(N+2)*p.bit_length()
    sparse = 1 + p*(N+1).bit_length()
    check(max(ranks.values()) <= len(states) <= 1 << min(dense, sparse), 'state bound')
    cycle = (0, 8, 0), (5, 0, 1)
    check(moves(cycle[0], (2, 3)) == {cycle[1]} and moves(cycle[1], (2, 6)) == {cycle[0]}, 'capture cycle')
    check(moves(cycle[0], (6, 6)) <= target, 'winning exit from cycle')
    return len(states), len(ranks), max(ranks.values())


def switch_search():
    counts = []
    witness = ((0, 4, 0), (3, 3), (1, 1), (4, 4))
    for n in range(12, 16):
        found = []
        for y in range(1, n+1):
            start = (0, y, 0)
            for a in ROLLS:
                first = moves(start, a, n)
                if len(first) != 1:
                    continue
                mid, = first
                if mid[1:] != (0, 1) or mid[0] == n+1:
                    continue
                for b in ROLLS:
                    if moves(mid, b, n) != {start}:
                        continue
                    for c in ROLLS:
                        exits = moves(start, c, n)
                        if (c[0] == c[1] and 4*c[0] == n+1
                                and all(v[0] == n+1 for v in exits)):
                            found.append((start, a, b, c))
        counts.append(len(found))
        if n == 15:
            check(witness in found, 'missing exact-exit gadget')
    check(counts == [0, 0, 0, 111], ('pair search', counts))
    return counts


def check_controllers():
    start, mid = (0, 4, 0), (12, 0, 1)
    loop, reply, take = (3, 3), (1, 1), (4, 4)
    row = {r: moves(start, r, 15) for r in (loop, take)}
    ret = moves(mid, reply, 15)
    check(row[loop] == {mid} and ret == {start} and row[take] == {(16, 0, 1)},
          'round endpoints')
    # All autonomous maps, accepting subsets and starts on three round states.
    for f in product(range(3), repeat=3):
        for mask in range(8):
            rows = {}
            target = set()
            for i in range(3):
                succ = row[take if mask >> i & 1 else loop]
                rows[start, i] = [[(v, i) for v in succ]]
                rows[mid, i] = [[(v, f[i]) for v in ret]]
                target.update((v, i) for v in succ if v[0] == 16)
            ranks = attractor(rows, {(start, i) for i in range(3)}, target, set())
            for i in range(3):
                j = i
                for k in range(3):
                    if mask >> j & 1:
                        check(ranks.get((start, i)) == 2*k+1, 'finite control win')
                        break
                    j = f[j]
                else:
                    check((start, i) not in ranks, 'finite control avoidance')

    # Simulate the bounded computation for machines that make H transitions
    # then halt (or never halt); independently compare to the predicted word.
    for h in (None, *range(9)):
        period = 1 if h is None else 1 << h
        for j in range(1, 3*period+1):
            k, z = 0, j
            while z % 2 == 0:
                z //= 2
                k += 1
            pos = 0
            for _ in range(k):
                if pos == h:
                    break
                pos += 1
            win = pos == h
            check(win == (h is not None and j % period == 0), 'periodic query')
            nexts = row[take if win else loop]
            check(all(v[0] == 16 if win else v == mid for v in nexts), 'switch turn')


def check_period_bound():
    # Unknown pure period d <= D, encoded here by all two-symbol words.
    for D in range(1, 8):
        for d in range(1, D+1):
            for word in product((0, 1), repeat=d):
                p = next(p for p in range(1, D+1)
                         if all(word[i % d] == word[(i+p) % d] for i in range(D)))
                check(all(word[i % p] == word[i % d] for i in range(p*d)),
                      'recovered period')


if __name__ == '__main__':
    print('Exact four-use switch search, ordered witnesses on n=12..15:', switch_search())
    check_controllers()
    check_period_bound()
    print('Finite controller products, periodic switch queries and period recovery passed.')
    print('Exhaustively checked adversarial arenas:', tiny_arenas())
    s, w, k = backgammon()
    print(f'One-checker boards with side to move: {s}; sure-winning (including targets): {w}; max winning rank: {k}.')
    print('State bounds, minimax distances, forced capture cycle, and winning exit passed.')
