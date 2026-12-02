"""Exact small-board checks for PROOF.md (run with Python 3.12)."""
from functools import cache
from itertools import combinations, permutations


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def bits(mask):
    while mask:
        bit = mask & -mask
        yield bit
        mask ^= bit


class Board:
    def __init__(self, n, edges):
        self.edges = tuple(edges)
        self.full = (1 << len(self.edges)) - 1
        self.inc = [0] * n
        for i, (u, v) in enumerate(self.edges):
            self.inc[u] |= 1 << i
            self.inc[v] |= 1 << i

    def edges_of_mask(self, mask):
        return (self.edges[e.bit_length() - 1] for e in bits(mask))

    def avoiding_colouring(self, board, q, r):
        """Assign the board edges in order; prune on a monochromatic star."""
        degrees = [[0] * len(self.inc) for _ in range(q)]

        def assign(todo):
            if not todo:
                return True
            e = todo & -todo
            u, v = self.edges[e.bit_length() - 1]
            for d in degrees:
                if max(d[u], d[v]) + 1 >= r:
                    continue
                d[u] += 1
                d[v] += 1
                ok = assign(todo ^ e)
                d[u] -= 1
                d[v] -= 1
                if ok:
                    return True
            return False

        return assign(board)

    def game(self, b, r):
        """Return minimax functions. Absent edges act like claimed Breaker edges."""
        @cache
        def maker(free, mine):
            # Entry: no previous Maker win (tested by the reply function).
            return any(reply(free ^ e, mine | e) for e in bits(free))

        @cache
        def reply(free, mine):
            if any((mine & inc).bit_count() >= r for inc in self.inc):
                return True
            # Include passing and all partial final rounds, with no assumption
            # that taking the full quota is optimal.
            for k in range(min(b, free.bit_count()), -1, -1):
                for take in combinations(bits(free), k):
                    if not maker(free ^ sum(take), mine):
                        return False
            return True

        return maker, reply


def containing_copy(copies, edge_count):
    full = (1 << edge_count) - 1
    wins = bytearray(full + 1)
    for c in copies:
        wins[c] = 1
    for i in range(edge_count):
        e = 1 << i
        for m in range(full + 1):
            if m & e and wins[m ^ e]:
                wins[m] = 1
    return wins


def avoids(todo, classes, wins):
    if not todo:
        return True
    e = todo & -todo
    for i, c in enumerate(classes):
        if not wins[c | e]:
            classes[i] |= e
            ok = avoids(todo ^ e, classes, wins)
            classes[i] ^= e
            if ok:
                return True
        if not c:
            break  # unused colours interchangeable
    return False


def general_search():
    # A relabelling orbit represents one graph padded with isolates to order 6.
    edges = list(combinations(range(6), 2))
    full = (1 << len(edges)) - 1
    relabel = [[1 << edges.index(tuple(sorted((p[u], p[v])))) for u, v in edges]
               for p in permutations(range(6))]
    orbits = {}
    seen = set()
    for h in range(full + 1):
        if h not in seen:
            idx = [e.bit_length() - 1 for e in bits(h)]
            orbit = {sum(f[i] for i in idx) for f in relabel}
            orbits[h] = orbit
            seen.update(orbit)
    stats = {}
    for h, copies in orbits.items():
        if not h or any(all(v in edges[e.bit_length()-1] for e in bits(h)) for v in range(6)):
            continue  # empty or a star (up to isolates)
        # Upward closure: a position contains a copy iff it contains one of
        # these images (non-induced subgraph test).
        wins = containing_copy(copies, len(edges))

        for b in range(2, len(edges)):
            if avoids(full, [0] * (b + 1), wins):
                break  # restrict colouring to any host, add unused colours

            @cache
            def game(free, mine):
                for e in bits(free):
                    left = free ^ e
                    if wins[mine | e] or all(game(left ^ sum(t), mine | e)
                                             for k in range(min(b, left.bit_count()), -1, -1)
                                             for t in combinations(bits(left), k)):
                        return True
                return False

            count = 0
            for host in orbits:
                if not avoids(host, [0] * (b + 1), wins):
                    require(game(host, 0), ('counterexample', edges, host, h, b))
                    count += 1
            stats[h, b] = count
            game.cache_clear()
    require(len(orbits) == 156 and stats == {(36, 2): 13, (37, 2): 2}, 'small search counts')
    print('Nonstar search: host/target representatives:', len(orbits),
          '; positive Ramsey counts by (target mask, bias):', stats)


