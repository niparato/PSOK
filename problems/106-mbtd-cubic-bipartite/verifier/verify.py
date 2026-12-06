import argparse
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import subprocess
import sys


class Invalid(ValueError):
    pass


def reject_number(text):
    raise Invalid('non-integer JSON number: ' + text)


def unique_object(pairs):
    out = {}
    for k, v in pairs:
        if k in out:
            raise Invalid('duplicate JSON field: ' + k)
        out[k] = v
    return out


def load(path):
    with path.open(encoding='utf-8') as f:
        return json.load(f, parse_float=reject_number, parse_constant=reject_number,
                         object_pairs_hook=unique_object)


def fields(obj, names, where):
    if type(obj) is not dict:
        raise Invalid(where + ' must be an object')
    missing = names - obj.keys()
    extra = obj.keys() - names
    if missing:
        raise Invalid(where + ' missing fields: ' + ', '.join(sorted(missing)))
    if extra:
        raise Invalid(where + ' unknown fields: ' + ', '.join(sorted(extra)))


def decode(text, index):
    label = 'graph ' + str(index)
    if type(text) is not str or not text:
        raise Invalid(label + ' must be a nonempty graph6 string')
    if any(not 63 <= ord(c) <= 126 for c in text):
        raise Invalid(label + ' invalid graph6 character')
    n = ord(text[0]) - 63
    if not 1 <= n <= 62:
        raise Invalid(label + ' graph6 order must be between 1 and 62')
    count = n * (n - 1) // 2
    if len(text) != 1 + (count + 5) // 6:
        raise Invalid(label + ' graph6 length does not match order')
    bits = ''.join(format(ord(c) - 63, '06b') for c in text[1:])
    if '1' in bits[count:]:
        raise Invalid(label + ' nonzero graph6 padding')
    adj = [0] * n
    k = 0
    for j in range(n):
        for i in range(j):
            if bits[k] == '1':
                adj[i] |= 1 << j
                adj[j] |= 1 << i
            k += 1
    if any(x.bit_count() != 3 for x in adj):
        raise Invalid(label + ' is not cubic')
    colour = {0: 0}
    todo = [0]
    while todo:
        v = todo.pop()
        for w in range(n):
            if adj[v] >> w & 1:
                if w in colour:
                    if colour[w] == colour[v]:
                        raise Invalid(label + ' is not bipartite')
                else:
                    colour[w] = 1 - colour[v]
                    todo.append(w)
    if len(colour) != n:
        raise Invalid(label + ' is not connected')
    return adj


def compute(adj):
    exe = Path(__file__).resolve().parent / 'build' / ('mbtd.exe' if sys.platform == 'win32' else 'mbtd')
    if not exe.is_file():
        raise Invalid('checker executable missing; run build.py')
    p = subprocess.run([str(exe)], input=str(len(adj)) + '\n' + ' '.join(map(str, adj)) + '\n',
                       text=True, capture_output=True, check=False)
    if p.returncode != 0:
        raise Invalid('independent game search failed: ' + p.stderr.strip())
    words = p.stdout.split()
    if len(words) != 2 or words[0] not in ('D1', 'D2', 'N1', 'N2', 'S1', 'S2'):
        raise Invalid('invalid internal checker output')
    return words[0], int(words[1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--params', required=True, type=Path)
    parser.add_argument('--artifacts', required=True, type=Path)
    args = parser.parse_args()
    params = load(args.params)
    fields(params, {'graphs'}, 'params')
    if type(params['graphs']) is not list:
        raise Invalid('params.graphs must be a list')
    graphs = [decode(g, i) for i, g in enumerate(params['graphs'])]
    if not args.artifacts.is_dir() or args.artifacts.is_symlink():
        raise Invalid('artifact directory missing or symbolic link')
    names = {p.name for p in args.artifacts.iterdir()}
    if 'result.json' not in names:
        raise Invalid('missing file result.json')
    if names - {'result.json'}:
        raise Invalid('unknown artifact files: ' + ', '.join(sorted(names - {'result.json'})))
    result_path = args.artifacts / 'result.json'
    if result_path.is_symlink() or not result_path.is_file():
        raise Invalid('result.json must be a regular file, not a symbolic link')
    result = load(result_path)
    fields(result, {'value'}, 'result.json')
    value = result['value']
    if type(value) is not str:
        raise Invalid('value must be a string')
    if len(value) != 2 * len(graphs):
        raise Invalid('value length must be twice the number of graphs')
    for i in range(len(graphs)):
        if value[2*i] not in 'DNS':
            raise Invalid('graph ' + str(i) + ' class must be D, N or S')
        if value[2*i+1] not in '12':
            raise Invalid('graph ' + str(i) + ' total domination digit must be 1 or 2')
    failed = False
    with ThreadPoolExecutor(max_workers=8) as pool:
        for i, (computed, colouring) in enumerate(pool.map(compute, graphs)):
            claimed = value[2*i:2*i+2]
            if computed != claimed:
                failed = True
                if computed[0] != claimed[0]:
                    print('REJECT: graph ' + str(i) + ' game class is ' + computed[0] + ', not ' + claimed[0])
                if computed[1] != claimed[1]:
                    print('REJECT: graph ' + str(i) + ' total domination digit is ' + computed[1] + ', not ' + claimed[1])
                witness = {'index': i, 'graph6': params['graphs'][i], 'computed': computed, 'claimed': claimed}
                if colouring:
                    witness['partition'] = [[v for v in range(len(graphs[i])) if colouring >> v & 1],
                                            [v for v in range(len(graphs[i])) if not (colouring >> v & 1)]]
                print('WITNESS: ' + json.dumps(witness, separators=(',', ':')))
    if failed:
        return 1
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        print('REJECT: ' + str(exc).replace('\n', ' '))
        sys.exit(1)
