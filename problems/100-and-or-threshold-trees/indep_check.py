"""Independent exact review checks; no imports from the submitted checker.

Truth tables over ALL leaf assignments determine stopping, pruning and DF
legality. Hard-distribution support is used only for costs, never correctness.
Run: py -3.12 tools/indep_check.py
"""
from fractions import Fraction
from functools import cache
from itertools import combinations, permutations, product
from math import prod

Q = Fraction


def require(condition, message):
    if not condition:
        raise AssertionError(message)


class LeafGame:
    """A node is a leaf number or (required_ones, children)."""

    def __init__(self, root):
        self.root = root
        self.nodes = []
        self.paths = {}
        self.below = {}

        def register(node, ancestors):
            self.nodes.append(node)
            if isinstance(node, int):
                require(node not in self.paths, 'repeated variable')
                self.paths[node] = ancestors
                mask = 1 << node
            else:
                threshold, children = node
                require(1 <= threshold <= len(children), 'invalid threshold')
                mask = 0
                for child in children:
                    mask |= register(child, ancestors + (node,))
            self.below[node] = mask
            return mask

        register(root, ())
        self.n = len(self.paths)
        require(set(self.paths) == set(range(self.n)), 'nonconsecutive labels')
        self.inputs = tuple(range(1 << self.n))
        self.universe = (1 << len(self.inputs)) - 1

        def evaluate(node, word):
            if isinstance(node, int):
                return (word >> node) & 1
            threshold, children = node
            return int(sum(evaluate(child, word) for child in children) >= threshold)

        self.truth = {
            node: sum(1 << word for word in self.inputs if evaluate(node, word))
            for node in self.nodes
        }
        self.internal = tuple(node for node in self.nodes if not isinstance(node, int))

    @cache
    def completions(self, queried, ones):
        if queried == 0:
            return self.universe
        bit = queried & -queried
        leaf = bit.bit_length() - 1
        previous = self.completions(queried ^ bit, ones & ~bit)
        allowed = self.truth[leaf] if ones & bit else self.universe ^ self.truth[leaf]
        return previous & allowed

    def forced(self, node, possible):
        return not (possible & self.truth[node]) or not (possible & (self.universe ^ self.truth[node]))

    @cache
    def choices(self, queried, ones):
        possible = self.completions(queried, ones)
        if self.forced(self.root, possible):
            return (), ()
        live = tuple(i for i in range(self.n) if not queried & (1 << i)
                     and not any(self.forced(node, possible) for node in self.paths[i]))
        active = tuple(node for node in self.internal
                       if queried & self.below[node] and not self.forced(node, possible)
                       and any((1 << i) & self.below[node] for i in live))
        depth_first = tuple(i for i in live
                            if all(self.below[node] & (1 << i) for node in active))
        require(depth_first, 'unresolved state has no DF continuation')
        return live, depth_first

    def trace(self, word, chooser):
        queried = ones = 0
        while True:
            live, df = self.choices(queried, ones)
            if not live:
                possible = self.completions(queried, ones)
                require(self.forced(self.root, possible), 'incorrect early stop')
                require(bool(possible & self.truth[self.root]) == bool((1 << word) & self.truth[self.root]),
                        'wrong root value')
                return queried.bit_count()
            leaf = chooser(queried, ones, live)
            if leaf not in df:
                raise ValueError('not depth-first')
            queried |= 1 << leaf
            ones |= word & (1 << leaf)

    def order_costs(self, order):
        return tuple(self.trace(word, lambda _q, _o, live: next(i for i in order if i in live))
                     for word in self.inputs)

    def best_response(self, law):
        """Minimize over all DF query choices, not merely child permutations."""
        require(sum(law.values()) == 1 and all(p > 0 for p in law.values()), 'bad input law')

        @cache
        def mass(possible):
            return sum((p for word, p in law.items() if possible & (1 << word)), Q(0))

        @cache
        def solve(queried, ones):
            possible = self.completions(queried, ones)
            weight = mass(possible)
            if weight == 0 or self.forced(self.root, possible):
                return Q(0)
            alternatives = []
            for leaf in self.choices(queried, ones)[1]:
                bit = 1 << leaf
                alternatives.append(solve(queried | bit, ones) + solve(queried | bit, ones | bit))
            return weight + min(alternatives)

        return solve(0, 0)


def pack(bits):
    return sum(b << i for i, b in enumerate(bits))


def average(costs, law):
    return sum((p * costs[word] for word, p in law.items()), Q(0))


