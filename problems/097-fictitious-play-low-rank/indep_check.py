"""Independent exact review checks, derived from paper.txt (2)--(4).

No imports from the submitted checker. Fractions are used for elimination;
all dynamics and comparisons use integers or Fractions. The large skew search
uses certified constant-action intervals, not a floating-point simulation.
Finite tests do not certify an all-time theorem or solve the open question.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def dot(u, v):
    return sum(a * b for a, b in zip(u, v))


def transpose(a):
    return list(map(list, zip(*a)))


def rank(a):
    if not a:
        return 0
    work = [list(map(F, row)) for row in a]
    k = 0
    for col in range(len(work[0])):
        pivot = next((i for i in range(k, len(work)) if work[i][col]), None)
        if pivot is None:
            continue
        work[k], work[pivot] = work[pivot], work[k]
        p = work[k][col]
        work[k] = [v / p for v in work[k]]
        for i in range(k + 1, len(work)):
            q = work[i][col]
            if q:
                work[i] = [v - q * w for v, w in zip(work[i], work[k])]
        k += 1
        if k == len(work):
            break
    return k


def solve(a, b):
    """Square nonsingular rational system, independent Gaussian solver."""
    n = len(b)
    w = [list(map(F, row)) + [F(v)] for row, v in zip(a, b)]
    for j in range(n):
        p = next(i for i in range(j, n) if w[i][j])
        w[p], w[j] = w[j], w[p]
        q = w[j][j]
        w[j] = [v / q for v in w[j]]
        for i in range(n):
            if i != j:
                q = w[i][j]
                w[i] = [v - q * z for v, z in zip(w[i], w[j])]
    answer = [row[-1] for row in w]
    require(all(dot(row, answer) == v for row, v in zip(a, b)), 'linear solve')
    return answer


def restricted(a, indices):
    return tuple(tuple(a[i][j] for j in indices) for i in indices)


def differences(a):
    return [[a[i][j] - a[i][0] - a[0][j] + a[0][0]
             for j in range(len(a[0]))] for i in range(len(a))]


def skew(upper, n):
    a = [[0] * n for _ in range(n)]
    for (i, j), v in zip(combinations(range(n), 2), upper):
        a[i][j], a[j][i] = v, -v
    return tuple(map(tuple, a))


def trajectory(a, horizon, row_order=None, col_order=None):
    """Recompute both players' payoffs from the paper's count vectors."""
    m, n = len(a), len(a[0])
    ro = list(range(m)) if row_order is None else row_order
    co = list(range(n)) if col_order is None else col_order
    x, y = [0] * m, [0] * n
    for t in range(horizon + 1):
        u = [dot(row, y) for row in a]
        v = [sum(x[i] * a[i][j] for i in range(m)) for j in range(n)]
        hi, lo = max(u), min(v)
        i = next(i for i in ro if u[i] == hi)
        j = next(j for j in co if v[j] == lo)
        require(sum(x) == sum(y) == t, 'count mass')
        require(hi >= lo, 'nonnegative gap')
        yield t, i, j, hi - lo, tuple(x), tuple(y)
        x[i] += 1
        y[j] += 1


def joint_matrix(a):
    actions = list(product(range(len(a)), range(len(a[0]))))
    return tuple(tuple(a[i][ell] - a[k][j] for k, ell in actions)
                 for i, j in actions)


def grids():
    for n, values, expected, witness, when in [
        (2, (-1, 0, 1), F(8), (-1, -1, 1, -1), 2),
        (3, (0, 1), F(4), (0, 0, 0, 1, 0, 0, 1, 1, 0), 4),
    ]:
        maximum, hit, count = F(0), False, 0
        for flat in product(values, repeat=n * n):
            a = tuple(tuple(flat[i * n:(i + 1) * n]) for i in range(n))
            b = joint_matrix(a)
            require(rank(differences(b)) == 2 * rank(differences(a)), 'joint rank')
            z = [0] * (n * n)
            for t, i, j, gap, x, y in trajectory(a, 256):
                scores = [dot(row, z) for row in b]
                require(max(scores) == gap, 'joint height')
                require(scores.index(max(scores)) == n * i + j, 'joint decisions')
                require(all(sum(z[k * n:(k + 1) * n]) == x[k] for k in range(n)), 'row marginal')
                require(all(sum(z[k * n + ell] for k in range(n)) == y[ell]
                            for ell in range(n)), 'column marginal')
                if t:
                    ratio = F(gap * gap, t)
                    maximum = max(maximum, ratio)
                    if flat == witness and t == when:
                        hit = ratio == expected
                z[n * i + j] += 1
            count += 1
        require(maximum == expected and hit, 'exhaustive grid statistic/witness')
        print(f'Grid {n}x{n}: {count} games, all times 1..256, max t*g^2={maximum}', flush=True)


def interval_run(a, horizon):
    """Solve all integer leader inequalities on each constant-action interval.

    If i is the current leader, its score is constant (a[i][i]=0).
    A challenger j may equal it only when j has later priority. Intersect
    these inequalities for the integer offsets of every decision in the run.
    Certify both endpoints, hence every intermediate decision by linearity.
    """
    n = len(a)
    s, counts, elapsed = [0] * n, [0] * n, 0
    while elapsed < horizon:
        i = max(range(n), key=lambda k: (s[k], -k))
        ceiling = s[i]
        run = horizon - elapsed
        for j in range(n):
            slope = a[j][i]
            margin = ceiling - s[j] - (j < i)
            require(margin >= 0, 'initial interval priority')
            if slope > 0:
                # Allowed offsets are 0,...,floor(margin/slope).
                run = min(run, margin // slope + 1)
        require(run >= 1, 'nonempty run')
        for j in range(n):
            bound = ceiling - (j < i)
            require(s[j] <= bound and s[j] + (run - 1) * a[j][i] <= bound,
                    'whole-run leader certificate')
        counts[i] += run
        elapsed += run
        s = [s[j] + run * a[j][i] for j in range(n)]
    require(sum(counts) == horizon, 'batched count mass')
    require(s == [dot(row, counts) for row in a], 'batched terminal recomputation')
    return s, counts


def five_search():
    peak, total = -1, 0
    named = (-1, -1, 1, 1, -1, -1, 1, -1, -1, -1)
    for upper in product((-1, 0, 1), repeat=10):
        a = skew(upper, 5)
        s, counts = interval_run(a, 32768)
        peak = max(peak, max(s))
        if total % 997 == 0 or upper == named:
            # Independent, unbatched two-player verification of sampled cases.
            last = None
            for item in trajectory(a, 32768):
                require(item[1] == item[2] and item[4] == item[5], 'skew synchrony')
                last = item
            require(last[3] == 2 * max(s) and list(last[4]) == counts, 'batch vs brute force')
        if upper == named:
            require(max(s) == 205, 'named 5-action witness')
        total += 1
    require(total == 59049 and peak == 205, 'five-action exhaustive maximum')
    print('5-action exhaustive search: 59049 games, T=32768, max height=205; '
          '61 trajectories (including witness) also checked round by round.', flush=True)


def det(u, v):
    return u[0] * v[1] - u[1] * v[0]


def planar_path(a, vectors, choose, factor):
    state = (0, 0)
    history = []
    scale = max(abs(det(v, w)) for v in vectors for w in vectors)
    for t, i, j, gap, _, _ in trajectory(a, 24):
        h = max(det(v, state) for v in vectors)
        selected = choose(i, j)
        require(det(selected, state) == h and gap == factor * h, 'planar reduction')
        require(h >= 0 and h * h <= 225 * scale * scale * t, 'planar 15 bound')
        require(gap * gap <= 900 * t, 'uniform 30 bound')
        if history:
            require(0 <= h - history[-1][2] <= scale, 'planar one-step gain')
        history.append((state, selected, h))
        state = (state[0] + selected[0], state[1] + selected[1])
    for start in range(len(history)):
        u = history[start][1]
        for end in range(start, len(history)):
            if det(u, history[end][0]) <= 0:
                break
            require(history[end][2] - history[start][2] <= 6 * scale, 'positive block gain')


def planar_cases():
    outer_count = skew_count = 0
    for m, n in product((2, 3), repeat=2):
        for c in product((-1, 0, 1), repeat=m):
            for d in product((-1, 0, 1), repeat=n):
                a = [[u * v for v in d] for u in c]
                planar_path(a, list(product(c, d)), lambda i, j: (c[i], d[j]), 1)
                outer_count += 1
    for n in (2, 3, 4):
        for upper in product((-1, 0, 1), repeat=n * (n - 1) // 2):
            a = skew(upper, n)
            if rank(a) > 2:
                continue
            if not any(upper):
                vectors = [(0, 0)] * n
            else:
                p, q = next((i, j) for i, j in combinations(range(n), 2) if a[i][j])
                vectors = [(a[i][p], F(a[i][q], a[p][q])) for i in range(n)]
            require(all(det(vectors[i], vectors[j]) == a[i][j]
                        for i, j in product(range(n), repeat=2)), 'rank-two factorization')
            def select(i, j):
                require(i == j, 'common-priority synchrony')
                return vectors[i]
            planar_path(a, vectors, select, 2)
            skew_count += 1
    print(f'Planar checks: {outer_count} outer products and {skew_count} rank<=2 skew games; '
          'every eligible interval through t=24.', flush=True)


def circuits():
    for is_skew, size in ((False, 2), (False, 5), (True, 4), (True, 6)):
        if is_skew:
            vectors = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
            vectors += [vectors[-1]] * (size - 4)
            a = [[F(det(v, w), 2) for w in vectors] for v in vectors]
        else:
            coefficients = [1] + [-1] * (size - 1)
            a = [[u * v for v in coefficients] for u in coefficients]
        require(rank(a) == (2 if is_skew else 1), 'sharp example rank')
        require(max(abs(v) for row in a for v in row) == 1, 'sharp normalization')
        expected = [(0, 0)]
        for m in range(24):
            r = 4 * m
            require(len(expected) - 1 == 8 * m * m + 6 * m and expected[-1] == (0, r), 'circuit entry')
            runs = [((1, 1), 1, (1, r + 1)),
                    ((1, -1), r + 1, (r + 2, 0)),
                    ((1, -1), 1, (r + 3, -1)),
                    ((-1, -1), r + 3, (0, -r - 4)),
                    ((-1, 1), r + 4, (-r - 4, 0)),
                    ((1, 1), r + 4, (0, r + 4))]
            for (dx, dy), steps, endpoint in runs:
                for _ in range(steps):
                    x, y = expected[-1]
                    require(dx == (1 if y >= 0 else -1) and dy == (1 if x <= 0 else -1), 'circuit tie rules')
                    expected.append((x + dx, y + dy))
                require(expected[-1] == endpoint, 'table endpoint')
        for t, i, j, gap, _, _ in trajectory(a, len(expected) - 1):
            x, y = expected[t]
            require(gap == abs(x) + abs(y), 'circuit exact gap')
            require(t <= 4 * gap * gap and gap * gap <= 900 * t, 'sharpness bounds')
            if t + 1 < len(expected):
                move = (expected[t + 1][0] - x, expected[t + 1][1] - y)
                if is_skew:
                    require(i == j and vectors[i] == move, 'skew circuit move')
                else:
                    require((coefficients[i], coefficients[j]) == move, 'rank-one circuit move')
    print('Four lower examples: complete six-row circuits, padding, ranks and gap inequalities '
          'through T_24=4752.', flush=True)


@lru_cache(None)
def geometry(b):
    """Use a nondegenerate PRINCIPAL minor as quotient coordinates.

    This differs from selecting independent functional columns: p_i is solved
    in a basis of quotient vectors and omega is the corresponding minor.
    """
    n = len(b)
    q = differences(b)
    dimension = rank(q)
    require(dimension % 2 == 0, 'alternating rank even')
    r = dimension // 2
    magnitude = max(abs(v) for row in b for v in row)
    if dimension:
        chosen = next(d for d in combinations(range(1, n), dimension)
                      if rank(restricted(q, d)) == dimension)
        form = restricted(q, chosen)
        points = [solve(transpose(form), [q[i][j] for j in chosen]) for i in range(n)]
    else:
        form, points = [], [[] for _ in range(n)]
    heights = [row[0] for row in b]
    homogeneous = [[F(1)] + p for p in points]
    lifted = [p + [a] for p, a in zip(homogeneous, heights)]
    graph = rank(lifted) == dimension + 1
    for i, j in product(range(n), repeat=2):
        pairing = sum(points[i][k] * form[k][ell] * points[j][ell]
                      for k in range(dimension) for ell in range(dimension))
        require(b[i][j] == pairing + heights[i] - heights[j], 'skew geometric identity (6)')
    bases, kappa, qbound = {}, F(0), 0
    if r == 0:
        constant = magnitude
    else:
        rows = homogeneous if graph else lifted
        width = len(rows[0])
        for indices in combinations(range(n), width):
            basis = [rows[i] for i in indices]
            if rank(basis) < width:
                continue
            if graph:
                weights = [solve(transpose(basis), row) for row in rows]
                for i, w in enumerate(weights):
                    require([dot(w, col) for col in transpose([lifted[j] for j in indices])] == lifted[i], 'graph affine lift')
                    kappa = max(kappa, sum(map(abs, w)))
                bases[indices] = weights
            else:
                eta = solve(transpose(basis), [0] * (width - 1) + [1])
                bases[indices] = eta
                radius = magnitude * sum(map(abs, eta))
                ceil_radius = -((-radius.numerator) // radius.denominator)
                qbound += 2 * ceil_radius + 1
        require(bool(bases), 'spanning bases exist')
        child = F(0)
        for size in range(1, n):
            for indices in combinations(range(n), size):
                pspan = rank([homogeneous[i] for i in indices])
                wspan = rank([lifted[i] for i in indices])
                # Only the children used in the induction need constants.
                eligible = pspan < dimension + 1 or (not graph and wspan < dimension + 2)
                if not eligible:
                    continue
                info = geometry(restricted(b, indices))
                require(info['r'] < r or (not graph and info['graph'] and info['r'] == r), 'subset dichotomy')
                if pspan < dimension + 1:
                    require(info['r'] < r, 'proper affine span loses rank')
                child = max(child, info['constant'])
        if graph:
            constant = 2 * len(bases) * (4 * kappa + 1) * magnitude + 2 * (magnitude + child)
        else:
            constant = 8 * (2 * qbound + 1) * (magnitude + child)
    return dict(r=r, graph=graph, magnitude=magnitude, constant=constant,
                points=points, heights=heights, bases=bases, kappa=kappa, qbound=qbound)


def gain_test(b, bias, horizon=128, reverse=False):
    info = geometry(b)
    r, c, m = info['r'], info['constant'], info['magnitude']
    n = len(b)
    history, leaders, counts = [], [], [0] * n
    for t in range(horizon + 1):
        scores = [bias[i] + dot(b[i], counts) for i in range(n)]
        order = range(n - 1, -1, -1) if reverse else range(n)
        i = next(i for i in order if scores[i] == max(scores))
        history.append(scores)
        leaders.append(i)
        gain = max(scores) - max(bias)
        require(gain >= 0 and gain ** (r + 1) <= c ** (r + 1) * t ** r, 'recursive gain (G)')
        if t:
            require(0 <= max(scores) - max(history[t - 1]) <= m, 'skew one-step bound')
        counts[i] += 1
    # Check the interval increment identity and restriction at every dyadic node,
    # including nodes the proof would not actually split.
    length = horizon
    while length:
        used = {basis: [] for basis in info['bases']}
        for start in range(0, horizon, length):
            end = start + length
            selected = tuple(sorted(set(leaders[start:end])))
            increment = [history[end][i] - history[start][i] for i in range(n)]
            require(sum(increment[i] for i in leaders[start:end]) == 0, 'count-weighted zero increment')
            restricted_end = max(history[end][i] for i in selected)
            require(max(history[start]) == max(history[start][i] for i in selected), 'restriction initial height')
            require(0 <= max(history[end]) - restricted_end <= m, 'restriction terminal cost')
            sub = geometry(restricted(b, selected))
            dg = restricted_end - max(history[start])
            require(dg >= 0 and dg ** (sub['r'] + 1) <= sub['constant'] ** (sub['r'] + 1) * length ** sub['r'], 'restricted gain')
            for basis, weights in info['bases'].items():
                if not set(basis).issubset(selected):
                    continue
                require(all(0 <= max(history[start]) - history[start][i] <= m * length
                            for i in basis), 'basis start near height')
                used[basis].append(start)
                if not info['graph']:
                    tau = -dot(weights, [bias[i] for i in basis])
                    require(dot(weights, [history[start][i] for i in basis]) == start - tau, 'vertical time identity')
                    require(abs(start - tau) <= m * length * sum(map(abs, weights)), 'time location (8)')
        for basis, starts in used.items():
            if not starts:
                continue
            if info['graph']:
                u, v = starts[0], starts[-1]
                inc = [history[v][i] - history[u][i] for i in range(n)]
                for i, weights in enumerate(info['bases'][basis]):
                    require(inc[i] == dot(weights, [inc[j] for j in basis]), 'affine increment interpolation')
                require(max(history[v]) - max(history[u]) <= 4 * m * length * info['kappa'], 'repeated basis gain')
            else:
                radius = m * sum(map(abs, info['bases'][basis]))
                ceiling = -((-radius.numerator) // radius.denominator)
                require(len(starts) <= 2 * ceiling + 1, 'full basis frequency')
        length //= 2


def induction_cases():
    games = []
    for n in (2, 3, 4):
        games += [skew(u, n) for u in product((-1, 0, 1), repeat=n * (n - 1) // 2)]
    for n in (5, 6):
        games.append(tuple(tuple((j > i) - (i > j) for j in range(n)) for i in range(n)))
    games += [joint_matrix(((1, 3, 0), (3, -1, 2))), joint_matrix(((1, 0, 0), (0, 1, 0), (0, 0, 1)))]
    kinds = set()
    for b in games:
        info = geometry(b)
        kinds.add((info['r'], info['graph']))
        gain_test(b, (0,) * len(b))
        gain_test(b, tuple(F(2 * i - 3, len(b)) for i in range(len(b))), reverse=True)
    require({(1, True), (1, False), (2, True), (2, False)} <= kinds, 'rank-2/rank-4 graph coverage')
    for columns in range(2, 12):
        a = [[u * v for v in [1] + [-1] * (columns - 1)] for u in (1, -1)]
        require(rank(differences(a)) == 1, 'rectangular rank')
        for t, _, j, h, _, _ in trajectory(a, 128):
            require(j < 2 and t <= 4 * h * h, 'rectangular sharpness')
    print(f'Gain induction: {len(games)} skew systems, zero and rational biased starts, '
          'both tie orders, rank 0/2/4, graph/non-graph; exact constants, subsets, '
          'all dyadic restrictions, basis interpolation and time location.', flush=True)


def main():
    grids()
    five_search()
    planar_cases()
    circuits()
    induction_cases()
    for k in range(3, 100):
        require((k + 2) ** 2 - (k + 1) ** 2 == 2 * k + 3, 'source action recurrence')
    require(4 ** 2 - 9 == 7, 'smaller source seed')
    print('PASS: every finite numerical claim and all independent sampled identities survived. '
          'The fixed-priority t^{-Theta(1/n)} existence question remains unanswered.', flush=True)


if __name__ == '__main__':
    main()
