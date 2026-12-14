"""Independent finite checks of SOLUTION.md (standard library, Python 3.12).

Unlike the described one/two-vertex binary-reward, two-direction checks, this
uses all 343 three-vertex non-dead-end simple digraphs (loops included), a
nonconstant rational reward profile and its negative, all ownerships and Max
starts, three discounts, all edge orders for m <= 4 and three seeded orders
otherwise. Larger seeded graphs have 4--6 vertices. Rewards are finite test
profiles, not an exhaustive enumeration of rational assignments. Evaluation
uses rational linear elimination and enumeration of complete Min responses,
not path/lasso evaluation. Centers are enumerated directly as simple cycles.
Identical trajectories and boundary lists are checked once and counted once;
priority selection is checked on every run. No Gaussian sampling is performed.
All decisions are exact; elapsed time is intentionally not printed so records
are reproducible. --mutate searches this same suite for each required witness.
"""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product, permutations
from math import prod
import random


class CheckFailure(RuntimeError):
    pass


def require(condition, message):
    if not condition:
        raise CheckFailure(message)


def sign(x):
    return (x > 0) - (x < 0)


def solve(a, b):
    """Gauss-Jordan elimination, including exact pivot checks."""
    a = [list(row) + [rhs] for row, rhs in zip(a, b)]
    n = len(a)
    for k in range(n):
        p = next((i for i in range(k, n) if a[i][k]), None)
        require(p is not None, 'singular discounted system')
        a[k], a[p] = a[p], a[k]
        d = a[k][k]
        a[k] = [x / d for x in a[k]]
        for i in range(n):
            if i != k and a[i][k]:
                d = a[i][k]
                a[i] = [x - d*y for x, y in zip(a[i], a[k])]
    return tuple(row[-1] for row in a)