def threshold_check():
    game = LeafGame((2, (0, 1, (2, (2, 3)))))
    df_law = {pack(bits): Q(1, 2) for bits in ((0, 1, 1, 1), (1, 0, 1, 1))}
    dir_law = {pack((0, 0, 1, 1)): Q(1, 5),
               pack((0, 1, 1, 1)): Q(2, 5), pack((1, 0, 1, 1)): Q(2, 5)}
    require(game.best_response(df_law) == Q(7, 2), 'DF dual bound failed')
    accepted = []
    rejected = 0
    for order in permutations(range(4)):
        try:
            costs = game.order_costs(order)
        except ValueError:
            rejected += 1
            continue
        accepted.append(order)
        require(average(costs, dir_law) == Q(18, 5), 'directional dual bound failed')
        require(abs(order.index(2) - order.index(3)) == 1, 'legal interleaved AND')
    require(len(accepted) == rejected == 12, 'unexpected fixed-order classification')
    df_upper = [Q(0) for _ in game.inputs]
    dir_upper = [Q(0) for _ in game.inputs]
    # Enumerate the independently sampled seed choices, then query actual leaves.
    for singleton in (0, 1):
        for inside in ((2, 3), (3, 2)):
            def choose(queried, ones, live):
                if not queried:
                    return singleton
                if ones & (1 << singleton):
                    priority = (singleton,) + inside + (1 - singleton,)
                else:
                    priority = (singleton, 1 - singleton) + inside
                return next(i for i in priority if i in live)

            a = game.order_costs((0, 1) + inside)
            b = game.order_costs((singleton,) + inside + (1 - singleton,))
            for word in game.inputs:
                df_upper[word] += Q(1, 4) * game.trace(word, choose)
                dir_upper[word] += Q(1, 20) * a[word] + Q(1, 5) * b[word]
    require(max(df_upper) == Q(7, 2), 'DF upper bound failed')
    require(max(dir_upper) == Q(18, 5), 'directional upper bound failed')
    for word in game.inputs:
        x, y, u, v = ((word >> i) & 1 for i in range(4))
        require(bool(game.truth[game.root] & (1 << word)) == (x + y + (u & v) >= 2), 'wrong object')
        if u & v:
            require(df_upper[word] == (Q(2), Q(7, 2), Q(3))[x + y], 'DF stated case cost')
            require(dir_upper[word] == (Q(18, 5), Q(18, 5), Q(14, 5))[x + y], 'directional stated case cost')
        else:
            require(max(df_upper[word], dir_upper[word]) <= Q(7, 2), 'zero AND case')
    require(max(dir_upper) - max(df_upper) == Q(1, 10), 'wrong separation')
    print('Threshold counterexample: all 16 inputs; all 24 leaf orders (12 legal, 12 illegal).')
    print('  Exact primal/dual certificates: R_DF = 7/2, R_dir = 18/5, gap = 1/10.')


def symmetric(costs, degree):
    return sum((prod(group) for group in combinations(costs, degree)), Q(0))


@cache
def box_strategy(costs, marks):
    """Use elementary symmetric weights, not the submitted savings recursion.

    q(last=i) = e_k(costs except i) / ((n-k)*e_k(costs)).
    The resulting permutations are checked against the proof's recurrence below.
    """
    n = len(costs)
    if n == marks:
        return {tuple(range(n)): Q(1)}
    orders = {}
    for last in range(n):
        remaining = tuple(i for i in range(n) if i != last)
        residual = tuple(costs[i] for i in remaining)
        probability = symmetric(residual, marks) / ((n - marks) * symmetric(costs, marks))
        for prefix, p in box_strategy(residual, marks).items():
            orders[tuple(remaining[i] for i in prefix) + (last,)] = probability * p
    require(sum(orders.values()) == 1, 'unnormalized equalizer')
    return orders


def box_law(costs, marks):
    denominator = symmetric(costs, marks)
    return {sum(1 << i for i in group): prod(costs[i] for i in group) / denominator
            for group in combinations(range(len(costs)), marks)}


def through_last(order, marked, costs):
    total = Q(0)
    for i in order:
        total += costs[i]
        marked &= ~(1 << i)
        if marked == 0:
            return total
    raise AssertionError('mark missing')


