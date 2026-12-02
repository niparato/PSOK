"""Independent exact verifier for finite-support periodic Langton highways."""
import argparse
import json
from pathlib import Path
import subprocess
import sys


class Reject(Exception):
    pass


def bad_number(text):
    raise ValueError('non-integer JSON number: ' + text)


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate JSON field: ' + key)
        result[key] = value
    return result


def load(path):
    if path.is_symlink() or not path.is_file():
        raise Reject('missing or nonregular file: ' + path.name)
    try:
        return json.loads(path.read_text(encoding='utf-8'), parse_float=bad_number,
                          parse_constant=bad_number, object_pairs_hook=unique_object)
    except (ValueError, UnicodeError) as exc:
        raise Reject('invalid JSON in ' + path.name + ': ' + str(exc)) from exc


def fields(obj, names, label):
    if type(obj) is not dict:
        raise Reject(label + ' must be an object')
    missing = set(names) - obj.keys()
    extra = obj.keys() - set(names)
    if missing:
        raise Reject(label + ' missing fields: ' + ', '.join(sorted(missing)))
    if extra:
        raise Reject(label + ' unknown fields: ' + ', '.join(sorted(extra)))


def multiple(delta, drift):
    dx, dy = drift
    x, y = delta
    if dx:
        if x % dx:
            return None
        a = x // dx
        return a if a * dy == y else None
    if x or y % dy:
        return None
    return y // dy


def check_word(n, prefix, word):
    if type(word) is not str:
        raise Reject('witness word must be a string')
    if len(word) != n:
        raise Reject('witness word length does not equal params.period')
    if any(c not in 'RL' for c in word):
        raise Reject('witness word contains a letter other than R or L')
    if not word.startswith(prefix):
        raise Reject('witness word does not start with params.prefix')
    directions = ((0, 1), (1, 0), (0, -1), (-1, 0))
    positions = []
    x = y = q = 0
    for c in word:
        positions.append((x, y))
        q = (q + (1 if c == 'R' else -1)) % 4
        dx, dy = directions[q]
        x += dx
        y += dy
    if q != 0:
        raise Reject('witness word does not reset the heading')
    drift = (x, y)
    if drift == (0, 0):
        raise Reject('witness word has zero drift')
    classes = []
    for i, (x, y) in enumerate(positions):
        for base, phases in classes:
            a = multiple((x - base[0], y - base[1]), drift)
            if a is not None:
                phases.append((a, i))
                break
        else:
            classes.append(((x, y), [(0, i)]))
    seed = set()
    for class_id, (base, phases) in enumerate(classes):
        low = min(a for a, i in phases)
        high = max(a for a, i in phases)
        for level in range(low, high + 1):
            order = sorted((level - a, i) for a, i in phases if a <= level)
            letters = [word[i] for _, i in order]
            if any(a == b for a, b in zip(letters, letters[1:])):
                raise Reject('criterion (i) fails: class %d, level %d is not alternating' % (class_id, level))
            if level == high and letters[0] != 'R':
                raise Reject('criterion (ii) fails: stabilised class %d does not begin with R' % class_id)
            if level < high and letters[0] == 'L':
                seed.add((base[0] + level * drift[0], base[1] + level * drift[1]))
    # Recompute the stated finite seed, then independently sanity-check its
    # initial evolution. The theorem, not this finite simulation, proves infinity.
    black = set(seed)
    x = y = q = 0
    for i in range(3 * n):
        c = 'L' if (x, y) in black else 'R'
        if c != word[i % n]:
            raise Reject('recomputed finite seed does not generate the claimed trace')
        if (x, y) in black:
            black.remove((x, y))
        else:
            black.add((x, y))
        q = (q + (1 if c == 'R' else -1)) % 4
        dx, dy = directions[q]
        x += dx
        y += dy
    return seed


def quick_word(n, prefix):
    # A witness-finding optimisation only: negative outcomes are never proofs.
    # Simulate an entirely blank grid, without consulting public answers.
    if n > 256:
        return None
    black = set()
    turns = []
    x = y = q = 0
    directions = ((0, 1), (1, 0), (0, -1), (-1, 0))
    for _ in range(20000):
        if (x, y) in black:
            c = 'L'
            black.remove((x, y))
        else:
            c = 'R'
            black.add((x, y))
        turns.append(c)
        q = (q + (1 if c == 'R' else -1)) % 4
        dx, dy = directions[q]
        x += dx
        y += dy
    candidate = ''.join(turns[-n:])
    for k in range(n):
        word = candidate[k:] + candidate[:k]
        if not word.startswith(prefix):
            continue
        try:
            check_word(n, prefix, word)
            return word
        except Reject:
            pass
    return None


def decide(n, prefix):
    word = quick_word(n, prefix)
    if word is not None:
        return word
    exe = Path(__file__).resolve().with_name('search.exe')
    if not exe.is_file():
        raise Reject('independent exhaustive engine missing; run build.py')
    proc = subprocess.run([str(exe), str(n), prefix], capture_output=True, text=True)
    if proc.returncode != 0:
        raise Reject('independent exhaustive search failed: ' + (proc.stderr.strip() or str(proc.returncode)))
    output = proc.stdout.strip()
    if output == 'NONE':
        return None
    if output.startswith('FOUND '):
        word = output[6:]
        # A separate, literal implementation checks every search witness.
        check_word(n, prefix, word)
        return word
    raise Reject('invalid response from independent exhaustive engine')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--params', required=True, type=Path)
    parser.add_argument('--artifacts', required=True, type=Path)
    args = parser.parse_args()
    params = load(args.params)
    fields(params, {'period', 'prefix'}, 'params')
    n, prefix = params['period'], params['prefix']
    if type(n) is not int or n < 1:
        raise Reject('params.period must be a positive integer')
    if type(prefix) is not str or any(c not in 'RL' for c in prefix):
        raise Reject('params.prefix must be a string over R and L')
    if len(prefix) > n:
        raise Reject('params.prefix is longer than params.period')
    directory = args.artifacts
    if directory.is_symlink() or not directory.is_dir():
        raise Reject('artifacts must be a regular directory')
    result = load(directory / 'result.json')
    fields(result, {'exists'}, 'result.json')
    if type(result['exists']) is not bool:
        raise Reject('result.json exists must be a boolean')
    expected_files = {'result.json', 'witness.json'} if result['exists'] else {'result.json'}
    actual_files = {p.name for p in directory.iterdir()}
    if expected_files - actual_files:
        raise Reject('missing artifact files: ' + ', '.join(sorted(expected_files - actual_files)))
    if actual_files - expected_files:
        raise Reject('unknown artifact files: ' + ', '.join(sorted(actual_files - expected_files)))
    if result['exists']:
        witness = load(directory / 'witness.json')
        fields(witness, {'period', 'word'}, 'witness.json')
        if type(witness['period']) is not int or witness['period'] != n:
            raise Reject('witness period does not equal params.period')
        check_word(n, prefix, witness['word'])
    else:
        word = decide(n, prefix)
        if word is not None:
            print('REJECT: exists false is refuted by an independently checked highway')
            print('WITNESS: ' + json.dumps({'period': n, 'word': word}, separators=(',', ':')))
            return 1
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Reject, OSError, RuntimeError, ValueError, OverflowError) as exc:
        print('REJECT: ' + str(exc).replace('\n', ' ').replace('\r', ' '))
        sys.exit(1)