class Game:
    def __init__(self, n, edges, rewards, gamma, stats, variant=None):
        self.n, self.edges, self.r, self.g = n, tuple(edges), tuple(rewards), gamma
        self.stats, self.variant = stats, variant
        self.out = tuple(tuple(e for e, (i, j) in enumerate(edges) if i == v)
                         for v in range(n))
        require(all(self.out), 'dead end')
        reach = [set([i]) | {j for a, j in edges if a == i} for i in range(n)]
        for k in range(n):
            for i in range(n):
                if k in reach[i]:
                    reach[i] |= reach[k]
        remaining = set(range(n))
        self.components = []
        while remaining:
            i = min(remaining)
            c = tuple(j for j in sorted(remaining) if j in reach[i] and i in reach[j])
            remaining.difference_update(c)
            d = tuple(sorted(set.union(*(reach[j] for j in c)) - set(c)))
            self.components.append((c, d))
        self.ps = {c: prod(len(self.out[i]) for i in c) for c, d in self.components}
        if variant == 'omit-exits':
            self.ps = {c: prod(sum(self.edges[e][1] in c for e in self.out[i])
                               for i in c) for c, d in self.components}
        self.H = n * max(self.ps.values())
        self.pair_cache, self.eval_cache = {}, {}
        self.trace_cache, self.boundary_cache, self.projection_cache = set(), {}, set()
        self.center_cache = {}
        self.optimal_cache = {}
        self.changed = {}

    def context(self):
        return f'n={self.n}, edges={self.edges}, rewards={self.r}, gamma={self.g}'

    def pairs(self, scope):
        return product(*(self.out[i] for i in scope))

    def pair_value(self, scope, pair, boundary=()):
        key = (scope, pair, boundary)
        if key in self.pair_cache:
            return self.pair_cache[key]
        index = {i: k for k, i in enumerate(scope)}
        w = dict(boundary)
        a = [[F(int(i == j)) for j in scope] for i in scope]
        b = []
        for k, e in enumerate(pair):
            j = self.edges[e][1]
            b.append((1-self.g)*self.r[e])
            if j in index:
                a[k][index[j]] -= self.g
            else:
                require(j in w, 'missing exit continuation')
                b[-1] += self.g*w[j]
        v = solve(a, b)
        ext = dict(zip(scope, v)) | w
        for i, e in zip(scope, pair):
            require(ext[i] == self.q(e, ext), 'stationary linear equation')
        self.pair_cache[key] = v
        self.stats['linear systems'] += 1
        return v

    def q(self, e, v):
        return (1-self.g)*self.r[e] + self.g*v[self.edges[e][1]]

    def evaluate(self, scope, owners, policy):
        key = (scope, tuple(owners[i] for i in scope), policy)
        if key in self.eval_cache:
            return self.eval_cache[key]
        free = tuple(i for i in scope if not owners[i])
        rows = []
        for choices in self.pairs(free):
            p = dict(policy) | dict(zip(free, choices))
            pair = tuple(p[i] for i in scope)
            rows.append((self.pair_value(scope, pair), pair))
        low = tuple(min(v[k] for v, p in rows) for k in range(len(scope)))
        witness = next((p for v, p in rows if v == low), None)
        require(witness is not None, 'no single Min response attains all-state minima')
        v = dict(zip(scope, low))
        for i in scope:
            if owners[i]:
                require(v[i] == self.q(dict(policy)[i], v), 'fixed Max equation')
            else:
                require(v[i] == min(self.q(e, v) for e in self.out[i]),
                        'Min Bellman equation')
        result = (tuple(sorted(v.items())), witness)
        self.eval_cache[key] = result
        self.stats['exact minimizing evaluations'] += 1
        return result

    def run(self, scope, owners, initial, order, mutate=True):
        policy = dict(initial)
        seen, states, switches = set(), [], []
        while True:
            key = tuple(sorted(policy.items()))
            require(key not in seen, 'repeated Max policy')
            seen.add(key)
            value, response = self.evaluate(scope, owners, key)
            v = dict(value)
            if states:
                prev = dict(states[-1][1])
                require(all(v[i] >= prev[i] for i in scope), 'nonmonotone value')
                require(v[self.edges[switches[-1]][0]] > prev[self.edges[switches[-1]][0]],
                        'switch lacks strict progress')
            states.append((key, value, response))
            improving = [e for e in order if owners[self.edges[e][0]]
                         and self.q(e, v) > v[self.edges[e][0]]]
            if not improving:
                for i in scope:
                    extreme = max if owners[i] else min
                    require(v[i] == extreme(self.q(e, v) for e in self.out[i]),
                            'terminal policies do not attain both extrema')
                return tuple(states), tuple(switches)
            chosen = improving[-1] if mutate and self.variant == 'last-improvement' else improving[0]
            require(chosen == improving[0],
                    f'first-improving-edge test: expected {improving[0]}, found {chosen}; '
                    f'policy={key}, order={order}')
            switches.append(chosen)
            policy[self.edges[chosen][0]] = chosen
            require(len(switches) < prod(len(self.out[i]) for i in scope if owners[i]),
                    'termination policy-count bound')

    def centers(self, excluded):
        if excluded in self.center_cache:
            return self.center_cache[excluded]
        centers = []
        # Minimum vertex fixes rotation, then every starting phase is listed.
        def visit(start, path, es):
            for e in self.out[path[-1]]:
                if e == excluded:
                    continue
                j = self.edges[e][1]
                if j == start:
                    cycle = es + [e]
                    for s in range(len(cycle)):
                        rotated = cycle[s:] + cycle[:s]
                        centers.append((1-self.g)*sum((self.g**k)*self.r[f]
                                                      for k, f in enumerate(rotated))
                                       / (1-self.g**len(cycle)))
                elif j > start and j not in path:
                    visit(start, path+[j], es+[e])
        for i in range(self.n):
            visit(i, [i], [])
        require(len(centers) <= self.H, 'cycle center count exceeds H')
        self.center_cache[excluded] = tuple(centers)
        self.stats['cycle center lists'] += 1
        self.stats['listed cycle centers'] += len(centers)
        return tuple(centers)

    def crossing(self, e, vectors):
        centers = self.centers(e)
        R = max([F(1)] + [abs(r) for f, r in enumerate(self.r) if f != e])
        radius = 2*self.n*(1-self.g)*R
        if self.variant == 'small-radius':
            radius = self.n*(1-self.g)*R/2
        merged = []
        for c in sorted(centers):
            lo, hi = c-radius, c+radius
            if merged and lo <= merged[-1][1]:
                merged[-1] = (merged[-1][0], max(hi, merged[-1][1]))
            else:
                merged.append((lo, hi))
        length = sum((hi-lo for lo, hi in merged), F(0))
        require(length <= 4*self.n*self.H*(1-self.g)*R, 'merged interval length')
        i, j = self.edges[e]
        indices, sequences = [], []
        for vertex in (i, j):
            xs = [v[vertex] for v in vectors]
            require(all(x <= y for x, y in zip(xs, xs[1:])), 'local coordinate monotonicity')
            ids = []
            for x in xs:
                require(any(abs(x-c) <= radius for c in centers),
                        f'center coverage test: edge={e}, coordinate={vertex}, value={x}, '
                        f'centers={centers}, radius={radius}')
                ids.append(next(k for k, (lo, hi) in enumerate(merged) if lo <= x <= hi))
            moves = sum(a != b for a, b in zip(ids, ids[1:]))
            require(moves <= self.H-1, 'coordinate inter-interval step bound')
            require(sum((y-x for x, y, a, b in zip(xs, xs[1:], ids, ids[1:])
                         if a == b), F(0)) <= length, 'coordinate telescoping bound')
            indices.append(ids)
            sequences.append(xs)
        thresholds = [(x-self.g*y)/(1-self.g) for x, y in zip(*sequences)]
        exceptional, variation, hits, changes = 0, F(0), 0, 0
        signs = [sign(self.r[e]-a) for a in thresholds]
        for v, s in zip(vectors, signs):
            require(sign(self.q(e, v)-v[i]) == s, 'threshold sign identity')
        for t, (a, b) in enumerate(zip(thresholds, thresholds[1:])):
            ex = any(ids[t] != ids[t+1] for ids in indices)
            exceptional += ex
            if not ex:
                variation += abs(b-a)
                # Closed interval is necessary for exact zero signs in rational tests.
                hits += min(a, b) <= self.r[e] <= max(a, b)
            changes += signs[t] != signs[t+1]
        require(exceptional <= 2*self.H, 'exceptional step bound')
        require(variation <= 8*self.n*self.H*R, 'ordinary threshold variation bound')
        require(changes <= exceptional + hits, 'sign changes not charged to crossing steps')
        self.stats['conditional tests'] += 1
        self.stats['exceptional steps'] += exceptional
        self.stats['ordinary steps'] += len(thresholds)-1-exceptional
        return changes, tuple(signs)

    def local_tables(self, c, d, boundary):
        key = (c, boundary)
        if key in self.boundary_cache:
            return self.boundary_cache[key]
        pairs = list(self.pairs(c))
        require(self.ps[c] == len(pairs),
                f'local pair count including exits: component={c}, '
                f'expected {len(pairs)}, found {self.ps[c]}')
        mc = sum(len(self.out[i]) for i in c)
        require(mc == sum(i in c for i, j in self.edges), 'm_C must count exits')
        K, tables = 0, [[] for w in boundary]
        for pair in pairs:
            vectors = []
            for w in boundary:
                local = self.pair_value(c, pair, w)
                vectors.append(dict(zip(c, local)) | dict(w))
            chosen = dict(zip(c, pair))
            for i in c:
                for e in self.out[i]:
                    if chosen[i] == e:
                        require(all(self.q(e, v) == v[i] for v in vectors), 'chosen edge test nonzero')
                        continue
                    changes, signs = self.crossing(e, vectors)
                    K += changes
                    for table, s in zip(tables, signs):
                        table.append(s)
        table_changes = sum(a != b for a, b in zip(tables, tables[1:]))
        require(table_changes <= K, 'sign table block count')
        self.stats['local pair tables'] += len(pairs)
        self.stats['sign table changes'] += table_changes
        self.boundary_cache[key] = (K, tuple(tuple(t) for t in tables))
        return self.boundary_cache[key]

    def check_run(self, owners, initial, order):
        scope = tuple(range(self.n))
        states, switches = self.run(scope, owners, initial, order)
        self.stats['runs'] += 1
        self.stats['switches'] += len(switches)
        if owners not in self.optimal_cache:
            max_vertices = tuple(i for i in scope if owners[i])
            values = []
            for choices in self.pairs(max_vertices):
                policy = tuple(zip(max_vertices, choices))
                values.append(dict(self.evaluate(scope, owners, policy)[0]))
            self.optimal_cache[owners] = tuple((i, max(v[i] for v in values)) for i in scope)
            self.stats['enumerated Max optimality checks'] += 1
        require(states[-1][1] == self.optimal_cache[owners], 'terminal value versus all Max policies')
        # Same trace implies the same evaluations, projections, boundary lists and
        # tables. Order-dependent first-improvement was already checked above.
        tracekey = (owners, states, switches)
        if tracekey in self.trace_cache:
            return
        self.trace_cache.add(tracekey)
        self.stats['distinct trajectories'] += 1
        for c, d in self.components:
            dswitches = tuple(e for e in switches if self.edges[e][0] in d)
            boundary = [tuple((i, dict(states[0][1])[i]) for i in d)]
            projected_policies = [tuple((i, e) for i, e in initial if i in d)]
            for k, e in enumerate(switches):
                if self.edges[e][0] in d:
                    boundary.append(tuple((i, dict(states[k+1][1])[i]) for i in d))
                    projected_policies.append(tuple((i, e) for i, e in states[k+1][0] if i in d))
            restricted_order = tuple(e for e in order if self.edges[e][0] in d)
            rs, re = self.run(d, owners, projected_policies[0], restricted_order, mutate=False)
            require(re == dswitches, 'downstream projection switch list')
            require(tuple(s[0] for s in rs) == tuple(projected_policies), 'downstream projection policies')
            require(tuple(s[1] for s in rs) == tuple(boundary), 'downstream projection values')
            require(all(all(dict(a)[i] <= dict(b)[i] for i in d)
                        for a, b in zip(boundary, boundary[1:])), 'boundary monotonicity')
            pk = (c, tuple(owners[i] for i in d), projected_policies[0], restricted_order)
            if pk not in self.projection_cache:
                self.projection_cache.add(pk)
                if c not in self.changed:
                    rewards = tuple(-r+F(e+2, 3) if self.edges[e][0] in c else r
                                    for e, r in enumerate(self.r))
                    self.changed[c] = Game(self.n, self.edges, rewards, self.g, self.stats)
                altered = self.changed[c]
                cs, ce = altered.run(scope, owners, initial, order, mutate=False)
                cb = [tuple((i, dict(cs[0][1])[i]) for i in d)]
                for k, e in enumerate(ce):
                    if self.edges[e][0] in d:
                        cb.append(tuple((i, dict(cs[k+1][1])[i]) for i in d))
                require(tuple(e for e in ce if self.edges[e][0] in d) == dswitches,
                        'reward perturbation changed downstream switches')
                require(tuple(cb) == tuple(boundary), 'reward perturbation changed boundary list')
                self.stats['reward independence replays'] += 1
            K, tables = self.local_tables(c, d, tuple(boundary))
            count = sum(self.edges[e][0] in c for e in switches)
            require(count <= self.ps[c]*(1+K), 'SCC block switch bound')
            # Check the stronger per-table-block count as well as the stated bound.
            block, counts = 0, Counter()
            for e in switches:
                if self.edges[e][0] in c:
                    counts[block] += 1
                if self.edges[e][0] in d:
                    block += 1
            merged_counts, group = Counter(), 0
            for k in range(len(boundary)):
                if k and tables[k] != tables[k-1]:
                    group += 1
                merged_counts[group] += counts[k]
            require(all(x <= self.ps[c] for x in merged_counts.values()), 'frozen-table block bound')
            self.stats['SCC block checks'] += 1


