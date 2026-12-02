"""Independent exact audit of PROOF.md, using payoff-space Definitions 1.2--1.4.

No solver/checker imports. Constants below transcribe the claimed object, not
results of tools/check.py. Events are found by exhausting all unilateral rivals;
the return characteristic polynomial is recomputed by Newton's trace identities.
The infinite-time argument is audited in REVIEW.md, not replaced by simulation.
"""
from fractions import Fraction as Q
from itertools import product


A = tuple(tuple(map(Q, row.split())) for row in (
    '-4 -7 2', '2 -4 -7', '-7 2 -4', '-1 -11/2 -97/64'))
B = tuple(tuple(map(Q, row.split())) for row in (
    '2 -7 -4', '-4 2 -7', '-7 -4 2', '-1 -5/2 -11/2'))
CYCLE = ((0, 0), (3, 0), (1, 0), (1, 1), (2, 1), (2, 2), (0, 2))
START = tuple(map(Q, '0 -6 -3 -9/4 -2 -5 -2'.split()))
TIMES = tuple(map(Q, '3/4 1/2 7/4 4 8 16 32'.split()))
ENDS = tuple(tuple(map(Q, row.split())) for row in (
    '-3 -9/2 -33/4 -3 -1/2 -41/4 -5',
    '-5 -7/2 -47/4 -7/2 -1 -23/2 -31/4',
    '-12 0 -24 -21/4 -8 -8 -20',
    '-40 -16 -16 -109/4 -24 0 -48',
    '-96 -48 0 -285/4 -80 -32 -32',
    '-64 -160 -64 -191/2 -192 -96 0',
    '0 -384 -192 -144 -128 -320 -128'))
DIM = 7
I = tuple(tuple(Q(r == c) for c in range(DIM)) for r in range(DIM))
GROUPS = (tuple(range(4)), tuple(range(4, 7)))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Q(0))


def apply(m, x):
    return tuple(dot(row, x) for row in m)


def multiply(a, b):
    return tuple(tuple(dot(row, col) for col in zip(*b)) for row in a)


def subtract(a, b):
    return tuple(tuple(x - y for x, y in zip(ar, br)) for ar, br in zip(a, b))


def scale(m, factor):
    return tuple(tuple(factor * z for z in row) for row in m)


def row_times(row, m):
    return tuple(dot(row, col) for col in zip(*m))


def poly_product(a, b):
    out = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def poly_value(coeffs, x):
    value = Q(0)
    for c in reversed(coeffs):
        value = value * x + c
    return value


def polynomial_matrix(coeffs, m):
    result = scale(I, Q(0))
    for c in reversed(coeffs):
        result = multiply(result, m)
        result = tuple(tuple(z + c * I[r][s] for s, z in enumerate(row))
                       for r, row in enumerate(result))
    return result


def velocity(profile):
    # Definition 1.2: each action earns its payoff against the opponent's argmax.
    r, c = profile
    return tuple(A[action][c] for action in range(4)) + B[r]


def selected(scores):
    # Exhaust all twelve pure profiles, not just the proposed itinerary.
    return {(r, c) for r, c in product(range(4), range(3))
            if all(scores[r] >= scores[k] for k in range(4))
            and all(scores[4 + c] >= scores[4 + k] for k in range(3))}


