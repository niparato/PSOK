"""Independent exact enumeration checker for the finite facility-location question."""
import argparse
import itertools
import json
from pathlib import Path
import re
import sys
from fractions import Fraction


class Rejected(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Rejected(reason)


def reject_number(text):
    raise Rejected('non-integer JSON number: ' + text)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'duplicate JSON field: ' + key)
        result[key] = value
    return result


def read_json(path):
    require(path.is_file() and not path.is_symlink(), 'missing or non-regular file: ' + path.name)
    try:
        return json.loads(path.read_text(encoding='utf-8'), parse_float=reject_number,
                          parse_constant=reject_number, object_pairs_hook=unique_object)
    except (ValueError, UnicodeError) as exc:
        raise Rejected('invalid JSON in ' + path.name + ': ' + str(exc)) from exc


def fields(value, expected, name):
    require(type(value) is dict, name + ' must be an object')
    require(not (set(value) - expected), name + ' has unknown fields: ' + str(sorted(set(value) - expected)))
    require(not (expected - set(value)), name + ' has missing fields: ' + str(sorted(expected - set(value))))


def rational_grid(value, grid, name):
    require(type(value) is str, name + ' must be an exact rational string')
    require(re.fullmatch(r'[+-]?[0-9]+(?:/[+-]?[0-9]+)?', value) is not None,
            name + ' has invalid rational syntax')
    pieces = value.split('/')
    try:
        q = Fraction(int(pieces[0]), int(pieces[1]) if len(pieces) == 2 else 1)
    except (ValueError, ZeroDivisionError) as exc:
        raise Rejected(name + ' has invalid rational: ' + str(exc)) from exc
    require(0 <= q <= 1, name + ' must lie in [0,1]')
    require((q * grid).denominator == 1, name + ' must be a multiple of 1/' + str(grid))
    return int(q * 24)


def mechanism_locations(profile, mechanism):
    # All coordinates, including mechanism locations, are in integer units of 1/24.
    left, right = min(profile), max(profile)
    if mechanism == 'midornearest':
        if right < 12:
            return (right,)
        if left > 12:
            return (left,)
        return (12,)
    if len(profile) <= 2:
        return (left, right)
    return (min(max(left, 6), right), max(left, min(18, right)))


def index(profile, locations):
    utilities = sorted(24 - min(abs(x - y) for y in locations) for x in profile)
    n = len(profile)
    total = sum(utilities)
    require(total > 0, 'complemented Gini index is undefined because utilities sum to zero')
    # Sum over unordered pairs; the ordered-pair sum is twice this value.
    difference = sum((2 * i - n + 1) * u for i, u in enumerate(utilities))
    denominator = n * total
    return denominator - difference, denominator


def bound(n, mechanism, kind):
    if mechanism == 'endpoint_quarter':
        return 15, 14
    if kind == 'six_fifths':
        return 6, 5
    return n * n + n, n * n + 1


def exhaustive_search(params):
    mechanism = params['mechanism']
    count = 1 if mechanism == 'midornearest' else 2
    comparisons = tuple(itertools.combinations_with_replacement(range(25), count))
    for n in range(1, params['max_agents'] + 1):
        bn, bd = bound(n, mechanism, params['bound'])
        for profile in itertools.combinations_with_replacement(range(0, 25, 2), n):
            mn, md = index(profile, mechanism_locations(profile, mechanism))
            for compare in comparisons:
                # An all-zero comparison utility vector has no defined index.
                # It occurs only at an opposite endpoint for a unanimous profile.
                if all(all(abs(x - y) == 24 for y in compare) for x in profile):
                    continue
                cn, cd = index(profile, compare)
                if bn * mn > 0 and cn * bd * md > bn * mn * cd:
                    return profile, compare
    return None


def as_witness(found):
    profile, compare = found
    return {'positions': [str(Fraction(x, 24)) for x in profile],
            'compare': [str(Fraction(y, 24)) for y in compare]}


def verify(params_path, artifacts):
    params = read_json(params_path)
    fields(params, {'mechanism', 'max_agents', 'bound'}, 'params')
    require(params['mechanism'] in ('midornearest', 'endpoint_quarter'), 'unknown mechanism')
    require(type(params['max_agents']) is int and params['max_agents'] >= 1,
            'max_agents must be an integer at least 1')
    allowed = ('printed', 'six_fifths') if params['mechanism'] == 'midornearest' else ('printed',)
    require(params['bound'] in allowed, 'bound is not supported for this mechanism')
    require(artifacts.is_dir() and not artifacts.is_symlink(), 'artifact directory is missing or invalid')
    result = read_json(artifacts / 'result.json')
    fields(result, {'exists'}, 'result.json')
    require(type(result['exists']) is bool, 'exists must be a Boolean')
    expected = {'result.json', 'witness.json'} if result['exists'] else {'result.json'}
    actual = {p.name for p in artifacts.iterdir()}
    require(not (actual - expected), 'unknown artifact files: ' + str(sorted(actual - expected)))
    require(not (expected - actual), 'missing artifact files: ' + str(sorted(expected - actual)))
    if result['exists']:
        witness = read_json(artifacts / 'witness.json')
        fields(witness, {'positions', 'compare'}, 'witness.json')
        require(type(witness['positions']) is list, 'positions must be an array')
        require(1 <= len(witness['positions']) <= params['max_agents'], 'positions length must be between 1 and max_agents')
        require(type(witness['compare']) is list, 'compare must be an array')
        count = 1 if params['mechanism'] == 'midornearest' else 2
        require(len(witness['compare']) == count, 'compare has wrong number of locations')
        profile = tuple(rational_grid(x, 12, 'positions[' + str(i) + ']') for i, x in enumerate(witness['positions']))
        compare = tuple(rational_grid(y, 24, 'compare[' + str(i) + ']') for i, y in enumerate(witness['compare']))
        mn, md = index(profile, mechanism_locations(profile, params['mechanism']))
        cn, cd = index(profile, compare)
        bn, bd = bound(len(profile), params['mechanism'], params['bound'])
        require(bn * mn > 0, 'witness must satisfy B * I(M) > 0')
        require(cn * bd * md > bn * mn * cd,
                'witness does not satisfy I(C) > B * I(M) (strict inequality required)')
    found = exhaustive_search(params)
    if found is not None and not result['exists']:
        print('WITNESS: ' + json.dumps(as_witness(found), separators=(',', ':')))
        raise Rejected('exhaustive search found a profile and comparison refuting exists=false')
    require(found is not None or not result['exists'], 'exhaustive search found no violating profile')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--params', type=Path, required=True)
    parser.add_argument('--artifacts', type=Path, required=True)
    args = parser.parse_args()
    try:
        verify(args.params, args.artifacts)
    except (Rejected, OSError, ValueError, TypeError, RecursionError) as exc:
        print('REJECT: ' + str(exc).replace('\n', ' '))
        return 1
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