def instances():
    """Exhaust topology; two signed rational profiles. Randomness is seeded."""
    for masks in product(range(1, 8), repeat=3):
        edges = tuple((i, j) for i in range(3) for j in range(3) if masks[i] & (1 << j))
        base = tuple(F(((5*i+3*j+2*i*j) % 7)-3, 2) for i, j in edges)
        for polarity in (1, -1):
            yield 'exhaustive', 3, edges, tuple(polarity*r for r in base)
    rng = random.Random(1042601)
    for n in (4, 5, 6):
        for sample in range(12):
            # Mostly sparse graphs, including DAGs of SCCs, and some dense ones.
            edges = []
            for i in range(n):
                heads = list(range(n)) if sample % 3 else list(range(i, n))
                degree = rng.randint(1, min(3, len(heads)))
                edges.extend((i, j) for j in sorted(rng.sample(heads, degree)))
            rewards = tuple(F(rng.randint(-7, 7), rng.choice((2, 3, 5))) for e in edges)
            yield 'random', n, tuple(edges), rewards


def orders_for(m):
    if m <= 4:
        return tuple(permutations(range(m)))
    rng = random.Random(104000+m)
    orders = set()
    while len(orders) < 3:
        order = list(range(m))
        rng.shuffle(order)
        orders.add(tuple(order))
    return tuple(sorted(orders))


