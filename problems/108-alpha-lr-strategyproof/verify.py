"""Exact independent enumeration checker for alpha-LR profitable misreports."""
import argparse
import itertools
import json
from pathlib import Path
import sys


TYPES = ((1, 0), (0, 1), (1, 1))


class Rejection(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Rejection(reason)


def reject_number(text):
    raise Rejection('non-integer JSON number: ' + text)


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'duplicate JSON field: ' + key)
        obj[key] = value
    return obj


def read_json(path):
    with path.open(encoding='utf-8') as stream:
        return json.load(stream, parse_float=reject_number,
                         parse_constant=reject_number, object_pairs_hook=unique_object)


def fields(obj, expected, label):
    require(type(obj) is dict, label + ' must be an object')
    missing = set(expected) - obj.keys()
    extra = obj.keys() - set(expected)
    require(not missing, label + ' missing fields: ' + ', '.join(sorted(missing)))
    require(not extra, label + ' unknown fields: ' + ', '.join(sorted(extra)))


def alphas(m, rule):
    return range(1, m) if rule == 'any' else ((m + 1) // 2,)


def mechanism(positions, types, alpha):
    # Sets consist of agent indices, not nodes. Both sides are nonempty
    # because the instance includes the two endpoints.
    sides = ({i for i, x in enumerate(positions) if x <= alpha},
             {i for i, x in enumerate(positions) if x > alpha})
    approvals = tuple({i for i, t in enumerate(types) if t[j]} for j in (0, 1))

    def median(side):
        lo = min(positions[i] for i in side)
        hi = max(positions[i] for i in side)
        a = (lo + hi) // 2
        b = (lo + hi + 1) // 2
        return a if abs(a - alpha) >= abs(b - alpha) else b

    for x in sides:
        for y in sides:
            if approvals[0] == x and approvals[1] == y:
                return (median(x), median(y))
    for j, approving in enumerate(approvals):
        # Empty approval sets explicitly choose L, not either side.
        choices = (0,) if not approving else (0, 1)
        for s in choices:
            if approving <= sides[s]:
                z = [0, 0]
                z[j] = median(sides[s])
                z[1 - j] = alpha + 1 if s == 0 else alpha
                return tuple(z)
    return (alpha, alpha + 1)


def cost(x, true_type, outcome):
    return sum(abs(x - z) for approved, z in zip(true_type, outcome) if approved)


def profitable(positions, types, alpha, agent, report):
    original = mechanism(positions, types, alpha)
    changed = list(types)
    changed[agent] = report
    reported = mechanism(positions, changed, alpha)
    return cost(positions[agent], types[agent], reported) < cost(
        positions[agent], types[agent], original)


def check_type(t, label):
    require(type(t) is list and len(t) == 2, label + ' must have two entries')
    require(all(type(v) is int for v in t), label + ' entries must be integers')
    require(tuple(t) in TYPES, label + ' must be a nonzero approval type')


def check_witness(w, params):
    fields(w, ('m', 'alpha', 'positions', 'types', 'agent', 'report'), 'witness')
    m, alpha = w['m'], w['alpha']
    require(type(m) is int and 2 <= m <= params['max_nodes'], 'witness m outside parameter range')
    require(type(alpha) is int and 1 <= alpha < m, 'alpha outside 1..m-1')
    require(alpha in alphas(m, params['alpha_rule']), 'alpha violates alpha_rule')
    positions, types = w['positions'], w['types']
    require(type(positions) is list, 'positions must be an array')
    require(2 <= len(positions) <= m, 'agent count must be between 2 and m')
    require(all(type(x) is int for x in positions), 'positions must be integers')
    require(all(1 <= x <= m for x in positions), 'position outside 1..m')
    require(all(a < b for a, b in zip(positions, positions[1:])), 'positions must be strictly increasing')
    require(positions[0] == 1 and positions[-1] == m, 'both endpoint agents are required')
    require(type(types) is list and len(types) == len(positions), 'types dimension must match positions')
    for i, t in enumerate(types):
        check_type(t, 'type at agent ' + str(i))
    agent = w['agent']
    require(type(agent) is int and 0 <= agent < len(positions), 'agent index outside positions')
    check_type(w['report'], 'report')
    require(w['report'] != types[agent], 'report must differ from true type')
    require(profitable(positions, types, alpha, agent, w['report']), 'misreport is not strictly profitable')


def find_witness(params):
    # No symmetry reductions: enumerate every occupied subset, every nonzero
    # type profile, every permitted alpha, and every unilateral alternate type.
    for m in range(2, params['max_nodes'] + 1):
        for mask in range(1 << (m - 2)):
            positions = [1] + [x for x in range(2, m) if mask & (1 << (x - 2))] + [m]
            for types in itertools.product(TYPES, repeat=len(positions)):
                for alpha in alphas(m, params['alpha_rule']):
                    original = mechanism(positions, types, alpha)
                    for agent, t in enumerate(types):
                        old_cost = cost(positions[agent], t, original)
                        for report in TYPES:
                            if report == t:
                                continue
                            changed = list(types)
                            changed[agent] = report
                            outcome = mechanism(positions, changed, alpha)
                            if cost(positions[agent], t, outcome) < old_cost:
                                return dict(m=m, alpha=alpha, positions=positions,
                                            types=[list(t) for t in types], agent=agent,
                                            report=list(report))
    return None


def verify(params_path, artifact_dir):
    params = read_json(params_path)
    fields(params, ('max_nodes', 'alpha_rule'), 'params')
    require(type(params['max_nodes']) is int and params['max_nodes'] >= 2,
            'max_nodes must be an integer at least 2')
    require(type(params['alpha_rule']) is str and params['alpha_rule'] in ('any', 'balanced'),
            'alpha_rule must be any or balanced')
    require(artifact_dir.is_dir(), 'artifacts must be a directory')
    entries = {p.name: p for p in artifact_dir.iterdir()}
    require('result.json' in entries, 'missing result.json')
    require(not entries['result.json'].is_symlink() and entries['result.json'].is_file(),
            'result.json must be a regular non-symlink file')
    result = read_json(entries['result.json'])
    fields(result, ('exists',), 'result')
    require(type(result['exists']) is bool, 'exists must be a boolean')
    expected = {'result.json', 'witness.json'} if result['exists'] else {'result.json'}
    require(not (expected - entries.keys()), 'missing artifact files: ' + ', '.join(sorted(expected - entries.keys())))
    require(not (entries.keys() - expected), 'unknown artifact files: ' + ', '.join(sorted(entries.keys() - expected)))
    if result['exists']:
        path = entries['witness.json']
        require(not path.is_symlink() and path.is_file(), 'witness.json must be a regular non-symlink file')
        check_witness(read_json(path), params)
    counterexample = find_witness(params)
    if counterexample is not None and not result['exists']:
        print('WITNESS: ' + json.dumps(counterexample, separators=(',', ':')))
        raise Rejection('exhaustive search found a profitable misreport, contradicting exists false')
    require((counterexample is not None) == result['exists'], 'independent enumeration disagrees with exists')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--params', type=Path, required=True)
    parser.add_argument('--artifacts', type=Path, required=True)
    args = parser.parse_args()
    try:
        verify(args.params, args.artifacts)
    except (Rejection, OSError, ValueError, RecursionError) as exc:
        print('REJECT: ' + ' '.join(str(exc).splitlines()))
        return 1
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