def box_checks():
    instances = 0
    for n in range(1, 7):
        profiles = ((Q(1),) * n, (Q(1), Q(4), Q(2), Q(3), Q(8, 3), Q(7))[:n],
                    tuple(Q(i + 2, i + 1) for i in range(n)))
        for costs in profiles:
            for k in range(1, n + 1):
                instances += 1
                expected = sum(costs) - symmetric(costs, k + 1) / symmetric(costs, k)
                law = box_law(costs, k)
                orders = box_strategy(costs, k)
                # Check the actual last-box probabilities specified in PROOF.md.
                if n > k:
                    raw = []
                    for i in range(n):
                        residual = costs[:i] + costs[i + 1:]
                        saving = symmetric(residual, k + 1) / symmetric(residual, k)
                        raw.append(1 / (costs[i] + saving))
                    for i in range(n):
                        actual = sum(p for order, p in orders.items() if order[-1] == i)
                        require(actual == raw[i] / sum(raw), 'last-box recurrence mismatch')
                for marked in law:
                    require(sum(p * through_last(order, marked, costs) for order, p in orders.items()) == expected,
                            'equalizer does not equalize')
                for order in permutations(range(n)):
                    require(sum(p * through_last(order, marked, costs) for marked, p in law.items()) == expected,
                            'product law fixed-order cost differs')

                # Compute BOTH extremes over every adaptive inspection rule.
                @cache
                def extremes(seen, positive):
                    compatible = {s: p for s, p in law.items() if s & seen == positive}
                    weight = sum(compatible.values(), Q(0))
                    if not weight or positive.bit_count() == k:
                        return Q(0), Q(0)
                    low, high = [], []
                    for i in range(n):
                        bit = 1 << i
                        if seen & bit:
                            continue
                        a = extremes(seen | bit, positive)
                        b = extremes(seen | bit, positive | bit)
                        low.append(weight * costs[i] + a[0] + b[0])
                        high.append(weight * costs[i] + a[1] + b[1])
                    return min(low), max(high)

                require(extremes(0, 0) == (expected, expected), 'adaptive indifference fails')
    print(f'Boxes: {instances} instances, n=1..6, every k, three integer/rational weight profiles;')
    print('  all marked sets, all permutations, and minimum/maximum over all adaptive rules agree.')


def merge_disjoint(distributions):
    result = {0: Q(1)}
    for law in distributions:
        next_result = {}
        for left, p in result.items():
            for right, q in law.items():
                word = left | right
                next_result[word] = next_result.get(word, Q(0)) + p * q
        result = next_result
    return result


def majority_certificates(node):
    if isinstance(node, int):
        return Q(1), {(node,): Q(1)}, ({0: Q(1)}, {1 << node: Q(1)})
    k, children = node
    require(len(children) == 2 * k - 1, 'non-odd-majority node')
    data = tuple(majority_certificates(child) for child in children)
    costs = tuple(entry[0] for entry in data)
    value = sum(costs) - symmetric(costs, k + 1) / symmetric(costs, k)
    orders = {}
    for outer, probability in box_strategy(costs, k).items():
        for selections in product(*(tuple(entry[1].items()) for entry in data)):
            order = tuple(leaf for child in outer for leaf in selections[child][0])
            p = probability * prod(selection[1] for selection in selections)
            orders[order] = orders.get(order, Q(0)) + p
    hard = []
    for bit in (0, 1):
        law = {}
        for marked, p in box_law(costs, k).items():
            inner = [data[i][2][bit if marked & (1 << i) else 1 - bit] for i in range(len(children))]
            for word, q in merge_disjoint(inner).items():
                law[word] = law.get(word, Q(0)) + p * q
        hard.append(law)
    return value, orders, tuple(hard)


def majority_checks():
    cases = (
        ('leaf', 0),
        ('Maj3', (2, (0, 1, 2))),
        ('Maj5', (3, (0, 1, 2, 3, 4))),
        ('unbalanced 5-leaf Maj3', (2, (0, 1, (2, (2, 3, 4))))),
        ('7-leaf nested Maj3', (2, (0, 1, (2, (2, 3, (2, (4, 5, 6))))))),
        ('7-leaf branching Maj3', (2, (0, (2, (1, 2, 3)), (2, (4, 5, 6))))),
        ('Maj5 with a Maj3 child', (3, (0, 1, 2, 3, (2, (4, 5, 6))))),
    )
    for name, tree in cases:
        game = LeafGame(tree)
        value, orders, hard = majority_certificates(tree)
        require(sum(orders.values()) == 1, 'unnormalized tree strategy')
        upper = [Q(0) for _ in game.inputs]
        for order, p in orders.items():
            for word, cost in enumerate(game.order_costs(order)):
                upper[word] += p * cost
        for bit in (0, 1):
            require(sum(hard[bit].values()) == 1, 'unnormalized tree hard law')
            require(all(bool(game.truth[tree] & (1 << word)) == bool(bit) for word in hard[bit]),
                    'hard law has wrong output')
            worst = max(upper[word] for word in game.inputs
                        if bool(game.truth[tree] & (1 << word)) == bool(bit))
            require(worst == value, 'conditional upper certificate is not tight')
            require(game.best_response(hard[bit]) == value, 'inductive DF lower bound fails')
        print(f'Majority: {name}: {len(game.inputs)} inputs, {len(orders)} orders, both values = {value}.')
    print('Finite tests support, but do not replace, the general mathematical induction.')


def main():
    threshold_check()
    box_checks()
    majority_checks()
    print('PASS: every independent exact check passed (standard library; no floating point).')


if __name__ == '__main__':
    main()