def suite(variant=None):
    stats = Counter()
    for kind, n, edges, rewards in instances():
        stats[kind+' reward instances'] += 1
        for gamma in (F(0), F(2, 5), F(9, 10)):
            game = Game(n, edges, rewards, gamma, stats, variant)
            stats['discounted games'] += 1
            orders = orders_for(len(edges))
            for owners in product((False, True), repeat=n):
                scope = tuple(i for i in range(n) if owners[i])
                for choices in game.pairs(scope):
                    initial = tuple(zip(scope, choices))
                    for order in orders:
                        try:
                            game.check_run(owners, initial, order)
                        except CheckFailure as exc:
                            raise CheckFailure(f'{exc}\n{game.context()}\nowners={owners}, '
                                               f'initial={initial}, order={order}') from exc
    return stats


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mutate', action='store_true')
    args = parser.parse_args()
    if args.mutate:
        for variant in ('small-radius', 'omit-exits', 'last-improvement'):
            try:
                suite(variant)
            except CheckFailure as exc:
                print(f'CAUGHT {variant}: {exc}', flush=True)
            else:
                raise CheckFailure(f'uncaught mutation: {variant}')
        print('All 3 mutations caught; deliberate nonzero exit.')
        return 1
    stats = suite()
    print('Independent exact deterministic verification: PASS')
    for key, count in sorted(stats.items()):
        print(f'{key}: {count}')
    print('Gaussian expectation: not tested or sampled; analytic density and moment bounds remain proof obligations.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
