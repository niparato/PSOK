"""Verify an exact f(n,s) claim by an independent exhaustive computation."""
import argparse
import json
import sys
from pathlib import Path
from fractions import Fraction
from engine import compute


class Rejection(Exception):
    pass


def reject_number(text):
    raise Rejection('non-integer JSON number is forbidden: ' + text)


def object_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Rejection('duplicate JSON field: ' + key)
        result[key] = value
    return result


def read_json(path, label):
    try:
        return json.loads(path.read_text(encoding='utf-8'),
                          parse_float=reject_number, parse_constant=reject_number,
                          object_pairs_hook=object_pairs)
    except (OSError, ValueError) as exc:
        raise Rejection(label + ': cannot read valid JSON: ' + str(exc)) from exc


def fields(obj, expected, label):
    if type(obj) is not dict:
        raise Rejection(label + ' must be a JSON object')
    missing = set(expected) - set(obj)
    extra = set(obj) - set(expected)
    if missing:
        raise Rejection(label + ': missing fields ' + ', '.join(sorted(missing)))
    if extra:
        raise Rejection(label + ': unknown fields ' + ', '.join(sorted(extra)))


def integral_profile(profile):
    # Scaling each agent's utilities preserves all EF1 comparisons.
    from math import lcm
    result = []
    for utilities in profile:
        denominator = 1
        for value in utilities:
            denominator = lcm(denominator, Fraction(value).denominator)
        result.append([int(value*denominator) for value in utilities])
    return result


class ArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise Rejection('command line: ' + message)


def main():
    try:
        parser = ArgumentParser()
        parser.add_argument('--params', required=True)
        parser.add_argument('--artifacts', required=True)
        args = parser.parse_args()
        params = read_json(Path(args.params), 'params')
        fields(params, {'n', 's'}, 'params')
        for field in ('n', 's'):
            if type(params[field]) is not int:
                raise Rejection('params.' + field + ' must be a JSON integer')
            if params[field] <= 0:
                raise Rejection('params.' + field + ' must be positive')
        directory = Path(args.artifacts)
        if not directory.is_dir():
            raise Rejection('artifact directory is missing or is not a directory')
        entries = {path.name for path in directory.iterdir()}
        if 'result.json' not in entries:
            raise Rejection('missing artifact file result.json')
        if entries != {'result.json'}:
            raise Rejection('unknown artifact entries: ' + ', '.join(sorted(entries-{'result.json'})))
        result_path = directory / 'result.json'
        if result_path.is_symlink() or not result_path.is_file():
            raise Rejection('result.json must be a regular, non-symlink file')
        result = read_json(result_path, 'result.json')
        fields(result, {'value'}, 'result.json')
        if type(result['value']) is not int:
            raise Rejection('result.value must be a JSON integer')
        if result['value'] < 0:
            raise Rejection('result.value must be nonnegative')
        actual, lower_profile = compute(params['n'], params['s'])
        if result['value'] != actual:
            print('REJECT: result.value disagrees with exhaustive computation: '
                  + str(result['value']) + ' claimed, ' + str(actual) + ' computed')
            counterexample = {'computed_value': actual, 'n': params['n'], 's': params['s']}
            if lower_profile is not None:
                counterexample['utilities'] = integral_profile(lower_profile)
                counterexample['initial_allocation'] = [list(range(i*params['s'], (i+1)*params['s']))
                                                        for i in range(params['n'])]
                counterexample['no_EF1_within'] = actual-1
            print('WITNESS: ' + json.dumps(counterexample, separators=(',', ':')))
            return 1
        print('VERIFIED: PASS')
        return 0
    except Rejection as exc:
        print('REJECT: ' + str(exc))
        return 1
    except Exception as exc:
        # A failed computation never certifies a claim.
        print('REJECT: verification computation failed: ' + type(exc).__name__ + ': ' + str(exc))
        return 1


if __name__ == '__main__':
    sys.exit(main())
