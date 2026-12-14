"""Independent finite checks of SOLUTION.md (standard library, Python 3.12).

Only the four exposition files were used. Unlike the described uniform grid,
we subdivide a normalized triangle adaptively into dyadic rectangles, with
integer outward bounds at scale 2**40. Both inequalities are homogeneous and
symmetric: scaling lengths scales (L) by the inverse square root and (1) by
the square root, so sort the relevant roots and set the largest to 2**20.
The closed triangle includes zero-root limits; its positive interior therefore
covers every positive triple, including ties, after rescaling.

The merger experiment builds actual cyclic occupancy tables, aggregating ALL
ordered hash-pair histories by their resulting table with integer weights.
Implementation histories are aggregated by both ordered tables, forgetting
only key names and the order of a pair once its initial choice is recorded.
Identical descriptors retain their relative order, so they can be relabeled
by occurrence. This is exact state compression, not random sampling. We stop
at one free slot (a full table has no terminating free slot in this model).
The ranges differ from the described checker: merger n=2..8; implementations
n=2..6, including one-free-slot states and the effective-hash correction.
No asymptotic theorem is inferred from these finite experiments.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction as Q
from math import factorial, isqrt


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def ceildiv(a, b):
    return -(-a // b)


S = 1 << 40
D = 1 << 20


def kernel(kind, x, z):
    """Outward integer bounds for S*K or S*G at root coordinates.

    isqrt gives r <= S*sqrt(x*x+z*z) < r+1. Replacing a
    denominator by r+1 gives a lower quotient and by r an upper
    quotient; final floor/ceiling is outward. All numerators are >=0.
    """
    r = isqrt((x*x + z*z)*S*S)
    if kind == 'L':
        if not z:
            return 0, 0
        num = 2*z*z*S*S
        return num // (S*(x+z)+r+1), ceildiv(num, S*(x+z)+r)
    if not x:
        return 0, 0
    num = x*x*S*S
    return (num // (r+1+z*S) + num // (r+1+x*S),
            ceildiv(num, r+z*S) + ceildiv(num, r+x*S))


def cell_bound(kind, box):
    """Endpoint mixture bounds, with roots x<=y<=D.

    K decreases in its first inverse root and increases in the second:
    K=2z/(x/z+1+sqrt((x/z)**2+1)). For the former monotonicity use
    its original positive denominator. G increases in the length a:
    derivative of its numerator is (3/2)(sqrt(a+b)-sqrt(a))>0.
    Its rationalized expression decreases with b in both denominators.
    Thus each mixture component has the indicated endpoint bound.
    In (L) the probability on the larger component is >=lo_small**2 /
    (2*hi_large**2). In (1) it is <=min(1/2,hi_small**2 /
    (2*lo_large**2)). Maximize a linear mixture over that interval.
    """
    xl, xh, yl, yh = box
    intervals = ((xl, xh), (yl, yh), (D, D))
    total = 0
    for i, j, k in ((0, 1, 2), (0, 2, 1), (1, 2, 0)):
        lo, hi = intervals[i]
        low, high = intervals[j]
        z = intervals[k][0]
        if kind == 'L':
            base = kernel(kind, high, z)[0]
            other = kernel(kind, hi, z)[0]
            require(other >= base, 'K endpoint monotonicity')
            total += base + (other-base)*lo*lo // (2*high*high)
        else:
            base = kernel(kind, hi, z)[1]
            other = kernel(kind, high, z)[1]
            pn, pd = (1, 2) if hi >= low else (hi*hi, 2*low*low)
            total += base + ceildiv(max(0, other-base)*pn, pd)
    return total


def certificate(kind, constant):
    # A rigorous point test also produces an explicit counterexample for a
    # bad constant; it is the same test in normal and mutation modes.
    low, high = kernel(kind, 1, 1)
    if kind == 'L':
        require(high*constant.denominator >= constant.numerator*S,
                f'{kind}: counterexample a=b=c=1; value <= {Q(high,S)} < {constant}')
    else:
        require(low*constant.denominator <= constant.numerator*S,
                f'{kind}: counterexample a=b=c=1; value >= {Q(low,S)} > {constant}')
    pending = [(0, D, 0, D)]
    leaves = splits = 0
    depth = 0
    while pending:
        box = pending.pop()
        xl, xh, yl, yh = box
        bound = cell_bound(kind, box)
        rhs = S*((xh+yh+D) if kind == 'L' else (xl+yl+D))
        passes = (bound*constant.denominator >= constant.numerator*rhs
                  if kind == 'L' else
                  bound*constant.denominator <= constant.numerator*rhs)
        if passes:
            leaves += 1
            depth = max(depth, 20-(xh-xl).bit_length()+1)
            continue
        require(xh-xl > 1 and yh-yl > 1, f'{kind}: unresolved cell {box}')
        xm, ym = (xl+xh)//2, (yl+yh)//2
        splits += 1
        for a, b in ((xl, xm), (xm, xh)):
            for c, d in ((yl, ym), (ym, yh)):
                # Drop only the empty interior strictly below x=y.
                # Its diagonal boundary is in an adjacent retained cell.
                if a < d:
                    pending.append((a, b, c, d))
    name = '(1)' if kind == 'U' else kind
    print(f'{name}: certified {leaves} adaptive cells, {splits} splits, maximum depth {depth}')
    return leaves


def geometry(mask, n):
    """For each slot: terminating free slot, distance, run length."""
    empty = [i for i in range(n) if not (mask >> i) & 1]
    runs = {}
    for e in empty:
        p = (e-1) % n
        while (mask >> p) & 1:
            p = (p-1) % n
        runs[e] = (e-p) % n or n
    ends, distances, sizes = [], [], []
    for q in range(n):
        e = q
        d = 0
        while (mask >> e) & 1:
            e = (e+1) % n
            d += 1
        ends.append(e)
        distances.append(d)
        sizes.append(runs[e])
    return empty, runs, ends, distances, sizes


def merger(wrong=False):
    table_count = transitions = histories = comparisons = order_checks = 0
    for n in range(2, 9):
        states = {0: 1}
        for depth in range(n-1):
            observed = defaultdict(Counter)
            bag_weights = Counter()
            cyclic_orders = defaultdict(Counter)
            following = Counter()
            for mask, weight in states.items():
                empty, runs, ends, dist, sizes = geometry(mask, n)
                bag = tuple(sorted(runs.values()))
                bag_weights[bag] += weight
                # Root at EVERY run, not at the least-numbered free slot:
                # the latter would bias the cyclic-order experiment.
                for root in empty:
                    ordered = sorted(empty, key=lambda e: (e-root) % n)
                    cyclic_orders[bag][tuple(runs[e] for e in ordered)] += weight
                table_count += 1
                for a in range(n):
                    for b in range(n):
                        h = a if dist[a] <= dist[b] else b
                        e = ends[h]
                        successor = min(empty, key=lambda f: (f-e) % n or n)
                        pair = tuple(sorted((sizes[a], sizes[b])))
                        observed[bag][pair + (sizes[h], runs[successor])] += weight
                        following[mask | (1 << e)] += weight
                        transitions += 1
            for bag, weight in bag_weights.items():
                multiplicity = Counter(bag)
                expected = defaultdict(Q)
                k = len(bag)
                words = factorial(k)
                for count in multiplicity.values():
                    words //= factorial(count)
                require(len(cyclic_orders[bag]) == words,
                        f'missing cyclic orders n={n}, bag={bag}')
                for order, count in cyclic_orders[bag].items():
                    order_checks += 1
                    require(count*words == weight*k,
                            f'nonuniform cyclic order n={n}, bag={bag}, order={order}: '
                            f'expected {Q(weight*k,words)}, found {count}')
                # To distinguish equal-size runs, randomly permute the initial
                # singleton labels independently of every hash. Conditional on
                # any partition into labeled runs, each compatible cyclic order
                # has the same number (product of size factorials) of label
                # assignments. The exhaustive length-order test above therefore
                # also checks uniform order of DISTINCT run identities. The
                # winner kernel uses lengths/offsets only, so revealing its
                # identity leaves each of its k-1 successors equally likely.
                for s in multiplicity:
                    for t in multiplicity:
                        candidate = Q(multiplicity[s]*s*multiplicity[t]*t, n*n)
                        small, large = sorted((s, t))
                        p = Q(small, large if wrong else 2*large)
                        for winner, chance in ((small, 1-p), (large, p)):
                            for successor, count in multiplicity.items():
                                value = (weight*n*n*candidate*chance *
                                         Q(count-(successor == winner), k-1))
                                expected[(small, large, winner, successor)] += value
                keys = observed[bag].keys() | expected.keys()
                for event in sorted(keys):
                    comparisons += 1
                    require(observed[bag][event] == expected[event],
                            f'merger n={n}, depth={depth}, bag={bag}, '
                            f'(candidate sizes,winner,successor)={event}: '
                            f'expected {expected[event]}, found {observed[bag][event]}')
            states = following
            require(sum(states.values()) == n**(2*(depth+1)), 'lost merger histories')
        histories += sum(states.values())
    print(f'merger n=2..8: {table_count} weighted tables, {transitions} pair transitions, '
          f'{comparisons} exact bag events, {order_checks} cyclic orders, {histories} terminal histories')


# A descriptor is (smaller hash, larger hash, initial chosen hash).
# None is the free-slot marker. Descriptors with identical hashes/choice
# stay in stable relative order in both carry scans, hence occurrence labels
# represent distinct keys without retaining their original names.
def coordinate(q, r, n):
    return (q-r) % n


def effective(desc, pos, r, n):
    p = coordinate(pos, r, n)
    reachable = [coordinate(h, r, n) for h in desc[:2]
                 if coordinate(h, r, n) <= p]
    require(bool(reachable), f'unreachable key {desc} at {pos}, run start {r}')
    return max(reachable)


def insert(table, pair, use_effective):
    n = len(table)
    mask = sum(1 << i for i, v in enumerate(table) if v is not None)
    empty, runs, ends, dist, _ = geometry(mask, n)
    a, b = pair
    h = a if dist[a] <= dist[b] else b
    e = ends[h]
    r = (e-runs[e]+1) % n
    carried = (min(a, b), max(a, b), h)
    pos = h
    while pos != e:
        old = table[pos]
        newhash = (effective(carried, pos, r, n) if use_effective
                   else coordinate(carried[2], r, n))
        oldhash = (effective(old, pos, r, n) if use_effective
                   else coordinate(old[2], r, n))
        if newhash < oldhash:
            table[pos], carried = carried, old
        pos = (pos+1) % n
    table[e] = carried
    return h


def labeled(table, empty, runs):
    labels = [None]*len(table)
    for e in empty:
        r = (e-runs[e]+1) % len(table)
        count = Counter()
        for j in range(runs[e]-1):
            pos = (r+j) % len(table)
            desc = table[pos]
            labels[pos] = (desc, count[desc])
            count[desc] += 1
    return labels


def scan(table, labels, q, use_effective, target=None):
    n = len(table)
    mask = sum(1 << i for i, v in enumerate(table) if v is not None)
    _, runs, ends, _, _ = geometry(mask, n)
    e = ends[q]
    r = (e-runs[e]+1) % n
    pos, probes = q, 0
    while True:
        probes += 1
        desc = table[pos]
        if desc is None:
            return probes, False
        if target is not None and labels[pos] == target:
            return probes, True
        hh = (effective(desc, pos, r, n) if use_effective
              else coordinate(desc[2], r, n))
        if hh > coordinate(q, r, n):
            return probes, False
        pos = (pos+1) % n
        require(probes <= n, 'query failed to terminate')


def verify_tables(ideal, actual):
    n = len(ideal)
    mask = sum(1 << i for i, v in enumerate(ideal) if v is not None)
    require(tuple(v is None for v in ideal) == tuple(v is None for v in actual),
            f'occupancy mismatch {ideal} / {actual}')
    empty, runs, _, _, _ = geometry(mask, n)
    ilabel = labeled(ideal, empty, runs)
    alabel = labeled(actual, empty, runs)
    for e in empty:
        r = (e-runs[e]+1) % n
        positions = [(r+j) % n for j in range(runs[e]-1)]
        require(Counter(ideal[p] for p in positions) == Counter(actual[p] for p in positions),
                f'run key/initial-choice mismatch {ideal} / {actual}')
        ih = [coordinate(ideal[p][2], r, n) for p in positions]
        ah = [effective(actual[p], p, r, n) for p in positions]
        require(ih == sorted(ih), f'ideal ordering {ideal}')
        require(ah == sorted(ah), f'effective ordering {actual}')
        wi = sum(coordinate(p, r, n)-coordinate(ideal[p][2], r, n) for p in positions)
        wa = sum(coordinate(p, r, n)-coordinate(actual[p][2], r, n) for p in positions)
        require(all(coordinate(table[p][2], r, n) <= coordinate(p, r, n)
                    for table in (ideal, actual) for p in positions),
                f'initial hash crosses a free slot: {ideal} / {actual}')
        require(wi == wa, f'W mismatch expected {wi}, found {wa}: {ideal} / {actual}')
    for q in range(n):
        si = scan(ideal, ilabel, q, False)[0]
        sa = scan(actual, alabel, q, True)[0]
        require(sa <= si, f'scan q={q}: effective {sa} > ideal {si}; {ideal} / {actual}')
    for target in (v for v in alabel if v is not None):
        a, b, _ = target[0]
        require(any(scan(actual, alabel, q, True, target)[1] for q in (a, b)),
                f'key not found {target}: {actual}')
    return n, len(ideal)-len(empty)


def implementations():
    tables = transitions = starts = keys = histories = 0
    for n in range(2, 7):
        zero = (None,)*n
        states = {(zero, zero): 1}
        for depth in range(n-1):
            following = Counter()
            for (ideal, actual), weight in states.items():
                for a in range(n):
                    for b in range(n):
                        it, at = list(ideal), list(actual)
                        hi = insert(it, (a, b), False)
                        ha = insert(at, (a, b), True)
                        require(hi == ha, f'initial choice mismatch n={n}, pair={(a,b)}')
                        state = (tuple(it), tuple(at))
                        following[state] += weight
                        transitions += 1
            for ideal, actual in following:
                qs, ks = verify_tables(ideal, actual)
                tables += 1
                starts += qs
                keys += ks
            states = following
            require(sum(states.values()) == n**(2*(depth+1)), 'lost implementation histories')
        histories += sum(states.values())
    print(f'effective implementation n=2..6: {tables} paired tables, {transitions} transitions, '
          f'{starts} query starts, {keys} present-key queries, {histories} terminal histories')


def ambiguity_failure(wrong=False):
    pairs = [(0, 3), (1, 5)] + [(7, 7)]*4
    it, at = [None]*8, [None]*8
    for pair in pairs:
        insert(it, pair, False)
        insert(at, pair, not wrong)
    mask = sum(1 << i for i, v in enumerate(it) if v is not None)
    empty, runs, _, _, _ = geometry(mask, 8)
    labels = labeled(it, empty, runs)
    target = ((1, 5, 1), 0)
    found = any(scan(it, labels, q, True, target)[1] for q in (1, 5))
    require(it[3] == (0, 3, 0) and it[4] == (1, 5, 1),
            f'failure example positions differ: {it}')
    require(not found, 'query-only ambiguity did not reproduce failure')
    actual_labels = labeled(at, empty, runs)
    actual_found = any(scan(at, actual_labels, q, True, target)[1] for q in (1, 5))
    require(actual_found, f'query-only ambiguity: n=8, pairs={pairs}, key=1, '
            f'expected found, found absent; actual table={at}')
    verify_tables(it, at)
    print('ambiguity example n=8: fixed ordering misses key 1; effective ordering finds all 6 keys')


def constants():
    lam, alpha = Q(11,20), Q(5,6)
    insertion_exp = 2*lam
    beta = 2*alpha
    small_run = 2*Q(1,8)
    fast = small_run+Q(1,8)
    joint = 1-2*fast
    lower_denom = 64*8 / joint
    moment = 2*(4+6+4)
    variance = 4*(2+2)
    winner = 1+Q(1,2)
    phi_drift = 2*winner*2
    phi = Q(4)
    insertion_upper = 4*2*phi
    query_coefficient = 2*2*(phi+2)
    query_upper = query_coefficient/(beta-1)
    require((insertion_exp, beta) == (Q(11,10), Q(5,3)), 'moment exponents')
    require((small_run, fast, joint) == (Q(1,4), Q(3,8), Q(1,4)), 'lower probability chain')
    require(lower_denom == 2048, 'insertion lower denominator')
    require(moment == 28 and variance == 16, 'moment/variance factors')
    require(phi*beta >= phi_drift and phi_drift == 6, 'Phi induction coefficient')
    require(insertion_upper == 32 and query_upper == 36, 'upper cost factors')
    # 2**(11/10)<=4 follows by tenth powers, all nonnegative.
    require(2**11 <= 4**10, 'dyadic weakening')
    displacement_denom = lower_denom*4
    query_lower_denom = displacement_denom*4
    require(query_lower_denom == 32768 and insertion_exp-1 == Q(1,10), 'query lower chain')
    # max(1,z-3)>=z/4: on [0,4] use 1, on [4,infinity) use z-3.
    require(1 == Q(4,4) and 1-Q(1,4) == Q(3,4), 'query piecewise slopes')
    print('constants: 11/10, 5/3, 28, 16, 6, 32, 2048, 8192, 32768, 36 recomputed exactly')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mutate', action='store_true')
    args = parser.parse_args()
    if args.mutate:
        variants = [
            ('L constant 3/5', lambda: certificate('L', Q(3,5))),
            ('(1) constant 4/5', lambda: certificate('U', Q(4,5))),
            ('merger probability s/t', lambda: merger(True)),
            ('fixed ordering, query-only ambiguity', lambda: ambiguity_failure(True)),
        ]
        for name, test in variants:
            try:
                test()
            except RuntimeError as exc:
                print(f'CAUGHT {name}: {exc}')
            else:
                raise RuntimeError(f'mutation survived: {name}')
        print('all 4 mutations caught; deliberate nonzero exit')
        return 1
    certificate('L', Q(11,20))
    certificate('U', Q(5,6))
    constants()
    merger()
    implementations()
    ambiguity_failure()
    print('PASS: all independent checks')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
