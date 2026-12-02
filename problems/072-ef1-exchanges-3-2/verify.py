"""Exact independent checker; see NOTES.txt for completeness proofs."""
import argparse
from collections import deque
from fractions import Fraction
from itertools import combinations
import json
from math import factorial, isqrt
from pathlib import Path
import re
import sys

# The contract puts no digit limit on exact integers or rational strings.
sys.set_int_max_str_digits(0)


class Rejection(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Rejection(reason)


def no_number(text):
    raise Rejection('non-integer JSON number: ' + text)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON field: ' + key)
        result[key] = value
    return result


def read_json(path):
    require(path.is_file() and not path.is_symlink(), 'missing or nonregular file: ' + path.name)
    try:
        return json.loads(path.read_text(encoding='utf-8'), parse_float=no_number,
                          parse_constant=no_number, object_pairs_hook=unique_object)
    except (ValueError, UnicodeError) as exc:
        raise Rejection('invalid JSON in ' + path.name + ': ' + str(exc)) from exc


def fields(obj, names, label):
    require(type(obj) is dict, label + ' must be an object')
    missing = set(names) - obj.keys()
    extra = obj.keys() - set(names)
    require(not missing, label + ' missing fields: ' + ', '.join(sorted(missing)))
    require(not extra, label + ' unknown fields: ' + ', '.join(sorted(extra)))


def params_check(params):
    fields(params, ('n', 's', 'k'), 'params')
    for name in ('n', 's', 'k'):
        require(type(params[name]) is int, 'params.' + name + ' must be an integer')
        require(params[name] >= (0 if name == 'k' else 1), 'params.' + name + ' outside its domain')
    return params['n'], params['s'], params['k']


def utility(value, label):
    if type(value) is int:
        require(value >= 0, label + ' is negative')
        return Fraction(value)
    require(type(value) is str and re.fullmatch(r'[+-]?[0-9]+/[+-]?[0-9]+', value) is not None,
            label + ' must be a nonnegative integer or a p/q string')
    p, q = map(int, value.split('/'))
    require(p >= 0, label + ' has negative numerator')
    require(q > 0, label + ' denominator must be positive')
    return Fraction(p, q)


def witness_check(obj, n, s, k):
    fields(obj, ('n', 's', 'k', 'utilities', 'allocation'), 'witness')
    for name, expected in (('n', n), ('s', s), ('k', k)):
        require(type(obj[name]) is int and obj[name] == expected, 'witness.' + name + ' differs from params')
    rows = obj['utilities']
    require(type(rows) is list and len(rows) == n, 'utilities must have n rows')
    utilities = []
    for i, row in enumerate(rows):
        require(type(row) is list and len(row) == n * s, 'utilities row ' + str(i) + ' must have n*s entries')
        utilities.append([utility(x, 'utilities[%d][%d]' % (i, g)) for g, x in enumerate(row)])
    allocation = obj['allocation']
    require(type(allocation) is list and len(allocation) == n, 'allocation must have n bundles')
    seen = set()
    for i, bundle in enumerate(allocation):
        require(type(bundle) is list and len(bundle) == s, 'allocation bundle ' + str(i) + ' must contain exactly s goods')
        for g in bundle:
            require(type(g) is int, 'allocation good indices must be integers')
            require(0 <= g < n * s, 'allocation good index outside 0..n*s-1')
            require(g not in seen, 'allocation repeats good ' + str(g))
            seen.add(g)
    require(len(seen) == n * s, 'allocation does not cover all goods')
    return utilities, tuple(tuple(sorted(b)) for b in allocation)


def reachable(initial, k):
    """All labeled balanced allocations in the radius-k exchange ball."""
    parents = {initial: None}
    queue = deque([(initial, 0)])
    while queue:
        state, depth = queue.popleft()
        if depth == k:
            continue
        for i, j in combinations(range(len(state)), 2):
            for g in state[i]:
                for h in state[j]:
                    nxt = list(state)
                    nxt[i] = tuple(sorted((set(state[i]) - {g}) | {h}))
                    nxt[j] = tuple(sorted((set(state[j]) - {h}) | {g}))
                    nxt = tuple(nxt)
                    if nxt not in parents:
                        parents[nxt] = (state, (i, g, j, h))
                        queue.append((nxt, depth + 1))
    return parents


def is_ef1(utilities, allocation):
    for i, row in enumerate(utilities):
        own = sum((row[g] for g in allocation[i]), Fraction(0))
        for j, bundle in enumerate(allocation):
            if i == j or not bundle:
                continue
            other = sum((row[g] for g in bundle), Fraction(0))
            if not any(own >= other - row[g] for g in bundle):
                return False
    return True


def ef1_refutation(utilities, parents):
    for state in parents:
        if is_ef1(utilities, state):
            swaps = []
            current = state
            while parents[current] is not None:
                current, swap = parents[current]
                swaps.append(list(swap))
            return {'allocation': [list(b) for b in state], 'exchanges': list(reversed(swaps)),
                    'distance': len(swaps)}
    return None


class Circuit:
    """Small exact Boolean circuit to CNF compiler; literals may be negated."""
    def __init__(self):
        self.count = 0
        self.clauses = []
        self.false = self.new()
        self.true = -self.false
        self.clauses.append([-self.false])
        self.cache = {}

    def new(self):
        self.count += 1
        return self.count

    def both(self, literals):
        terms = set(literals)
        if self.false in terms or any(-x in terms for x in terms):
            return self.false
        terms.discard(self.true)
        if not terms:
            return self.true
        if len(terms) == 1:
            return next(iter(terms))
        key = ('and', tuple(sorted(terms)))
        if key not in self.cache:
            out = self.new()
            for x in key[1]:
                self.clauses.append([-out, x])
            self.clauses.append([out] + [-x for x in key[1]])
            self.cache[key] = out
        return self.cache[key]

    def either(self, literals):
        return -self.both([-x for x in literals])

    def xor(self, a, b):
        if a == b:
            return self.false
        if a == -b:
            return self.true
        if a == self.false:
            return b
        if b == self.false:
            return a
        if a == self.true:
            return -b
        if b == self.true:
            return -a
        key = ('xor', tuple(sorted((a, b))))
        if key not in self.cache:
            z = self.new()
            self.clauses.extend([[-a, -b, -z], [a, b, -z], [a, -b, z], [-a, b, z]])
            self.cache[key] = z
        return self.cache[key]

    def add(self, a, b):
        carry = self.false
        result = []
        for x, y in zip(a, b):
            xy = self.xor(x, y)
            result.append(self.xor(xy, carry))
            carry = self.either([self.both([x, y]), self.both([xy, carry])])
        return tuple(result)

    def less(self, a, b):
        lt = self.false
        for x, y in zip(a, b):  # lowest bit first: the highest unequal bit wins
            lt = self.either([self.both([-x, y]), self.both([-self.xor(x, y), lt])])
        return lt


def independent_instance(n, s, k, parents, force_integer=False):
    """SAT decision of existence, with a checked concrete model on SAT.

    The singleton-positive optimization is an exact elimination of arithmetic,
    not a restriction to strict utility orders; see NOTES.txt.
    """
    from pysat.solvers import Solver

    m = n * s
    cnf = Circuit()
    singleton_positive = s - 1 <= 1 and not force_integer
    order = {}
    bits = {}
    sums = {}
    if singleton_positive:
        for i in range(n):
            for a, b in combinations(range(m), 2):
                order[i, a, b] = cnf.new()
            for a, b, c in combinations(range(m), 3):
                ab, bc, ac = order[i, a, b], order[i, b, c], order[i, a, c]
                cnf.clauses.extend([[-ab, -bc, ac], [ab, bc, -ac]])

        def precedes(i, a, b):
            return order[i, a, b] if a < b else -order[i, b, a]

        def inequality(i, own, positive):
            if not positive:
                return cnf.false
            return cnf.both([precedes(i, a, positive[0]) for a in own])
    else:
        # Cramer's rule and Hadamard's inequality give a finite complete
        # integer range. Allowing the larger full bit range is harmless.
        bound = min(factorial(m), isqrt(min(m, 2 * s) ** m))
        width = bound.bit_length()
        sum_width = (s * ((1 << width) - 1)).bit_length()
        for i in range(n):
            for g in range(m):
                bits[i, g] = tuple(cnf.new() for _ in range(width))

        def subset_sum(i, subset):
            key = i, subset
            if key not in sums:
                if not subset:
                    sums[key] = (cnf.false,) * sum_width
                else:
                    value = bits[i, subset[-1]] + (cnf.false,) * (sum_width - width)
                    if len(subset) == 1:
                        sums[key] = value
                    else:
                        sums[key] = cnf.add(subset_sum(i, subset[:-1]), value)
            return sums[key]

        def inequality(i, own, positive):
            return cnf.less(subset_sum(i, own), subset_sum(i, positive))

    comparisons = {}
    for allocation in parents:
        envious_pairs = []
        for i in range(n):
            for j in range(n):
                if i == j:
                    continue
                conditions = []
                for g in allocation[j]:
                    positive = tuple(h for h in allocation[j] if h != g)
                    key = i, allocation[i], positive
                    if key not in comparisons:
                        comparisons[key] = inequality(*key)
                    conditions.append(comparisons[key])
                envious_pairs.append(cnf.both(conditions))
        cnf.clauses.append(envious_pairs)

    # Both backends are supplied by python-sat on the execution machines.
    try:
        solver = Solver(name='cadical195', bootstrap_with=cnf.clauses)
    except Exception:
        solver = Solver(name='glucose4', bootstrap_with=cnf.clauses)
    with solver:
        if not solver.solve():
            return None
        model = set(solver.get_model())
    if singleton_positive:
        utilities = [[1 << sum(precedes(i, h, g) in model for h in range(m) if h != g)
                      for g in range(m)] for i in range(n)]
    else:
        utilities = [[sum(1 << b for b, lit in enumerate(bits[i, g]) if lit in model)
                      for g in range(m)] for i in range(n)]
    # Never report a solver model without independently evaluating its meaning.
    require(ef1_refutation(utilities, parents) is None, 'internal error: SAT model does not avoid EF1')
    initial = next(iter(parents))
    return {'n': n, 's': s, 'k': k, 'utilities': utilities,
            'allocation': [list(b) for b in initial]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--params', required=True, type=Path)
    parser.add_argument('--artifacts', required=True, type=Path)
    args = parser.parse_args()
    n, s, k = params_check(read_json(args.params))
    require(args.artifacts.is_dir() and not args.artifacts.is_symlink(), 'artifacts must be a directory')
    result = read_json(args.artifacts / 'result.json')
    fields(result, ('exists',), 'result')
    require(type(result['exists']) is bool, 'result.exists must be a Boolean')
    expected = {'result.json', 'witness.json'} if result['exists'] else {'result.json'}
    actual = {p.name for p in args.artifacts.iterdir()}
    require(not (expected - actual), 'missing artifact files: ' + ', '.join(sorted(expected - actual)))
    require(not (actual - expected), 'unknown artifact files: ' + ', '.join(sorted(actual - expected)))
    if result['exists']:
        utilities, allocation = witness_check(read_json(args.artifacts / 'witness.json'), n, s, k)
        refutation = ef1_refutation(utilities, reachable(allocation, k))
        if refutation is not None:
            print('WITNESS: ' + json.dumps(refutation, separators=(',', ':')))
            raise Rejection('witness admits an EF1 allocation within k exchanges')
    else:
        initial = tuple(tuple(range(i * s, (i + 1) * s)) for i in range(n))
        instance = independent_instance(n, s, k, reachable(initial, k))
        if instance is not None:
            print('WITNESS: ' + json.dumps(instance, separators=(',', ':')))
            raise Rejection('an instance with no EF1 allocation within k exchanges exists')
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Rejection, OSError, ValueError, TypeError, KeyError, ImportError, RuntimeError, MemoryError, OverflowError) as exc:
        print('REJECT: ' + str(exc).replace('\n', ' ').replace('\r', ' '))
        sys.exit(1)
