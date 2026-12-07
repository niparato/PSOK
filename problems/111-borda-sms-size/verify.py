"""Exact independent checker for weighted-tournament Borda supports."""
import argparse
import itertools
import json
import sys
from pathlib import Path


class Rejection(Exception):
    pass


def reject(message):
    raise Rejection(message)


def noninteger_number(text):
    reject('non-integer JSON number: ' + text)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            reject('duplicate JSON field: ' + key)
        result[key] = value
    return result


def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'),
                          parse_float=noninteger_number,
                          parse_constant=noninteger_number,
                          object_pairs_hook=unique_object)
    except (OSError, UnicodeError, ValueError) as exc:
        reject(f'cannot read JSON {path.name}: {exc}')


def fields(value, expected, label):
    if type(value) is not dict:
        reject(label + ' must be an object')
    missing = set(expected) - value.keys()
    extra = value.keys() - set(expected)
    if missing:
        reject(label + ' missing fields: ' + ', '.join(sorted(missing)))
    if extra:
        reject(label + ' unknown fields: ' + ', '.join(sorted(extra)))


def read_params(path):
    p = read_json(path)
    fields(p, {'max_candidates', 'max_voters', 'strict'}, 'params')
    if type(p['max_candidates']) is not int or p['max_candidates'] < 2:
        reject('max_candidates must be an integer at least 2')
    if type(p['max_voters']) is not int or p['max_voters'] < 1:
        reject('max_voters must be an integer at least 1')
    if type(p['strict']) is not bool:
        reject('strict must be a boolean')
    return p


def read_witness(path, params):
    obj = read_json(path)
    fields(obj, {'voters', 'weights', 'winner'}, 'witness')
    n, mu, w = obj['voters'], obj['weights'], obj['winner']
    if type(n) is not int or not 1 <= n <= params['max_voters']:
        reject('witness voters outside params range or not an integer')
    if type(mu) is not list or not 2 <= len(mu) <= params['max_candidates']:
        reject('witness candidate count outside params range or weights not a list')
    m = len(mu)
    if type(w) is not int or not 0 <= w < m:
        reject('winner must be an integer candidate index')
    for x, row in enumerate(mu):
        if type(row) is not list or len(row) != m:
            reject(f'weights row {x} must have exactly {m} entries')
        for y, entry in enumerate(row):
            if type(entry) is not int or not 0 <= entry <= n:
                reject(f'weights[{x}][{y}] must be an integer in 0..voters')
        if row[x] != 0:
            reject(f'weights[{x}][{x}] must be zero')
    for x in range(m):
        for y in range(x + 1, m):
            if mu[x][y] + mu[y][x] != n:
                reject(f'completeness fails for candidates {x} and {y}')
    return n, mu, w


def smallest_support(n, mu, w):
    """Exhaust all outgoing supports of w; optimize other entries exactly.

    The proof that no support is omitted is in NOTES.txt.
    """
    m = len(mu)
    rivals = [c for c in range(m) if c != w]
    N = n * (m - 1)
    capacities = [sum(mu[j][c] for j in rivals if j != c) for c in rivals]
    best = None
    best_a = None
    for a in itertools.product(*(range(mu[w][c] + 1) for c in rivals)):
        A = sum(a)
        deficits = [max(0, N - A - ac) for ac in a]
        if any(d > cap for d, cap in zip(deficits, capacities)):
            continue
        size = A + sum(deficits)
        if best is None or size < best:
            best, best_a = size, a
    # The full tournament is a support whenever w is a winner.
    if best is None:
        raise RuntimeError('winner unexpectedly has no support')
    nu = [[0] * m for _ in range(m)]
    A = sum(best_a)
    for c, ac in zip(rivals, best_a):
        nu[w][c] = ac
        remaining = max(0, N - A - ac)
        for j in rivals:
            if j != c:
                nu[j][c] = min(remaining, mu[j][c])
                remaining -= nu[j][c]
        assert remaining == 0
    assert sum(map(sum, nu)) == best
    return best, nu


def evaluate(n, mu, w):
    s = sum(mu[w])
    N = n * (len(mu) - 1)
    low = min(mu[w][c] for c in range(len(mu)) if c != w)
    F = ((len(mu) - 1) * (N - s) if s <= N - low
         else N - min(N // len(mu), low))
    S, support = smallest_support(n, mu, w)
    return {'voters': n, 'weights': mu, 'winner': w,
            'smallest_support_size': S, 'formula': F, 'support': support}


def emit_witness(obj):
    print('WITNESS: ' + json.dumps(obj, separators=(',', ':')))


def eligible(n, mu, w, strict):
    scores = list(map(sum, mu))
    if scores[w] != max(scores):
        return False
    return (not strict or scores[w] < n * (len(mu) - 1)
            - min(mu[w][c] for c in range(len(mu)) if c != w))


def exhaustive_search(params):
    # No candidate relabeling or other symmetry reduction: enumerate all of them.
    for m in range(2, params['max_candidates'] + 1):
        pairs = list(itertools.combinations(range(m), 2))
        for n in range(1, params['max_voters'] + 1):
            for entries in itertools.product(range(n + 1), repeat=len(pairs)):
                mu = [[0] * m for _ in range(m)]
                for (x, y), a in zip(pairs, entries):
                    mu[x][y], mu[y][x] = a, n - a
                for w in range(m):
                    if eligible(n, mu, w, params['strict']):
                        obj = evaluate(n, mu, w)
                        if obj['smallest_support_size'] != obj['formula']:
                            return obj
    return None


class Parser(argparse.ArgumentParser):
    def error(self, message):
        reject('arguments: ' + message)


def main():
    parser = Parser()
    parser.add_argument('--params', required=True, type=Path)
    parser.add_argument('--artifacts', required=True, type=Path)
    args = parser.parse_args()
    params = read_params(args.params)
    if not args.artifacts.is_dir():
        reject('artifacts must be a directory')
    result = read_json(args.artifacts / 'result.json')
    fields(result, {'exists'}, 'result')
    if type(result['exists']) is not bool:
        reject('result.exists must be a boolean')
    expected = {'result.json', 'witness.json'} if result['exists'] else {'result.json'}
    actual = {p.name for p in args.artifacts.iterdir()}
    if expected - actual:
        reject('missing artifact files: ' + ', '.join(sorted(expected - actual)))
    if actual - expected:
        reject('unknown artifact files: ' + ', '.join(sorted(actual - expected)))
    for name in expected:
        path = args.artifacts / name
        if path.is_symlink() or not path.is_file():
            reject('artifact must be a regular non-symlink file: ' + name)
    if result['exists']:
        n, mu, w = read_witness(args.artifacts / 'witness.json', params)
        scores = list(map(sum, mu))
        if scores[w] != max(scores):
            emit_witness({'winner': w, 'scores': scores,
                          'higher_scoring_candidate': scores.index(max(scores))})
            reject('witness candidate is not a Borda winner (ties are allowed)')
        if not eligible(n, mu, w, params['strict']):
            reject('witness violates the strict first-case condition s < N - l')
        # This is the quick existence search: fully and independently exhaust
        # the support choices for the supplied tournament, not a claimed S.
        obj = evaluate(n, mu, w)
        if obj['smallest_support_size'] == obj['formula']:
            emit_witness(obj)
            reject('witness has S = F, not a theorem discrepancy')
    else:
        obj = exhaustive_search(params)
        if obj is not None:
            emit_witness(obj)
            reject('exists false refuted by an independently found discrepancy')
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Rejection, OSError, UnicodeError, RecursionError) as exc:
        print('REJECT: ' + str(exc))
        sys.exit(1)
