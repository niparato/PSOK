"""Exact, independent finite search for the Leftmost counterexample problem."""
import argparse
import itertools
import json
import sys
from fractions import Fraction
from pathlib import Path


class Rejected(Exception):
    pass


def require(condition, reason):
    if not condition:
        raise Rejected(reason)


def no_decimal(text):
    raise Rejected('non-integer JSON number: ' + text)


def object_pairs(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'duplicate JSON field: ' + key)
        obj[key] = value
    return obj


def read_json(path):
    require(not path.is_symlink(), 'symlink is not an artifact file: ' + path.name)
    try:
        return json.loads(path.read_text(encoding='utf-8'), parse_float=no_decimal,
                          parse_constant=no_decimal, object_pairs_hook=object_pairs)
    except (OSError, UnicodeError, ValueError) as exc:
        raise Rejected('cannot read JSON ' + path.name + ': ' + str(exc)) from exc


def fields(obj, expected, label):
    require(type(obj) is dict, label + ' must be an object')
    missing = set(expected) - obj.keys()
    unknown = obj.keys() - set(expected)
    require(not missing, label + ' missing fields: ' + ', '.join(sorted(missing)))
    require(not unknown, label + ' unknown fields: ' + ', '.join(sorted(unknown)))


def rational(value, label):
    require(type(value) is str, label + ' must be a rational string')
    try:
        return Fraction(value)
    except (ValueError, ZeroDivisionError) as exc:
        raise Rejected(label + ' is not a rational number') from exc


def check_witness(obj, maximum, threshold):
    fields(obj, {'candidates', 'agents'}, 'witness')
    candidates = obj['candidates']
    require(type(candidates) is list, 'candidates must be a list')
    require(len(candidates) in (2, 3), 'candidate count must be 2 or 3')
    require(all(type(c) is int for c in candidates), 'candidates must be integers')
    require(len(set(candidates)) == len(candidates), 'candidates must be distinct')
    require(all(0 <= c <= 8 for c in candidates), 'candidate outside [0,8]')
    agents = obj['agents']
    require(type(agents) is list, 'agents must be a list')
    require(len(agents) >= 2, 'at least two agents are required')
    require(len(agents) <= maximum, 'agent count exceeds max_agents')
    parsed = []
    for i, agent in enumerate(agents):
        label = 'agent ' + str(i)
        fields(agent, {'position', 'approves'}, label)
        x = rational(agent['position'], label + ' position')
        require(0 <= x <= 8, label + ' position outside [0,8]')
        require((4 * x).denominator == 1, label + ' position is not a multiple of 1/4')
        approvals = agent['approves']
        require(type(approvals) is list and len(approvals) == 2,
                label + ' approves must have two entries')
        require(all(type(a) is int and a in (0, 1) for a in approvals),
                label + ' approval entries must be integer bits')
        require(any(approvals), label + ' must approve at least one facility')
        parsed.append((x, approvals))
    leftmost = []
    for j in range(2):
        supporters = [x for x, a in parsed if a[j]]
        require(bool(supporters), 'facility ' + str(j + 1) + ' has no approvers')
        left = min(supporters)
        distance = min(abs(left - c) for c in candidates)
        closest = [c for c in candidates if abs(left - c) == distance]
        require(len(closest) == 1, 'facility ' + str(j + 1) + ' leftmost closest candidate is tied')
        leftmost.append(closest[0])

    def mc(pair):
        return max(sum((abs(x - pair[j]) for j in range(2) if a[j]), Fraction(0))
                   for x, a in parsed)

    mechanism = mc(leftmost)
    optimum = min(mc(pair) for pair in itertools.product(candidates, repeat=2))
    require(mechanism > threshold * optimum,
            'strict threshold inequality fails: MC=' + str(mechanism) + ', OPT=' + str(optimum))
    return mechanism, optimum


# Agent type index: 3*x + mask-1, with quarter-coordinate x in 0..32
# and nonempty approval bitmask mask in 1..3.
TYPES = [(x, mask) for x in range(33) for mask in (1, 2, 3)]


def instance(candidates, indices):
    indices = sorted(set(indices))
    if len(indices) == 1:
        indices *= 2  # co-located identical agents are expressly allowed
    return {'candidates': list(candidates),
            'agents': [{'position': str(Fraction(TYPES[i][0], 4)),
                        'approves': [int(bool(TYPES[i][1] & 1)),
                                     int(bool(TYPES[i][1] & 2))]}
                       for i in indices]}


def first_index(bits):
    return (bits & -bits).bit_length() - 1


