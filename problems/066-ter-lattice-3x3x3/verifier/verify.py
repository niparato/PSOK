"""Independently recompute TER from its terminal-face rule."""
import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


class Rejection(Exception):
    pass


def reject_number(text):
    raise Rejection('non-integer JSON number is not allowed: ' + text)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise Rejection('duplicate JSON field: ' + key)
        result[key] = value
    return result


def is_link(path):
    # Windows directory junctions/reparse points also must not lead outside.
    return path.is_symlink() or bool(getattr(path.lstat(), 'st_file_attributes', 0) & 0x400)


def read_json(path, label):
    if is_link(path):
        raise Rejection(label + ' must not be a link or reparse point')
    if not path.is_file():
        raise Rejection(label + ' must be a regular file')
    try:
        return json.loads(path.read_text(encoding='utf-8'), parse_float=reject_number,
                          parse_constant=reject_number, object_pairs_hook=unique_object)
    except (ValueError, UnicodeError) as exc:
        raise Rejection(label + ' is not valid JSON: ' + str(exc)) from exc


def check_params(params):
    if type(params) is not dict:
        raise Rejection('params must be an object')
    if set(params) != {'dims'}:
        raise Rejection('params must contain exactly the field dims')
    dims = params['dims']
    if type(dims) is not list or not dims:
        raise Rejection('dims must be a nonempty list')
    if any(type(n) is not int for n in dims):
        raise Rejection('every dimension must be a JSON integer (not a boolean)')
    if any(n < 2 for n in dims):
        raise Rejection('every dimension must be at least 2')
    if dims != sorted(dims):
        raise Rejection('dimensions must be in nondecreasing order')
    if dims[-1] < 3:
        raise Rejection('the largest dimension must be at least 3')
    return dims


def class_grundy(dims):
    # Equal face-incidence signatures are interchangeable. Their multiplicities
    # are retained in full; in particular this is NOT a parity compression.
    local = []
    for j, n in enumerate(dims):
        options = [(1 << (2 * j), 1), (1 << (2 * j + 1), 1)]
        if n > 2:
            options.append((0, n - 2))
        local.append(options)
    signatures, counts = [], []
    for choices in product(*local):
        signature, count = 0, 1
        for bits, multiplicity in choices:
            signature |= bits
            count *= multiplicity
        signatures.append(signature)
        counts.append(count)
    all_faces = (1 << (2 * len(dims))) - 1
    start = tuple(counts)
    cache = {}

    def frame(state):
        covered = 0
        for count, signature in zip(state, signatures):
            if count:
                covered |= signature
        if covered != all_faces:
            cache[state] = 0
            return None
        return [state, 0, set()]

    # Explicit postorder stack avoids any recursion-depth bound on the rules.
    stack = [frame(start)]
    if stack[0] is None:
        return 0
    while stack:
        state, index, seen = stack[-1]
        if index == len(state):
            value = 0
            while value in seen:
                value += 1
            cache[state] = value
            stack.pop()
            continue
        if state[index] == 0:
            stack[-1][1] += 1
            continue
        child = state[:index] + (state[index] - 1,) + state[index + 1:]
        if child in cache:
            seen.add(cache[child])
            stack[-1][1] += 1
        else:
            child_frame = frame(child)
            if child_frame is not None:
                stack.append(child_frame)
    return cache[start]


def nim_value(dims):
    n = 1
    for length in dims:
        n *= length
    if n > 30:
        return class_grundy(dims)
    # Number every vertex, with no spatial symmetry quotient.
    faces = [0] * (2 * len(dims))
    for v, coordinates in enumerate(product(*(range(length) for length in dims))):
        for j, coordinate in enumerate(coordinates):
            if coordinate == 0:
                faces[2 * j] |= 1 << v
            if coordinate == dims[j] - 1:
                faces[2 * j + 1] |= 1 << v
    exe = Path(__file__).resolve().with_name('ter_dp.exe')
    if not exe.is_file():
        # The same exact recurrence remains available without a compiler.
        return class_grundy(dims)
    request = f'{n} {len(faces)}\n' + ' '.join(map(str, faces)) + '\n'
    result = subprocess.run([str(exe)], input=request, capture_output=True, text=True)
    if result.returncode != 0:
        raise Rejection('independent exhaustive DP failed: ' + result.stderr.strip())
    answer = result.stdout.strip()
    if not answer.isascii() or not answer.isdecimal():
        raise Rejection('independent exhaustive DP returned invalid output')
    return int(answer)


class Arguments(argparse.ArgumentParser):
    def error(self, message):
        raise Rejection('command-line arguments: ' + message)


def main():
    try:
        parser = Arguments()
        parser.add_argument('--params', required=True, type=Path)
        parser.add_argument('--artifacts', required=True, type=Path)
        args = parser.parse_args()
        dims = check_params(read_json(args.params, 'params.json'))
        if is_link(args.artifacts) or not args.artifacts.is_dir():
            raise Rejection('artifacts must be a directory, not a link')
        entries = {p.name for p in args.artifacts.iterdir()}
        if 'result.json' not in entries:
            raise Rejection('missing required file result.json')
        if entries - {'result.json'}:
            raise Rejection('unknown artifact files: ' + ', '.join(sorted(entries - {'result.json'})))
        claim = read_json(args.artifacts / 'result.json', 'result.json')
        if type(claim) is not dict:
            raise Rejection('result.json must be an object')
        if 'value' not in claim:
            raise Rejection('result.json is missing required field value')
        if set(claim) != {'value'}:
            raise Rejection('result.json has unknown fields')
        if type(claim['value']) is not int:
            raise Rejection('value must be a JSON integer (not a boolean)')
        if claim['value'] < 0:
            raise Rejection('a nim-value must be nonnegative')
        actual = nim_value(dims)
        if actual != claim['value']:
            print('REJECT: claimed nim-value does not equal the exhaustive result')
            print('WITNESS: ' + json.dumps({'dims': dims, 'computed_value': actual,
                                            'claimed_value': claim['value']}))
            return 1
        print('VERIFIED: PASS')
        return 0
    except (Rejection, OSError, MemoryError, OverflowError) as exc:
        print('REJECT: ' + (str(exc) or type(exc).__name__))
        return 1


if __name__ == '__main__':
    sys.exit(main())