def counterexample():
    edges = [(5*i, 5*i+j) for i in range(4) for j in range(1, 5)]
    board = Board(20, edges)
    stars = board.inc[::5]
    require(len(set().union(*map(set, edges))) == 20 and len(edges) == 16
            and all(s.bit_count() == 4 for s in stars), 'host counts')
    paths = []
    for i, j in combinations(range(len(edges)), 2):
        vertices = set(edges[i] + edges[j])
        if len(vertices) == 3:
            paths.append(((1 << i) | (1 << j), vertices))
    copies = {x | y for (x, u), (y, v) in combinations(paths, 2) if u.isdisjoint(v)}
    require(len(copies) == 216, 'distinct copies of two disjoint P3s')
    wins = containing_copy(copies, len(edges))
    require(not avoids(board.full, [0, 0, 0], wins), 'avoiding colouring found')

    def one(mask):
        require(mask != 0, 'strategy needs a free edge')
        return mask & -mask

    @cache
    def walk(free, mine, a, d, stage):
        for e in bits(free):
            left = free ^ e
            require(not wins[mine | e], ('Maker completed target', mine, e))
            s = next(s for s in stars if s & e)
            nxt = stage
            if s not in (a, d):  # guarded B or C
                take = left & s
            elif stage == 'waiting':
                if s == a:
                    take, nxt = one(left & d), 'guard D'
                else:
                    take, nxt = one(left & a) | one(left & d), 'split'
            elif stage == 'split':
                take, nxt = left & (d if s == a else a), 'finished'
            elif stage == 'guard D' and s == d:
                take, nxt = left & d, 'finished'
            else:
                take = 0
            require(take & ~left == 0 and take.bit_count() <= 2, 'illegal Breaker reply')
            walk(left ^ take, mine | e, a, d, nxt)

    for e in bits(board.full):
        a = next(s for s in stars if s & e)
        b, c, d = [s for s in stars if s != a]
        take = one(b) | one(c)
        require(not wins[e] and not take & e and take.bit_count() == 2, 'opening')
        walk(board.full ^ e ^ take, e, a, d, 'waiting')
    walk.cache_clear()
    print('Counterexample 4 K1,4 vs 2 P3: 216 target copies; no avoiding 3-colouring; '
          'Breaker strategy survives all Maker lines at bias 2.')


def main():
    general_search()
    counterexample()
    g = Board(5, combinations(range(5), 2))
    boards = range(g.full + 1)
    tested = 0
    for mask in boards:
        deg = [(m & mask).bit_count() for m in g.inc]
        for D in range(1, 6):
            if max(deg) <= D and not any(deg[u] == deg[v] == D
                                         for u, v in g.edges_of_mask(mask)):
                require(g.avoiding_colouring(mask, D, 2), ('lemma', mask, D))

    for b in range(1, 4):
        q = b + 1
        for r in range(1, 6):
            D = q * (r - 1)
            maker, reply = g.game(b, r)
            for mask in boards:
                ramsey = not g.avoiding_colouring(mask, q, r)
                win = maker(mask, 0)
                deg = [(m & mask).bit_count() for m in g.inc]
                adjacent = any(deg[u] == deg[v] == D for u, v in g.edges_of_mask(mask))
                sufficient = max(deg) > D or adjacent
                require(not ramsey or sufficient, ('degree alternative', b, r, mask))
                require(not sufficient or win, ('strategy', b, r, mask))
                require(not ramsey or win, ('implication', b, r, mask))
                tested += 1
            maker.cache_clear()
            reply.cache_clear()
    print(f'{len(boards)} labelled five-vertex boards: colouring lemma for D=1..5; '
          f'{tested} Ramsey/minimax comparisons for b=1..3, r=1..5.')

    # Replace 01 in K4 by 04 and 41.
    ex = Board(5, [e for e in combinations(range(4), 2) if e != (0, 1)]
               + [(0, 4), (1, 4)])
    require(len(ex.inc) == 5 and ex.full.bit_count() == 7
            and max(m.bit_count() for m in ex.inc) == 3, 'subdivision counts')
    nu = max(mask.bit_count() for mask in range(ex.full + 1)
             if all((mask & inc).bit_count() <= 1 for inc in ex.inc))
    require(nu == 2 and 3 * nu == 6 < 7 and 3 < 3 * (2 - 1) + 1 == 4,
            'matching bound and threshold')
    require(not ex.avoiding_colouring(ex.full, 3, 2) and ex.game(2, 2)[0](ex.full, 0),
            'subdivision Ramsey/game')
    star = Board(4, ((0, v) for v in range(1, 4)))
    require(max(m.bit_count() for m in star.inc) == 3
            and star.avoiding_colouring(star.full, 3, 2), 'contrasting star')

    # Two centres of degree q(r-1), all other vertices leaves.
    double = Board(12, [(0, 1)] + [(0, v) for v in range(2, 7)]
                   + [(1, v) for v in range(7, 12)])
    require(double.inc[0].bit_count() == double.inc[1].bit_count() == 3 * (3 - 1),
            'two-centre degrees')
    require(double.game(2, 3)[1](double.full ^ 1, 1), 'opening on 01')
    print('Subdivision, contrasting star, and the b=2, r=3 two-centre opening verified.')


if __name__ == '__main__':
    main()
