"""Independent, exact review of PROOF.md. No imports from the submitted checkers.

Rows are bit vectors over F_2, CNOT(c,t) means row[t] ^= row[c].
The only external dependency is python-sat. No persistent artifacts are written.
"""
from collections import defaultdict, deque
from functools import cache
from itertools import combinations, product
from time import monotonic
from pathlib import Path
import tempfile
from pysat.solvers import Glucose4, Minisat22


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def span_add(space, vector):
    return frozenset(space | {v ^ vector for v in space})


def tensor(z, x):
    return sum(((z >> r) & 1) * ((x >> c) & 1) << (2*r+c)
               for r in range(2) for c in range(2))


ZERO = (frozenset({0}), frozenset({0}), 0)


def append_color(summary, color):
    x, z = color
    u, v, q = summary
    return span_add(u, x), span_add(v, z), q ^ tensor(z, x)


class SummaryMachine:
    def __init__(self):
        self.summaries = [ZERO]
        self.ids = {ZERO: 0}
        colors = list(product(range(4), repeat=2))
        for s in self.summaries:
            for color in colors:
                t = append_color(s, color)
                if t not in self.ids:
                    self.ids[t] = len(self.summaries)
                    self.summaries.append(t)
        # Invert adjoining a slot. Dimension is deliberately not fixed.
        splits = [[] for _ in self.summaries]
        for residual in self.summaries:
            for x, z in colors:
                splits[self.ids[append_color(residual, (x, z))]].append(
                    (residual, x, z))
        self.moves = {}
        for role in ('control', 'target'):
            for label in range(32):
                sent_x, sent_z = label & 3, (label >> 2) & 3
                table = []
                for decompositions in splits:
                    successors = set()
                    for residual, x, z in decompositions:
                        if role == 'control' and x == sent_x:
                            successors.add(self.ids[append_color(residual, (x, z ^ sent_z))])
                        if role == 'target' and z == sent_z:
                            successors.add(self.ids[append_color(residual, (x ^ sent_x, z))])
                    table.append(tuple(sorted(successors)))
                self.moves[role, label] = table
        self.left_start = self.ids[append_color(ZERO, (1, 1))]
        self.right_start = self.ids[append_color(ZERO, (2, 2))]
        # Explicitly verify the reversibility relied upon by both half searches.
        for table in self.moves.values():
            for a, targets in enumerate(table):
                require(all(a in table[b] for b in targets), 'nonreversible summary move')
        print('Summary closure:', len(self.summaries), 'states', flush=True)

    def move(self, state, label, side):
        # side=left/right refers to which side of this cut the block occupies.
        source_side = 'right' if label & 16 else 'left'
        role = 'control' if side == source_side else 'target'
        return self.moves[role, label][state]

    @cache
    def pair_steps(self, a, b):
        return tuple((label, aa, bb) for label in range(32)
                     for aa in self.move(a, label, 'left')
                     for bb in self.move(b, label, 'right'))

    def pair_paths(self, start, steps):
        frontier = {(*start, ())}
        for _ in range(steps):
            frontier = {(aa, bb, word + (label,))
                        for a, b, word in frontier
                        for label, aa, bb in self.pair_steps(a, b)}
        buckets = defaultdict(set)
        for a, b, word in frontier:
            buckets[a, b].add(word)
        return buckets

    @cache
    def words(self, length):
        a, b = self.left_start, self.right_start
        forward = self.pair_paths((a, b), length // 2)
        backward = self.pair_paths((b, a), length - length // 2)
        return frozenset(u + v[::-1] for state in forward.keys() & backward.keys()
                         for u in forward[state] for v in backward[state])


class PrefixTree:
    def __init__(self, words):
        self.children = [{}]
        self.masks = [0]
        self.routes = []
        for index, word in enumerate(words):
            node = 0
            route = [0]
            self.masks[0] |= 1 << index
            for letter in word:
                if letter not in self.children[node]:
                    self.children[node][letter] = len(self.children)
                    self.children.append({})
                    self.masks.append(0)
                node = self.children[node][letter]
                self.masks[node] |= 1 << index
                route.append(node)
            self.routes.append(route)


class Compatibility:
    def __init__(self, machine):
        self.machine = machine

    def half(self, left, right, steps):
        lt, rt = PrefixTree(left), PrefixTree(right)
        states = {(0, 0, 0)}  # left prefix node, right prefix node, summary
        for _ in range(steps):
            following = set()
            for a, b, summary in states:
                for label, child in lt.children[a].items():
                    for target in self.machine.move(summary, label, 'right'):
                        following.add((child, b, target))
                for label, child in rt.children[b].items():
                    for target in self.machine.move(summary, label, 'left'):
                        following.add((a, child, target))
            states = following
        result = defaultdict(dict)
        for a, b, summary in states:
            result[b][summary] = result[b].get(summary, 0) | lt.masks[a]
        return rt.routes, result

    @cache
    def image(self, left, right):
        if not left or not right:
            return frozenset()
        left, right = sorted(left), sorted(right)
        total = len(left[0]) + len(right[0])
        froutes, forward = self.half(left, right, total // 2)
        broutes, backward = self.half([w[::-1] for w in left],
                                      [w[::-1] for w in right], total-total//2)
        accepted = set()
        for index, word in enumerate(right):
            for split in range(len(word)+1):
                f = forward.get(froutes[index][split], {})
                b = backward.get(broutes[index][len(word)-split], {})
                if any(mask & b.get(state, 0) for state, mask in f.items()):
                    accepted.add(word)
                    break
        return frozenset(accepted)

    def direct(self, left, right):
        # Slow independent DP, used to test the batched half/interleaving join.
        reachable = {(0, 0): {0}}
        for i in range(len(left)+1):
            for j in range(len(right)+1):
                for state in tuple(reachable.get((i, j), ())):
                    if i < len(left):
                        reachable.setdefault((i+1, j), set()).update(
                            self.machine.move(state, left[i], 'right'))
                    if j < len(right):
                        reachable.setdefault((i, j+1), set()).update(
                            self.machine.move(state, right[j], 'left'))
        return 0 in reachable.get((len(left), len(right)), ())


def reflect(words):
    return frozenset(tuple(letter ^ 16 for letter in word) for word in words)


def enumerate_patterns(machine, compat):
    counts = [len(machine.words(k)) for k in range(6)]
    require(counts == [0, 0, 0, 2, 80, 2548], ('single-cut counts', counts))
    print('Single-cut word counts k=0..5:', counts, flush=True)
    # Exhaustive comparison with direct interleaving for all short word pairs.
    for ka, kb in ((3, 3), (3, 4), (4, 3), (3, 5), (5, 3)):
        for left in sorted(machine.words(ka)):
            wanted = frozenset(r for r in machine.words(kb) if compat.direct(left, r))
            require(compat.image(frozenset({left}), machine.words(kb)) == wanted,
                    'interleaving half-join mismatch')
    found = {}

    def visit(pattern, last, deficit):
        if deficit >= 5:
            sets = [machine.words(k) for k in pattern]
            for i in range(1, len(sets)):
                sets[i] = compat.image(sets[i-1], sets[i])
            for i in range(len(sets)-2, -1, -1):
                sets[i] = reflect(compat.image(reflect(sets[i+1]), reflect(sets[i])))
            found[pattern] = sets
            print('Surviving pattern', pattern, list(map(len, sets)), flush=True)
            return
        for k in range(6):  # also includes the zero-, one-, two-crossing cases
            candidate = machine.words(k) if not pattern else compat.image(last, machine.words(k))
            if candidate:
                visit(pattern + (k,), candidate, deficit + 6-k)

    visit((), None, 0)
    expected = {(5, 3, 5): [2, 2, 2], (4, 5, 5, 5): [2, 8, 8, 2],
                (5, 4, 5, 5): [2, 10, 20, 2], (5, 5, 4, 5): [2, 20, 10, 2],
                (5, 5, 5, 4): [2, 8, 8, 2], (5, 5, 5, 5, 5): [14, 84, 60, 84, 14]}
    require({p: list(map(len, s)) for p, s in found.items()} == expected,
            'pattern/count table differs')
    return found


class Formula:
    """Small truth-table CNF compiler. Literal 1 is the fixed true constant."""
    def __init__(self):
        self.n = 1
        self.clauses = [[1]]
        self.gates = {}

    def variable(self):
        self.n += 1
        return self.n

    def add(self, literals):
        literals = set(literals)
        if 1 in literals or any(-v in literals for v in literals):
            return
        self.clauses.append(sorted(literals - {-1}))

    def gate(self, operation, a, b):
        # Evaluate constants and repeated inputs first; remaining gates are
        # generated from their truth tables rather than handwritten clauses.
        if operation == 'and':
            if -1 in (a, b) or a == -b:
                return -1
            if a == 1 or a == b:
                return b
            if b == 1:
                return a
        else:
            if a == b:
                return -1
            if a == -b:
                return 1
            if abs(a) == 1:
                return b if a == -1 else -b
            if abs(b) == 1:
                return a if b == -1 else -a
        a, b = sorted((a, b))
        key = (operation, a, b)
        if key in self.gates:
            return self.gates[key]
        out = self.variable()
        for av, bv in product((False, True), repeat=2):
            value = (av and bv) if operation == 'and' else (av != bv)
            self.add([(-a if av else a), (-b if bv else b), out if value else -out])
        self.gates[key] = out
        return out

    def parity(self, literals):
        # Cancel identical/complementary literals in F_2 before building gates.
        pending = set()
        sign = False
        for literal in literals:
            if literal < 0:
                sign = not sign
                literal = -literal
            if literal == 1:
                sign = not sign
            elif literal in pending:
                pending.remove(literal)
            else:
                pending.add(literal)
        result = 1 if sign else -1
        for literal in sorted(pending):
            result = self.gate('xor', result, literal)
        return result

    def zero_if(self, value, conditions):
        self.add([-c for c in conditions] + [-value])


def transfer_formula(word_sets):
    f = Formula()
    event_cut, fields = [], []
    for h, words in enumerate(word_sets):
        words = sorted(words)
        require(bool(words), 'empty word domain')
        selectors = [f.variable() for _ in words]
        f.add(selectors)
        # Exactly one word; this loses no actual circuit witness.
        for a, b in combinations(selectors, 2):
            f.add([-a, -b])
        for position in range(len(words[0])):
            event_cut.append(h)
            event_fields = []
            for bit in range(5):
                values = [(word[position] >> bit) & 1 for word in words]
                literal = (1 if values[0] else -1) if len(set(values)) == 1 else f.variable()
                for tag, value in zip(selectors, values):
                    f.add([-tag, literal if value else -literal])
                event_fields.append(literal)
            fields.append(event_fields)
    size, q = len(fields), len(word_sets)
    before = {}
    for i, j in combinations(range(size), 2):
        literal = 1 if event_cut[i] == event_cut[j] else f.variable()
        before[i, j], before[j, i] = literal, -literal
    for i, j, k in combinations(range(size), 3):
        # A tournament is a total order iff it has no directed triangle.
        f.add([-before[i, j], -before[j, k], -before[k, i]])
        f.add([before[i, j], before[j, k], before[k, i]])

    def member(i, block, target=False):
        cut, reverse = event_cut[i], fields[i][4]
        if block not in (cut, cut+1):
            return -1
        # Rightward event: source=cut, target=cut+1.
        return reverse if (block == cut) == target else -reverse

    a = [[-1]*size for _ in range(size)]
    b = [[-1]*size for _ in range(size)]
    c = [[-1]*size for _ in range(size)]
    for i in range(size):
        for j in range(size):
            if i == j or abs(event_cut[i]-event_cut[j]) > 1:
                continue
            raw = f.variable()
            a[i][j] = raw
            # Every possible source block of i must be the target block of j
            # when this pairing is nonzero.
            for block in (event_cut[i], event_cut[i]+1):
                f.add([-raw, -member(i, block), member(j, block, True)])
            b[i][j] = f.gate('and', raw, before[j, i])
            c[i][j] = f.gate('and', raw, before[i, j])

    def inner(coefficients, values):
        return f.parity(f.gate('and', x, y) for x, y in zip(coefficients, values))

    for dual, endpoint, final in product((False, True), (0, 1), (False, True)):
        bit = 2*dual + endpoint
        values = [row[bit] for row in fields]
        block = q if endpoint != final else 0
        for i in range(size):
            if dual:
                matrix = b if final else c
                coefficients = [matrix[k][i] for k in range(size)]
            else:
                matrix = c if final else b
                coefficients = matrix[i]
            error = f.parity([values[i], inner(coefficients, values)])
            f.zero_if(error, [-member(i, block, dual)])
    for j in range(size):
        messages = [f.variable() for _ in range(size)]
        for i in range(size):
            error = f.parity([messages[i], a[i][j], inner(b[i], messages)])
            f.zero_if(error, [])
            output = f.parity([messages[i], inner(c[i], messages)])
            for source in (event_cut[i], event_cut[i]+1):
                for input_block in (event_cut[j], event_cut[j]+1):
                    if source != input_block and {source, input_block} != {0, q}:
                        f.zero_if(output, [member(i, source), member(j, input_block, True)])
    return f


def certified_unsat(formula):
    # Glucose emits a DRUP proof. A different solver is used ONLY for unit
    # propagation of each proposed clause's negation; no SAT search is used
    # to certify the refutation. Retain deletions, which is sound for RUP.
    # PySAT uses a transient proof file internally; keep even that file inside
    # the working folder. It is closed/deleted by the solver, not an artifact.
    tempfile.tempdir = str(Path(__file__).resolve().parent)
    with Glucose4(bootstrap_with=formula.clauses, with_proof=True) as solver:
        require(solver.solve() is False, 'matrix relaxation is satisfiable')
        proof = solver.get_proof()
    additions = 0
    with Minisat22(bootstrap_with=formula.clauses) as units:
        if not units.propagate()[0]:
            return additions
        for line in proof:
            if line.startswith('d'):
                continue
            numbers = list(map(int, line.split()))
            require(numbers and numbers[-1] == 0 and 0 not in numbers[:-1], 'bad DRUP syntax')
            clause = numbers[:-1]
            require(not units.propagate(assumptions=[-v for v in clause])[0],
                    'proof addition is not reverse unit propagation')
            additions += 1
            units.add_clause(clause)
            if not clause or not units.propagate()[0]:
                return additions
    raise AssertionError('proof ended without a certified contradiction')


def construction(distance):
    gates = [(0, 1), (1, 0), (1, 2), (0, 1), (2, 1), (1, 0), (1, 2), (0, 1)]
    for _ in range(2, distance):
        edge_swap = [(0, 1), (1, 0), (0, 1)]
        gates = edge_swap + [(c+1, t+1) for c, t in gates] + edge_swap
    return gates


def simulate(n, gates):
    rows = [1 << i for i in range(n)]
    for c, t in gates:
        require(0 <= c < n and 0 <= t < n and c != t, 'bad CNOT')
        rows[t] ^= rows[c]
    return tuple(rows)


def circuit_labels(n, gates, cuts):
    colors = [(1, 1)] + [(0, 0)]*(n-2) + [(2, 2)]
    words = {cut: [] for cut in cuts}
    for control, target in gates:
        x, z = colors[control][0], colors[target][1]
        low = min(control, target)
        if low in words:
            words[low].append(x + 4*z + 16*(control > target))
        colors[control] = (colors[control][0], colors[control][1] ^ z)
        colors[target] = (colors[target][0] ^ x, colors[target][1])
    return [tuple(words[cut]) for cut in cuts]


def positive_controls(machine, compat):
    for distance in range(2, 33):
        gates = construction(distance)
        expected = list(1 << i for i in range(distance+1))
        expected[0], expected[-1] = expected[-1], expected[0]
        require(all(abs(c-t) == 1 for c, t in gates), 'nonlocal construction')
        require(len(gates) == 6*distance-4, 'wrong construction length')
        require(simulate(distance+1, gates) == tuple(expected), 'wrong construction matrix')
    # Full-coordinate SAT positive controls, including internal gates in merged
    # blocks. Force the actual words, not merely their lengths.
    for distance, cuts in ((2, (0, 1)), (3, (0, 1, 2)), (5, (0, 2, 4))):
        words = circuit_labels(distance+1, construction(distance), cuts)
        if max(map(len, words)) <= 5:
            for word in words:
                require(word in machine.words(len(word)), 'summary filter rejected legal circuit')
        for left, right in zip(words, words[1:]):
            require(compat.direct(left, right), 'middle filter rejected legal circuit')
        formula = transfer_formula([{word} for word in words])
        with Minisat22(bootstrap_with=formula.clauses) as solver:
            require(solver.solve(), 'matrix encoding rejected legal circuit')
    print('Constructions d=2..32 and unmerged/merged-block positive controls: PASS', flush=True)


def small_graphs():
    # From the paper's model alone: BFS of full GL(n,2) matrices on EVERY
    # connected labelled undirected graph through four vertices.
    graphs = targets = 0
    for n in range(2, 5):
        pairs = list(combinations(range(n), 2))
        for mask in range(1 << len(pairs)):
            edges = [e for i, e in enumerate(pairs) if (mask >> i) & 1]
            distances = [[n]*n for _ in range(n)]
            for i in range(n):
                distances[i][i] = 0
            for a, b in edges:
                distances[a][b] = distances[b][a] = 1
            for k, i, j in product(range(n), repeat=3):
                distances[i][j] = min(distances[i][j], distances[i][k]+distances[k][j])
            if any(d == n for d in distances[0]):
                continue
            graphs += 1
            start = sum(1 << (i*n+i) for i in range(n))
            wanted = {}
            for a, b in pairs:
                rows = [1 << i for i in range(n)]
                rows[a], rows[b] = rows[b], rows[a]
                wanted[sum(row << (i*n) for i, row in enumerate(rows))] = (a, b)
            queue, seen = deque([(start, 0)]), {start}
            row_mask = (1 << n)-1
            while wanted:
                state, depth = queue.popleft()
                if state in wanted:
                    a, b = wanted.pop(state)
                    d = distances[a][b]
                    require(depth == (3 if d == 1 else 6*d-4), ('small graph counterexample', n, edges, a, b, depth))
                    targets += 1
                for a, b in edges:
                    for control, target in ((a, b), (b, a)):
                        new = state ^ (((state >> (control*n)) & row_mask) << (target*n))
                        if new not in seen:
                            seen.add(new)
                            queue.append((new, depth+1))
    print('Full-matrix brute force:', graphs, 'connected labelled graphs,', targets,
          'transposition optima (n<=4): PASS', flush=True)


def path_regressions():
    # Recompute the ancillary full-matrix no-shorter-word claims directly.
    for distance in (2, 3, 4):
        n = distance+1
        mask = (1 << n)-1
        gates = [(c, t) for h in range(distance) for c, t in ((h, h+1), (h+1, h))]
        identity = sum(1 << (h*n+h) for h in range(n))
        rows = list(1 << h for h in range(n))
        rows[0], rows[-1] = rows[-1], rows[0]
        goal = sum(row << (h*n) for h, row in enumerate(rows))

        def ball(start, radius):
            reached = {start}
            frontier = {start}
            for _ in range(radius):
                following = set()
                for state in frontier:
                    for c, t in gates:
                        successor = state ^ (((state >> (n*c)) & mask) << (n*t))
                        if successor not in reached:
                            following.add(successor)
                reached.update(following)
                frontier = following
            return reached

        radius = 3*distance-3
        left = ball(identity, radius)
        require(left.isdisjoint(ball(goal, radius+1)), 'short full-matrix path word')
        print('Independent path-matrix balls d=', distance, ': no word of length <=',
              6*distance-5, sep='', flush=True)

    # Six-wire projection in per-wire nibbles (not the submitted bit-plane
    # representation). Include both primal and inverse-transpose columns.
    n = 6
    gates = [(c, t) for h in range(5) for c, t in ((h, h+1), (h+1, h))]
    initial = 5 | (10 << 20)
    final = 10 | (5 << 20)

    def projected_move(state, c, t):
        x = (state >> (4*c)) & 3
        z = (state >> (4*t)) & 12
        return state ^ (x << (4*t)) ^ (z << (4*c))

    depths = {final: 0}
    frontier = [final]
    for depth in range(1, 26):
        following = []
        for state in frontier:
            for c, t in gates:
                successor = projected_move(state, c, t)
                if successor not in depths:
                    depths[successor] = depth
                    following.append(successor)
        frontier = following
    require(depths.get(initial) == 25, 'six-wire projected distance is not 25')
    identity = sum(1 << (h*n+h) for h in range(n))
    rows = list(1 << h for h in range(n))
    rows[0], rows[-1] = rows[-1], rows[0]
    target = sum(row << (h*n) for h, row in enumerate(rows))
    pending = [(identity, initial, 25)]
    seen = set()
    while pending:
        matrix, projection, budget = pending.pop()
        key = (matrix, budget)
        if key in seen:
            continue
        seen.add(key)
        require(matrix != target, 'six-wire path counterexample of length <=25')
        if budget == 0:
            continue
        for c, t in gates:
            successor = projected_move(projection, c, t)
            if depths.get(successor, 26) <= budget-1:
                new_matrix = matrix ^ (((matrix >> (n*c)) & 63) << (n*t))
                pending.append((new_matrix, successor, budget-1))
    print('Six-wire projected distance: 25;', len(depths), 'projected states;',
          len(seen), 'full-matrix/budget states; no <=25-gate circuit: PASS', flush=True)


def old_projection_regressions():
    # The earlier d=2..4 regressions are redundant for the new theorem, but
    # independently reproduce them too. A state is a histogram, NOT a list of
    # slots: one four-bit multiplicity digit for each (layer, four-bit color).
    # In balls of radius <=9 there are <=11 occupied slots, so no digit can
    # overflow. Interior zero slots are an implicit unlimited reservoir.
    for d, expected_size, expected_edges in ((2, 117, 0), (3, 11069, 12), (4, 786050, 144)):
        units = [1 << (4*i) for i in range(16*(d+1))]

        def entries(state):
            result = []
            while state:
                digit = (state & -state).bit_length()-1
                digit //= 4
                count = (state >> (4*digit)) & 15
                result.append((digit // 16, digit % 16, count, digit))
                state &= ~(15 << (4*digit))
            return result

        def moves(state):
            slots = entries(state) + [(h, 0, 1, 16*h) for h in range(1, d)]
            for h, a, acount, ai in slots:
                for k, b, _, bi in slots:
                    if abs(h-k) > 1 or (ai == bi and acount < 2):
                        continue
                    new_a = a ^ (b & 12)
                    new_b = b ^ (a & 3)
                    if new_a == a and new_b == b:
                        continue
                    successor = state
                    if a or h in (0, d):
                        successor -= units[ai]
                    if b or k in (0, d):
                        successor -= units[bi]
                    if new_a or h in (0, d):
                        successor += units[16*h+new_a]
                    if new_b or k in (0, d):
                        successor += units[16*k+new_b]
                    yield successor

        def swap_columns(state):
            result = 0
            for h, color, count, _ in entries(state):
                x, z = color & 3, color >> 2
                xx = ((x & 1) << 1) | (x >> 1)
                zz = ((z & 1) << 1) | (z >> 1)
                result += count * units[16*h+xx+4*zz]
            return result

        def populations(state):
            counts = [0]*(d-1)
            for h, _, count, _ in entries(state):
                if 0 < h < d:
                    counts[h-1] += count
            return tuple(counts)

        start = units[5] + units[16*d+10]
        radius = 3*d-3
        depth = {start: 0}
        frontier = {start}
        for level in range(1, radius+1):
            following = set()
            for state in frontier:
                following.update(t for t in moves(state) if t not in depth)
            depth.update(dict.fromkeys(following, level))
            frontier = following
        require(len(depth) == expected_size, ('old projected ball size', d, len(depth)))
        opposite = {swap_columns(state) for state in depth}
        require(opposite.isdisjoint(depth), 'old projected balls intersect')
        middle = [(s, t) for s in frontier for t in set(moves(s)) if t in opposite]
        require(len(middle) == expected_edges, ('old projected central edges', d, len(middle)))

        @cache
        def path_scores(state):
            if depth[state] == 0:
                return (0,)*(d-1), (0,)*(d-1)
            births, deaths = [-1]*(d-1), [-1]*(d-1)
            here = populations(state)
            for predecessor in set(moves(state)):
                if depth.get(predecessor) != depth[state]-1:
                    continue
                pb, pd = path_scores(predecessor)
                there = populations(predecessor)
                for h in range(d-1):
                    births[h] = max(births[h], pb[h]+max(0, here[h]-there[h]))
                    deaths[h] = max(deaths[h], pd[h]+max(0, there[h]-here[h]))
            return tuple(births), tuple(deaths)

        maxima = [-1]*(d-1)
        for s, t in middle:
            first = path_scores(s)[0]
            last = path_scores(swap_columns(t))[1]
            left, right = populations(s), populations(t)
            for h in range(d-1):
                maxima[h] = max(maxima[h], first[h]+max(0, right[h]-left[h])+last[h])
        if d > 2:
            require(maxima == [1]*(d-1), ('old birth maxima', d, maxima))
        print('Earlier projection d=', d, ': ball=', len(depth), ', central edges=',
              len(middle), ', birth maxima=', maxima if middle else 'no paths', sep='', flush=True)
        path_scores.cache_clear()


def main():
    started = monotonic()
    small_graphs()
    path_regressions()
    old_projection_regressions()
    machine = SummaryMachine()
    compat = Compatibility(machine)
    patterns = enumerate_patterns(machine, compat)
    positive_controls(machine, compat)
    for pattern, sets in sorted(patterns.items()):
        formula = transfer_formula(sets)
        additions = certified_unsat(formula)
        print('Matrix test', pattern, 'UNSAT;', formula.n, 'variables,',
              len(formula.clauses), 'clauses,', additions, 'RUP additions checked', flush=True)
    print('PASS: all independent checks; exact cost 6d-4 for d>1.')
    print('Elapsed seconds:', int(monotonic()-started), flush=True)


if __name__ == '__main__':
    main()
