"""Strict artifact validation plus independent exhaustive Clear Mastermind search."""
import argparse
import json
import sys
from itertools import product
from pathlib import Path

from search import Search, feedback


class Rejection(Exception):
    def __init__(self, reason, witness=None):
        super().__init__(reason)
        self.witness = witness


def reject(reason, witness=None):
    raise Rejection(reason, witness)


def noninteger_number(text):
    reject('non-integer JSON number is forbidden: ' + text)


def invalid_constant(text):
    reject('invalid JSON numeric constant: ' + text)


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            reject('duplicate JSON field: ' + key)
        obj[key] = value
    return obj


def load(path):
    try:
        if path.is_symlink() or not path.is_file():
            reject('missing or non-regular file: ' + path.name)
        return json.loads(path.read_text(encoding='utf-8'),
                          parse_float=noninteger_number,
                          parse_constant=invalid_constant,
                          object_pairs_hook=unique_object)
    except (OSError, UnicodeError, ValueError) as exc:
        reject('cannot read JSON ' + path.name + ': ' + str(exc))


def fields(obj, required, optional, where):
    if type(obj) is not dict:
        reject(where + ' must be an object')
    missing = set(required) - obj.keys()
    if missing:
        reject(where + ' missing fields: ' + ', '.join(sorted(missing)))
    extra = obj.keys() - set(required) - set(optional)
    if extra:
        reject(where + ' unknown fields: ' + ', '.join(sorted(extra)))


def check_params(params):
    fields(params, ('k', 'n', 'd'), (), 'params')
    for key in ('k', 'n', 'd'):
        if type(params[key]) is not int or params[key] <= 0:
            reject('params.' + key + ' must be a positive integer')
    return params['k'], params['n'], params['d']


def check_tree(witness, k, n, d):
    fields(witness, ('k', 'n', 'd', 'tree'), (), 'witness')
    for key, value in (('k', k), ('n', n), ('d', d)):
        if type(witness[key]) is not int or witness[key] != value:
            reject('witness.' + key + ' does not match params.' + key)
    # Validate even unreachable nodes. They are allowed, without a depth restriction.
    stack = [witness['tree']]
    while stack:
        node = stack.pop()
        fields(node, ('guess',), ('next',), 'tree node')
        guess = node['guess']
        if type(guess) is not list:
            reject('node.guess must be a list')
        if len(guess) != n:
            reject('node.guess length does not match params.n')
        if any(type(a) is not int for a in guess):
            reject('node.guess letters must be integers, not booleans or other values')
        if any(not 1 <= a <= k for a in guess):
            reject('node.guess letter outside 1..params.k')
        children = node.get('next', {})
        if type(children) is not dict:
            reject('node.next must be an object')
        for f, child in children.items():
            if len(f) != n:
                reject('feedback key length does not match params.n')
            if any(c not in 'GYB' for c in f):
                reject('feedback key contains a colour other than G, Y, B')
            if f == 'G' * n:
                reject('all-Green next key is forbidden')
            stack.append(child)
    for secret in product(range(1, k + 1), repeat=n):
        node = witness['tree']
        history = []
        for round_number in range(1, d + 1):
            guess = node['guess']
            f = feedback(guess, secret)
            history.append({'round': round_number, 'guess': guess, 'feedback': f})
            if f == 'G' * n:
                break
            counterexample = {'secret': list(secret), 'history': history}
            if round_number == d:
                reject('strategy fails to guess this secret within params.d rounds', counterexample)
            if f not in node.get('next', {}):
                reject('strategy missing a reached feedback branch: ' + f, counterexample)
            node = node['next'][f]


def verify(params_path, artifacts):
    k, n, d = check_params(load(params_path))
    if artifacts.is_symlink() or not artifacts.is_dir():
        reject('artifacts must be a regular directory')
    names = {p.name for p in artifacts.iterdir()}
    if 'result.json' not in names:
        reject('missing file: result.json')
    result = load(artifacts / 'result.json')
    fields(result, ('exists',), (), 'result')
    if type(result['exists']) is not bool:
        reject('result.exists must be a Boolean')
    expected = {'result.json', 'witness.json'} if result['exists'] else {'result.json'}
    if expected - names:
        reject('missing files: ' + ', '.join(sorted(expected - names)))
    if names - expected:
        reject('unknown files: ' + ', '.join(sorted(names - expected)))
    if result['exists']:
        check_tree(load(artifacts / 'witness.json'), k, n, d)
    search = Search(k, n)
    actual = search.solve(search.full, d, root=True)
    if actual != result['exists']:
        if actual:
            tree = search.tree(search.full, d)
            refutation = {'k': k, 'n': n, 'd': d, 'tree': tree}
            # Check our own counterexample using the separate tree simulator too.
            check_tree(refutation, k, n, d)
            reject('exists false is refuted by an independently found strategy', refutation)
        reject('exists true contradicts the independent exhaustive search')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--params', required=True, type=Path)
    parser.add_argument('--artifacts', required=True, type=Path)
    args = parser.parse_args()
    try:
        verify(args.params, args.artifacts)
    except Rejection as exc:
        print('REJECT: ' + str(exc).replace('\n', ' ').replace('\r', ' '))
        if exc.witness is not None:
            print('WITNESS: ' + json.dumps(exc.witness, separators=(',', ':')))
        return 1
    except (OSError, RecursionError, MemoryError, OverflowError) as exc:
        print('REJECT: unable to complete verification: ' + type(exc).__name__)
        return 1
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