def exhaustive_search(maximum, threshold):
    """Enumerate C, leftmost positions, comparison pairs, and cost bounds.

    Bitsets implement an exhaustive three-role cover search, not a heuristic.
    See NOTES.txt for the correspondence to every instance, including N > 3.
    """
    if maximum < 2:
        return None
    if threshold < 1:
        # Both agents independently prefer candidate 0: MC = OPT = 1/4.
        return instance((0, 1), (3, 4))

    position_roles = [[0] * 33 for _ in range(2)]
    lower_bounds = [[0] * 33 for _ in range(2)]
    for j in range(2):
        bit = 1 << j
        for left in range(33):
            position_roles[j][left] = sum(1 << i for i, (x, m) in enumerate(TYPES)
                                          if x == left and m & bit)
            lower_bounds[j][left] = sum(1 << i for i, (x, m) in enumerate(TYPES)
                                        if not (m & bit) or x >= left)

    num, den = threshold.numerator, threshold.denominator
    # All costs hereafter are integer quarter-units, in [0,64].
    for size in (2, 3):
        for candidates in itertools.combinations(range(9), size):
            scaled = [4 * c for c in candidates]
            nearest = []
            for x in range(33):
                distances = [abs(x - c) for c in scaled]
                best = min(distances)
                nearest.append(distances.index(best) if distances.count(best) == 1 else -1)
            pairs = list(itertools.product(range(size), repeat=2))
            costs = [[(abs(x - scaled[a]) if m & 1 else 0) +
                      (abs(x - scaled[b]) if m & 2 else 0)
                      for x, m in TYPES] for a, b in pairs]
            # For each comparison pair v, all possible bounds B and the types
            # with cost_v <= B. Only actual costs are needed: MC(v) is one.
            low_tables = []
            for row in costs:
                groups = {}
                for i, cost in enumerate(row):
                    groups[cost] = groups.get(cost, 0) | (1 << i)
                cumulative = 0
                table = []
                for bound in sorted(groups):
                    cumulative |= groups[bound]
                    table.append((bound, cumulative))
                low_tables.append(table)
            # high[w][B]: types whose cost at the Leftmost pair w exceeds T*B.
            high = []
            for row in costs:
                high.append([sum(1 << i for i, cost in enumerate(row)
                                 if cost * den > num * bound)
                             for bound in range(65)])

            valid_lefts = [x for x in range(33) if nearest[x] >= 0]
            for l1 in valid_lefts:
                for l2 in valid_lefts:
                    allowed = lower_bounds[0][l1] & lower_bounds[1][l2]
                    role1 = position_roles[0][l1] & allowed
                    role2 = position_roles[1][l2] & allowed
                    if not role1 or not role2:
                        continue
                    w = nearest[l1] * size + nearest[l2]
                    high_w = high[w]
                    for table in low_tables:
                        for bound, low in table:
                            if not high_w[bound]:
                                break  # larger bounds also have no high-cost type
                            eligible = allowed & low
                            r1 = eligible & role1
                            if not r1:
                                continue
                            r2 = eligible & role2
                            if not r2:
                                continue
                            r3 = eligible & high_w[bound]
                            if not r3:
                                continue
                            if maximum >= 3:
                                chosen = [first_index(r1), first_index(r2), first_index(r3)]
                            elif r1 & r2:
                                chosen = [first_index(r1 & r2), first_index(r3)]
                            elif r1 & r3:
                                chosen = [first_index(r1 & r3), first_index(r2)]
                            elif r2 & r3:
                                chosen = [first_index(r2 & r3), first_index(r1)]
                            else:
                                continue
                            return instance(candidates, chosen)
    return None


class Arguments(argparse.ArgumentParser):
    def error(self, message):
        raise Rejected('arguments: ' + message)


def main():
    parser = Arguments()
    parser.add_argument('--params', required=True)
    parser.add_argument('--artifacts', required=True)
    args = parser.parse_args()
    params = read_json(Path(args.params))
    fields(params, {'max_agents', 'threshold'}, 'params')
    maximum = params['max_agents']
    require(type(maximum) is int, 'max_agents must be an integer')
    threshold = rational(params['threshold'], 'threshold')
    directory = Path(args.artifacts)
    require(directory.is_dir() and not directory.is_symlink(), 'artifacts must be a regular directory')
    entries = {p.name: p for p in directory.iterdir()}
    require('result.json' in entries, 'missing file result.json')
    require(entries['result.json'].is_file(), 'result.json must be a file')
    result = read_json(entries['result.json'])
    fields(result, {'exists'}, 'result')
    require(type(result['exists']) is bool, 'exists must be a boolean')
    expected = {'result.json', 'witness.json'} if result['exists'] else {'result.json'}
    require(not (entries.keys() - expected), 'unknown artifact files: ' + ', '.join(sorted(entries.keys() - expected)))
    require(not (expected - entries.keys()), 'missing artifact files: ' + ', '.join(sorted(expected - entries.keys())))
    if result['exists']:
        require(entries['witness.json'].is_file(), 'witness.json must be a file')
        check_witness(read_json(entries['witness.json']), maximum, threshold)
    found = exhaustive_search(maximum, threshold)
    if found is not None:
        check_witness(found, maximum, threshold)  # independent Fraction recomputation
        if not result['exists']:
            print('REJECT: exists false is refuted by an instance in the stated space')
            print('WITNESS: ' + json.dumps(found, separators=(',', ':')))
            return 1
    else:
        require(not result['exists'], 'exhaustive search found no instance for exists true')
    print('VERIFIED: PASS')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (Rejected, OSError, UnicodeError, ValueError) as exc:
        print('REJECT: ' + str(exc).replace('\n', ' ').replace('\r', ' '))
        sys.exit(1)
