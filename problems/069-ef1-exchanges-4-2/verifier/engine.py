"""Independent finite allocation search and exact feasibility engines."""
from itertools import combinations
from collections import deque
from fractions import Fraction
from pysat.solvers import Solver


def allocations(n, s):
    start = tuple(tuple(range(i*s, (i+1)*s)) for i in range(n))
    distance = {start: 0}
    queue = deque([start])
    while queue:
        a = queue.popleft()
        for i in range(n):
            for j in range(i):
                for x in a[i]:
                    for y in a[j]:
                        b = list(a)
                        b[i] = tuple(sorted((set(a[i]) - {x}) | {y}))
                        b[j] = tuple(sorted((set(a[j]) - {y}) | {x}))
                        b = tuple(b)
                        if b not in distance:
                            distance[b] = distance[a] + 1
                            queue.append(b)
    return sorted(distance.items(), key=lambda item: item[1])


class CNF:
    def __init__(self):
        self.count = 0
        self.solver = Solver(name='glucose3')

    def variable(self):
        self.count += 1
        return self.count

    def clause(self, clause):
        self.solver.add_clause(clause)


def ordered_engine(n, s, states):
    """s=2: dominance constraints are feasible precisely when acyclic."""
    m = n*s
    cnf = CNF()
    order = {}
    for i in range(n):
        for a, b in combinations(range(m), 2):
            order[i, a, b] = cnf.variable()
    def less(i, a, b):
        return order[i, a, b] if a < b else -order[i, b, a]
    for i in range(n):
        for a, b, c in combinations(range(m), 3):
            cnf.clause([-less(i, a, b), -less(i, b, c), less(i, a, c)])
            cnf.clause([less(i, a, b), less(i, b, c), -less(i, a, c)])
    for block in range(n):
        for g in range(block*s, (block+1)*s-1):
            cnf.clause([less(0, g, g+1)])
    failure = {}
    last_model = None
    try:
        for radius in range(states[-1][1]+1):
            for allocation, d in states:
                if d != radius:
                    continue
                clause = []
                for i in range(n):
                    own = allocation[i]
                    for j in range(n):
                        if i == j:
                            continue
                        other = allocation[j]
                        key = (i, own, other)
                        if key not in failure:
                            v = cnf.variable()
                            failure[key] = v
                            for a in own:
                                for b in other:
                                    cnf.clause([-v, less(i, a, b)])
                        clause.append(failure[key])
                cnf.clause(clause)
                if d == 0:
                    cnf.clause([failure[0, allocation[0], allocation[1]]])
            if not cnf.solver.solve():
                return radius, last_model
            model = set(cnf.solver.get_model())
            utilities = []
            for i in range(n):
                ranks = [sum(less(i, b, a) in model for b in range(m) if a != b) for a in range(m)]
                utilities.append([2**rank for rank in ranks])
            last_model = utilities
        raise RuntimeError('no universally reachable EF1 allocation')
    finally:
        cnf.solver.delete()


def feasible(rows, m):
    """Exact dual simplex for rows*x >= 1, x>=0, with zero objective.

    The dictionary has only m nonbasic columns. Bland's rule is used in
    the dual problem. An infeasible row gives a sparse Farkas certificate.
    """
    r = len(rows)
    tab = [[Fraction(-v) for v in row] + [Fraction(-1)] for row in rows]
    basis = [m+i for i in range(r)]
    nonbasic = list(range(m))
    while True:
        negative = [i for i in range(r) if tab[i][-1] < 0]
        if not negative:
            solution = [Fraction(0)]*m
            for i, variable in enumerate(basis):
                if variable < m:
                    solution[variable] = tab[i][-1]
            assert all(sum(a*b for a,b in zip(row, solution)) >= 1 for row in rows)
            return solution, None
        leaving = min(negative, key=lambda i: basis[i])
        candidates = [j for j in range(m) if tab[leaving][j] < 0]
        if not candidates:
            # basic + sum(coefficient * nonbasic) = negative constant.
            # All variables are nonnegative. Its slack coefficients are
            # exactly the nonnegative multipliers of the original rows.
            weights = {}
            if basis[leaving] >= m:
                weights[basis[leaving]-m] = Fraction(1)
            for j, variable in enumerate(nonbasic):
                if variable >= m and tab[leaving][j] > 0:
                    weights[variable-m] = tab[leaving][j]
            assert sum(weights.values()) > 0
            assert all(sum(weight*rows[i][j] for i, weight in weights.items()) <= 0 for j in range(m))
            return None, sorted(weights)
        entering = min(candidates, key=lambda j: nonbasic[j])
        pivot = tab[leaving][entering]
        row = [v/pivot for v in tab[leaving]]
        row[entering] = 1/pivot
        for i in range(r):
            if i != leaving and tab[i][entering]:
                factor = tab[i][entering]
                tab[i] = [a-factor*b for a,b in zip(tab[i], row)]
                tab[i][entering] = -factor*row[entering]
        tab[leaving] = row
        basis[leaving], nonbasic[entering] = nonbasic[entering], basis[leaving]