def audit():
    require(len(set(CYCLE)) == 7, 'cycle is not simple')
    # Rebuild the entire strict-improvement graph (including shortcut arcs).
    graph = set()
    for r, c in product(range(4), range(3)):
        for s in range(4):
            if A[s][c] > A[r][c]:
                graph.add(((r, c), (s, c)))
        for d in range(3):
            if B[r][d] > B[r][c]:
                graph.add(((r, c), (r, d)))
    switchers = []
    forms = []
    prefix = I
    scores = START
    zero = (Q(0),) * DIM
    for k, p in enumerate(CYCLE):
        previous = CYCLE[k - 1]
        following = CYCLE[(k + 1) % len(CYCLE)]
        changed = [player for player in (0, 1) if p[player] != following[player]]
        require(len(changed) == 1 and (p, following) in graph,
                f'not a strict unilateral improvement: {p} -> {following}')
        player = changed[0]
        switchers.append(player)
        old = p[player] + (4 if player else 0)
        new = following[player] + (4 if player else 0)
        u = velocity(p)
        require(selected(scores) == {previous, p}, f'entry maximizers at {p}')

        # Brute-force the first event among every alternative of both players.
        candidates = []
        for who, group in enumerate(GROUPS):
            chosen = p[who] + (4 if who else 0)
            for rival in group:
                if rival == chosen:
                    continue
                gap = scores[chosen] - scores[rival]
                require(gap >= 0, 'played action not maximal at entry')
                relative = u[rival] - u[chosen]
                if gap == 0:
                    require(relative < 0, 'entry tie can persist or reverse')
                if relative > 0:
                    candidates.append((gap / relative, who, rival))
        require(bool(candidates), 'no next event')
        duration = min(item[0] for item in candidates)
        winners = [(who, rival) for t, who, rival in candidates if t == duration]
        require(duration == TIMES[k] and duration > 0, f'duration at {p}')
        require(winners == [(player, new)], f'simultaneous/wrong event at {p}')
        end = tuple(z + duration * speed for z, speed in zip(scores, u))
        require(end == ENDS[k], f'tabulated endpoint at {p}')
        require(selected(end) == {p, following}, f'exit maximizers at {p}')
        for numerator in (1, 2, 3):
            inner = tuple(z + duration * Q(numerator, 4) * speed
                          for z, speed in zip(scores, u))
            require(selected(inner) == {p}, f'interior maximizers at {p}')
        require(sum(u[:3]) == -9 and sum(scores[:3]) <= -9,
                'nonzero-path certificate failed')

        # Solve the next tie symbolically, retaining every score coordinate.
        denominator = u[new] - u[old]
        require(denominator > 0, 'nontransverse exit')
        time_row = tuple((prefix[old][j] - prefix[new][j]) / denominator
                         for j in range(DIM))
        after = tuple(tuple(prefix[i][j] + u[i] * time_row[j]
                            for j in range(DIM)) for i in range(DIM))
        require(apply(after, START) == end, 'symbolic event disagrees')
        forms.append(time_row)
        for boundary, neighbor in ((prefix, previous), (after, following)):
            for who, group in enumerate(GROUPS):
                chosen = p[who] + (4 if who else 0)
                tied = neighbor[who] + (4 if who else 0)
                for rival in group:
                    if rival == chosen:
                        continue
                    margin = tuple(a - b for a, b in zip(boundary[chosen], boundary[rival]))
                    if rival == tied:
                        # Verify the omitted tie really is an identity on H.
                        restricted = margin[:4] + (margin[4] + margin[6], margin[5])
                        require(not any(restricted), 'omitted tie is not forced on H')
                    else:
                        require(dot(margin, START) > 0, 'missing strict boundary gap')
                        forms.append(margin)
        # Every gap is affine, nonnegative at both ends, and not zero at both.
        for who, group in enumerate(GROUPS):
            chosen = p[who] + (4 if who else 0)
            for rival in group:
                if rival != chosen:
                    g0, g1 = scores[chosen] - scores[rival], end[chosen] - end[rival]
                    require(g0 >= 0 and g1 >= 0 and g0 + g1 > 0,
                            'interior strictness does not follow by affinity')
        prefix, scores = after, end

    require(any(switchers[k] == switchers[(k + 1) % 7] for k in range(7)),
            'cycle actually alternates')
    require(scores == tuple(64 * z for z in START), 'wrong return scaling')
    M = prefix
    require(M[4] == M[6], 'return image is not in H')
    print(f'PASS: {len(graph)} strict graph arcs; all 7 events, 35 rival gaps,')
    print(f'      endpoints and durations; switchers={switchers}; Mv=64v.')

    # Newton identities recover the whole characteristic polynomial, not just
    # sampled determinant values. All divisions here are rational divisions.
    powers = [I]
    for _ in range(DIM):
        powers.append(multiply(powers[-1], M))
    traces = [sum(powers[k][j][j] for j in range(DIM)) for k in range(DIM + 1)]
    descending = [Q(1)]
    for k in range(1, DIM + 1):
        descending.append(-sum(descending[k - j] * traces[j]
                               for j in range(1, k + 1)) / Q(k))
    characteristic = list(reversed(descending))
    expected = [Q(0), Q(1)]
    for _ in range(3):
        expected = poly_product(expected, [Q(-1), Q(1)])
    expected = poly_product(expected, [Q(-64), Q(1)])
    expected = poly_product(expected, [Q(1, 64), Q(-9, 64), Q(1)])
    require(characteristic == expected, 'incorrect characteristic polynomial')
    require(polynomial_matrix(characteristic, M) == scale(I, Q(0)), 'Cayley-Hamilton')
    samples = tuple(map(Q, ('0', '0', '-7409/16', '-50325/4', '-400545/4',
                            '-459020', '-24479625/16', '-16558101/4')))
    require(tuple(poly_value(characteristic, Q(k)) for k in range(8)) == samples,
            'incorrect determinant certificate')
    derivative = [Q(k) * characteristic[k] for k in range(1, DIM + 1)]
    require(poly_value(derivative, Q(64)) != 0, '64 is not simple')

    N = scale(M, Q(1, 64))
    q = [Q(0), Q(1)]
    for _ in range(3):
        q = poly_product(q, [Q(-1, 64), Q(1)])
    q = poly_product(q, [Q(1, 64**3), Q(-9, 64**2), Q(1)])
    require(multiply(polynomial_matrix(q, N), subtract(N, I)) == scale(I, Q(0)),
            'claimed difference recurrence fails')
    coefficient_sum = sum(abs(z) for z in q[:-1])
    bound = (1 + Q(1, 64))**3 * (1 + Q(9, 64**2) + Q(1, 64**3)) - 1
    require(q[-1] == 1 and coefficient_sum <= bound < Q(1, 2), 'recurrence bound')
    require(Q(6) / (1 - Q(1, 2)) == 12, 'block summability constant')
    require(Q(1, 2) - Q(12, 64) > Q(1, 4), 'positivity telescoping bound')
    print('PASS: characteristic z(z-1)^3(z-64)(z^2-9z/64+1/64);')
    print(f'      order-six recurrence; coefficient sum={coefficient_sum} < 1/2.')

    # Certify the entire claimed six-dimensional section box analytically.
    # For perturbations in H, the c0 and c2 coefficients must be combined.
    radius = Q(1, 4096)
    def variation(row):
        return radius * sum(abs(z) for z in row[:4] + (row[4] + row[6], row[5]))

    differences = []
    power = I
    for _ in range(6):
        differences.append(multiply(subtract(N, I), power))
        power = multiply(power, N)
    require(all(dot(g, START) > 0 for g in forms), 'V does not contain v')
    for g in forms:
        base = dot(g, START)
        require(base - variation(g) > base / 2, 'box violates initial margin')
        for difference in differences:
            row = row_times(g, difference)
            require(dot(row, START) == 0, 'v not fixed by normalized return')
            require(variation(row) < base / 64, 'box violates difference margin')
    # Also explicitly enumerate every corner as a second check of the bounds.
    corners = 0
    for bits in product((0, 1), repeat=6):
        perturb = tuple(radius * (2 * bit - 1) for bit in bits)
        point = tuple(START[j] + perturb[j] for j in range(6)) + (START[6] + perturb[4],)
        for g in forms:
            base = dot(g, START)
            require(dot(g, point) > base / 2, 'corner fails V')
            for difference in differences:
                require(abs(dot(row_times(g, difference), point)) < base / 64,
                        'corner fails difference condition')
        corners += 1
    require(corners == 64, 'incomplete corner enumeration')

    # Full-dimensional open-set lifting: midpoint is strictly inside profile 0;
    # the remainder map meets 64V. Initial gaps are strict and subsequent events
    # are exactly the verified original ones, with half the first duration.
    midpoint = tuple((a + b) / 2 for a, b in zip(START, ENDS[0]))
    require(selected(midpoint) == {CYCLE[0]}, 'midpoint not interior')
    cursor = midpoint
    for k, profile in enumerate(CYCLE):
        rates = velocity(profile)
        arrivals = []
        for who, group in enumerate(GROUPS):
            chosen = profile[who] + (4 if who else 0)
            for rival in group:
                if rates[rival] > rates[chosen]:
                    arrivals.append((cursor[chosen] - cursor[rival])
                                    / (rates[rival] - rates[chosen]))
        remaining = min(arrivals)
        require(remaining == TIMES[k] / (2 if k == 0 else 1) and remaining > 0,
                'midpoint remainder has an earlier or nonpositive event')
        cursor = tuple(z + remaining * speed for z, speed in zip(cursor, rates))
        require(cursor == ENDS[k], 'midpoint remainder endpoint')
    require(apply(M, midpoint) == cursor == tuple(64 * z for z in START), 'midpoint return')
    for g in forms:
        require(dot(g, apply(M, midpoint)) == 64 * dot(g, START), '64V base margins')
    print(f'PASS: {len(forms)} strict linear forms; entire radius-1/4096 H-box;')
    print('      all 64 corners; midpoint lift and nonzero normalized reference path.')
    print('PASS: every finite certificate survives. Infinite-time stability is reviewed in REVIEW.md.')


if __name__ == '__main__':
    audit()