def general_engine(n, s, states):
    m = n*s
    cnf = CNF()
    subsets = list(combinations(range(m), s-1))
    subset_ids = {bundle: index for index, bundle in enumerate(subsets)}
    comparisons = {}
    def less(i, a, b):
        return comparisons[i, a, b] if a < b else -comparisons[i, b, a]
    for i in range(n):
        for a, b in combinations(range(len(subsets)), 2):
            comparisons[i, a, b] = cnf.variable()
        for a, b, c in combinations(range(len(subsets)), 3):
            cnf.clause([-less(i, a, b), -less(i, b, c), less(i, a, c)])
            cnf.clause([less(i, a, b), less(i, b, c), -less(i, a, c)])
    failures = {}
    by_agent = [[] for _ in range(n)]
    pair_data = [[] for _ in range(n)]
    pair_cache = {}
    ordered_rows = []
    for block in range(n):
        for g in range(block*s, (block+1)*s-1):
            row = [0]*m
            row[g], row[g+1] = -1, 1
            ordered_rows.append(row)
    last_model = None
    from native_linear import Linear
    linear = Linear(feasible)
    try:
        for radius in range(states[-1][1]+1):
            for allocation, d in states:
                if d != radius:
                    continue
                clause = []
                for i in range(n):
                    for j in range(n):
                        if i == j:
                            continue
                        key = (i, allocation[i], allocation[j])
                        if key not in failures:
                            v = cnf.variable()
                            rows = []
                            for removed in allocation[j]:
                                row = [0]*m
                                for g in allocation[j]:
                                    if g != removed:
                                        row[g] += 1
                                for g in allocation[i]:
                                    row[g] -= 1
                                rows.append(row)
                            failures[key] = v
                            for a in combinations(allocation[i], s-1):
                                for b in combinations(allocation[j], s-1):
                                    cnf.clause([-v, less(i, subset_ids[a], subset_ids[b])])
                            own_mask = sum(1 << g for g in allocation[i])
                            other_mask = sum(1 << g for g in allocation[j])
                            for previous, a, b, previous_rows in pair_data[i]:
                                shape = ((own_mask & a).bit_count(), (own_mask & b).bit_count(),
                                         (other_mask & a).bit_count(), (other_mask & b).bit_count())
                                if shape not in pair_cache:
                                    _, bad = linear(rows + previous_rows, m)
                                    pair_cache[shape] = bad is not None
                                if pair_cache[shape]:
                                    cnf.clause([-v, -previous])
                            pair_data[i].append((v, own_mask, other_mask, rows))
                            by_agent[i].append((v, rows))
                        clause.append(failures[key])
                cnf.clause(clause)
                if d == 0:
                    cnf.clause([failures[0, allocation[0], allocation[1]]])
            while cnf.solver.solve():
                model = set(cnf.solver.get_model())
                utilities = []
                consistent = True
                for i in range(n):
                    active = [(v, rows) for v, rows in by_agent[i] if v in model]
                    base = ordered_rows if i == 0 else []
                    rows = base + [r for _, group in active for r in group]
                    owners = [None]*len(base) + [v for v, group in active for _ in group]
                    solution, conflict = linear(rows, m)
                    if conflict is not None:
                        support = {owners[index] for index in conflict} - {None}
                        core = [(v, group) for v, group in active if v in support]
                        index = 0
                        while index < len(core):
                            trial = core[:index] + core[index+1:]
                            _, bad = linear(base + [r for _, group in trial for r in group], m)
                            if bad is not None:
                                core = trial
                            else:
                                index += 1
                        cnf.clause([-v for v, _ in core])
                        consistent = False
                    utilities.append(solution)
                if consistent:
                    last_model = utilities
                    break
            else:
                return radius, last_model
        raise RuntimeError('no universally reachable EF1 allocation')
    finally:
        cnf.solver.delete()
        linear.close()


def compute(n, s):
    # With no other agent, or singleton bundles, EF1 holds immediately.
    if n == 1 or s == 1:
        return 0, None
    states = allocations(n, s)
    return (ordered_engine if s == 2 else general_engine)(n, s, states)
