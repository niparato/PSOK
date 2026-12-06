"""Independent exact review of the dynamic-OFTRL claim.

Run: py -3.12 tools/indep_check.py
No solver/checker imports. Quadratic updates are rebuilt by enumerating every
simplex face, including boundary optima, in arbitrary small dimensions.
Finite tests are consistency checks; the all-games limit and entropy argument
are analytic and are assessed separately in REVIEW.md.
"""
from fractions import Fraction
from itertools import combinations, product

Q = Fraction
CHECKS = 0
ROUNDS = 0


def require(condition, label):
    global CHECKS
    CHECKS += 1
    if not condition:
        raise AssertionError(label)


def inner(a, b):
    return sum((u * v for u, v in zip(a, b, strict=True)), Q(0))


def squared_distance(a, b):
    return sum(((u - v) ** 2 for u, v in zip(a, b, strict=True)), Q(0))


def quadratic(v):
    return inner(v, v) / 2


def face_minimum(cost, coefficient):
    """Brute force all nonempty faces, then certify against ALL pure actions.

    On a face I, the equality-constrained optimum has c_i + b*p_i = lambda.
    A global optimum occurs on at least one such face. Unlike the submitted
    checker this does not use a clipped two-action response formula.
    """
    candidates = []
    for size in range(1, len(cost) + 1):
        for support in combinations(range(len(cost)), size):
            level = (coefficient + sum(cost[i] for i in support)) / size
            p = tuple((level - cost[i]) / coefficient if i in support else Q(0)
                      for i in range(len(cost)))
            if min(p) >= 0:
                objective = inner(cost, p) + coefficient * quadratic(p)
                candidates.append((objective, p))
    require(bool(candidates), 'nonempty list of feasible face minima')
    best_value = min(value for value, _ in candidates)
    optima = {p for value, p in candidates if value == best_value}
    require(len(optima) == 1, 'unique quadratic optimum')
    p = optima.pop()
    require(sum(p) == 1 and min(p) >= 0, 'simplex feasibility')
    gradient = tuple(c + coefficient * v for c, v in zip(cost, p))
    # Every linear deviation is a convex combination of these pure deviations.
    require(all(g >= inner(gradient, p) for g in gradient), 'KKT at every vertex')
    return p


def joint_minimum(cost, coefficient, rows):
    return (face_minimum(cost[:rows], coefficient)
            + face_minimum(cost[rows:], coefficient))


def matrix_losses(matrix, state):
    rows, cols = len(matrix), len(matrix[0])
    x, y = state[:rows], state[rows:]
    return (tuple(sum((matrix[i][j] * y[j] for j in range(cols)), Q(0))
                  for i in range(rows))
            + tuple(-sum((matrix[i][j] * x[i] for i in range(rows)), Q(0))
                    for j in range(cols)))


def brute_gap(matrix, state):
    """Enumerate both players' pure deviations, with the paper's loss signs."""
    rows, cols = len(matrix), len(matrix[0])
    x, y = state[:rows], state[rows:]
    actual = sum((x[i] * matrix[i][j] * y[j]
                  for i in range(rows) for j in range(cols)), Q(0))
    row_improvement = max(actual - sum(matrix[i][j] * y[j] for j in range(cols))
                          for i in range(rows))
    col_improvement = max(sum(x[i] * matrix[i][j] for i in range(rows)) - actual
                          for j in range(cols))
    gap = row_improvement + col_improvement
    field = matrix_losses(matrix, state)
    vertex_gaps = [-field[i] - field[rows + j]
                   for i in range(rows) for j in range(cols)]
    require(gap == max(vertex_gaps), 'gap equals max over product vertices')
    require(0 <= gap <= 1, 'bounded nonnegative payoff gap')
    return gap


def fourth_root_up(n):
    lo, hi = 0, 1
    while hi ** 4 < n:
        hi *= 2
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** 4 >= n:
            hi = mid
        else:
            lo = mid
    return hi


def harmonics(limit):
    values = [Q(0)]
    for t in range(1, limit + 1):
        values.append(values[-1] + Q(1, t))
    return values


def anytime_coefficients(limit):
    # Construct the step sizes first, then invert them as in the paper's update.
    hs = harmonics(limit)
    return [Q(0)] + [1 / (hs[t] / (4 * t)) for t in range(1, limit + 1)]


def terminal_coefficients(horizon):
    q = fourth_root_up(horizon)
    return [Q(4) + Q(t, q) for t in range(horizon + 1)]


def schedule_statistics(coefficients):
    n = len(coefficients) - 1
    increments = [coefficients[t] - coefficients[t - 1] for t in range(1, n + 1)]
    reciprocal_sum = sum((1 / b for b in coefficients[1:]), Q(0))
    deficit = sum((max(coefficients[n] / n - inc, Q(0)) for inc in increments), Q(0))
    return reciprocal_sum, deficit / coefficients[n]


def schedules_audit(limit=256):
    hs = harmonics(limit)
    anytime = anytime_coefficients(limit)
    for n in range(1, limit + 1):
        h = hs[n]
        b = anytime[n]
        j, w = schedule_statistics(anytime[:n + 1])
        require(b > anytime[n - 1], 'strictly decreasing harmonic steps')
        require(j <= h * h / 4, 'harmonic J bound')
        require(b / n == 4 / h and 1 / b == h / (4 * n), 'harmonic ratios')
        require(j / b <= h ** 3 / (16 * n), 'harmonic J/b bound')
        require(j / n <= h ** 2 / (4 * n), 'harmonic J/n bound')
        require(h ** 4 <= 256 * n, 'harmonic power upper bound')
        if n & (n - 1) == 0:
            require(h >= 1 + Q(n.bit_length() - 1, 2), 'dyadic divergence lower bound')
        if n > 1:
            increment = b - anytime[n - 1]
            identity = 4 / h * (1 - Q(n - 1, n) / hs[n - 1])
            require(increment == identity, 'harmonic beta identity')
            require(increment >= 4 / h * (1 - 1 / hs[n - 1]), 'harmonic beta lower bound')
        require(anytime[1] >= b / n, 'first beta has no deficit')
        k = 0
        while (k + 1) ** 2 <= n:
            k += 1
        reciprocal_h = sum((1 / hs[t] for t in range(1, n)), Q(0)) / n
        require(w <= reciprocal_h <= Q(k, n) + 1 / hs[k], 'harmonic W bound')

        terminal = terminal_coefficients(n)
        q = fourth_root_up(n)
        jt, wt = schedule_statistics(terminal)
        bt = terminal[-1]
        require((q - 1) ** 4 < n <= q ** 4 <= 16 * n, 'ceil fourth root bounds')
        require(all(terminal[t] - terminal[t - 1] == Q(1, q)
                    for t in range(1, n + 1)), 'terminal constant inverse-rate increments')
        require(wt == 4 / bt, 'terminal W identity including b0')
        require((bt / n - Q(4, n)) ** 4 * n <= 1, 'terminal b/T bound')
        require((1 / bt) ** 4 * n ** 3 <= 16, 'terminal inverse b bound')
        require(jt <= q * h, 'terminal harmonic sum bound')
        require(jt ** 4 <= 16 * n * h ** 4, 'terminal J power bound')
        # Normalize B=D, dividing the final inequality by D. No roots/floats.
        outside = (bt + 4 * jt) / n + 2 / bt
        root_squared = 2 * (4 * jt / bt + wt)
        require(outside ** 4 * n <= 41 ** 4, 'terminal outside <= 41 T^-1/4')
        require(root_squared ** 4 * n <= 12 ** 8, 'terminal root <= 12 T^-1/8')
    require(5 + 32 + 4 == 41 and 2 * (64 + 8) == 12 ** 2 and 41 + 12 == 53,
            'terminal constants algebra')
    for base in (1, 2, 3, 10, 100, 1000):
        for n in (max(1, base ** 4 - 1), base ** 4, base ** 4 + 1):
            q = fourth_root_up(n)
            require((q - 1) ** 4 < n <= q ** 4 <= 16 * n, 'large integer root boundaries')
    print(f'Schedules: exact identities, bounds, and constants at every N=1..{limit}; '
          'additional fourth-root boundaries through 1000^4+1.')


def trajectory_audit(matrix, coefficients):
    global ROUNDS
    rows, cols = len(matrix), len(matrix[0])
    dimension = rows + cols
    # Directly retain the complete loss history; do not use solver state/code.
    history = []
    states, leaders, potentials, charges = [], [], [], []
    initial = (Q(1, rows),) * rows + (Q(1, cols),) * cols
    potentials.append(-coefficients[0] * quadratic(initial))
    for t, b in enumerate(coefficients[1:], 1):
        ROUNDS += 1
        previous_sum = tuple(sum((loss[i] for loss in history), Q(0))
                             for i in range(dimension))
        previous_loss = history[-1] if history else (Q(0),) * dimension
        prediction = tuple(previous_sum[i] + previous_loss[i] for i in range(dimension))
        state = joint_minimum(prediction, b, rows)
        loss = matrix_losses(matrix, state)
        require(inner(loss, state) == 0 and inner(loss, loss) <= dimension,
                'skew cancellation and loss norm')
        history.append(loss)
        states.append(state)
        total = tuple(previous_sum[i] + loss[i] for i in range(dimension))
        leader = joint_minimum(total, b, rows)
        leaders.append(leader)
        require(b ** 2 * squared_distance(state, leader)
                <= squared_distance(loss, previous_loss) <= 4 * dimension,
                'same-regularizer sensitivity (2)')
        beta = b - coefficients[t - 1]
        require(beta >= 0 and 0 <= quadratic(leader) <= 1, 'regularizer and beta range')
        potential = -inner(total, leader) - b * quadratic(leader)
        charges.append(beta * quadratic(leader))
        require(potential - potentials[-1] <= -inner(loss, leader) - charges[-1]
                <= Q(2 * dimension, 1) / b - charges[-1], 'one-step potential bound')
        potentials.append(potential)
        j, weight = schedule_statistics(coefficients[:t + 1])
        require(potential <= 2 * dimension * j - sum(charges), 'telescoped potential (3)')
        w = tuple(sum(v[i] for v in states) / t for i in range(dimension))
        u = tuple(sum(v[i] for v in leaders) / t for i in range(dimension))
        require(tuple(t * a for a in matrix_losses(matrix, w)) == total,
                'linearity of full accumulated loss')
        require(inner(total, w) == 0, 'average skew cancellation')
        require(squared_distance(w, u) <= 4 * dimension * (j / t) ** 2,
                'distance between averages')
        require(inner(total, u) <= 2 * dimension * j, 'average leader linear term')
        # Test both the advertised B=D and the sharper quadratic B=1.
        state_gap, mean_gap = brute_gap(matrix, state), brute_gap(matrix, w)
        u_gap, leader_gap = brute_gap(matrix, u), brute_gap(matrix, leader)
        for a, c, ga, gc in ((w, u, mean_gap, u_gap),
                             (u, leader, u_gap, leader_gap),
                             (leader, state, leader_gap, state_gap)):
            require((ga - gc) ** 2 <= dimension * squared_distance(a, c), 'gap Lipschitzness')
        excess = quadratic(u) + (inner(total, u) + potential) / b
        jensen = sum(quadratic(v) for v in leaders) / t - quadratic(u)
        require(jensen == sum(squared_distance(v, u) for v in leaders) / (2 * t),
                'exact Jensen variance identity')
        for bound_R in (Q(1), Q(dimension)):
            require(mean_gap <= (potential + b * bound_R) / t
                    <= (2 * dimension * j + b * bound_R) / t, 'average gap (4)')
            error = 4 * dimension * j / b + bound_R * weight
            signed_regularizer = sum((b / t - (coefficients[s] - coefficients[s - 1]))
                                     * quadratic(leaders[s - 1]) for s in range(1, t + 1)) / b
            require(squared_distance(leader, u) / 2 <= excess
                    <= 4 * dimension * j / b + signed_regularizer <= error,
                    'excess and signed-charge bounds')
            base = (bound_R * b + 4 * dimension * j) / t + 2 * dimension / b
            require(max(Q(0), state_gap - base) ** 2 <= 2 * dimension * error,
                    'last-iterate bound (1), squared exactly')
        if coefficients == terminal_coefficients(len(coefficients) - 1) and t == len(coefficients) - 1:
            require(state_gap ** 8 * t <= (53 * dimension) ** 8, 'terminal 53D bound')


def make_games():
    games = []
    for entries in product((Q(0), Q(1, 2), Q(1)), repeat=4):
        games.append((entries[:2], entries[2:]))
    for denominator in (3, 5, 17, 257):
        delta = Q(1, denominator)
        a = ((Q(1, 2) + delta, Q(1, 2)), (Q(0), Q(1)))
        equilibrium = (1 / (1 + delta), delta / (1 + delta),
                       1 / (2 * (1 + delta)), (1 + 2 * delta) / (2 * (1 + delta)))
        require(brute_gap(a, equilibrium) == 0, 'paper-family equilibrium')
        for p in (Q(0), Q(1, 3), Q(1, 2), Q(1)):
            for r in (Q(0), Q(1, 3), Q(1, 2), Q(1)):
                loss = matrix_losses(a, (p, 1 - p, r, 1 - r))
                require(loss[0] == Q(1, 2) + delta * r and loss[1] == 1 - r,
                        'paper matrix row losses')
                require(loss[0] - loss[1] == -Q(1, 2) + (1 + delta) * r
                        and loss[2] - loss[3] == 1 - (1 + delta) * p,
                        'paper loss-difference formulas')
        games.append(a)
    for rows, cols in ((2, 3), (3, 2)):
        for entries in product((Q(0), Q(1)), repeat=rows * cols):
            games.append(tuple(entries[i * cols:(i + 1) * cols] for i in range(rows)))
    games.extend([
        ((Q(0), Q(1), Q(1, 2)), (Q(1, 2), Q(0), Q(1)), (Q(1), Q(1, 2), Q(0))),
        ((Q(1), Q(0), Q(0)), (Q(0), Q(1), Q(0)), (Q(0), Q(0), Q(1))),
        ((Q(1, 4), Q(1, 2), Q(3, 4)),),
        ((Q(1, 4),), (Q(1, 2),), (Q(3, 4),)),
    ])
    return games


def main():
    schedules_audit()
    games = make_games()
    for matrix in games:
        for coefficients in (anytime_coefficients(24), terminal_coefficients(24)):
            trajectory_audit(matrix, coefficients)
    # Independently exercise the general lemma beyond the two chosen schedules:
    # constant steps, an immediate large inverse-rate jump, and uneven increments.
    additional = ([Q(0)] + [Q(4)] * 12,
                  [Q(0), Q(4)] + [Q(100)] * 11,
                  [Q(3)] + [Q(3 + t * t) for t in range(1, 13)])
    for matrix in (games[5], games[80], games[81], games[-4], games[-2]):
        for coefficients in additional:
            trajectory_audit(matrix, coefficients)
    for matrix in (games[5], games[81], games[-4]):
        for horizon in (1, 2, 3, 15, 16, 17, 80, 81, 82):
            trajectory_audit(matrix, terminal_coefficients(horizon))
    print(f'Games: {len(games)} matrices (81 ternary 2x2, 4 paper-family, '
          '128 binary rectangular, 4 dimension/boundary cases), both schedules through 24; '
          'extra terminal horizons 1,2,3,15,16,17,80,81,82 on three matrices.')
    print(f'PASS: {ROUNDS} exact OFTRL rounds; {CHECKS} checks, including all-face '
          'quadratic optima, pure deviations, potentials, excesses and final bounds.')
    print('Scope: no floats or submitted-checker imports; entropy and uniform asymptotics '
          'are proved analytically, not certified by finite sampling (see REVIEW.md).')


if __name__ == '__main__':
    main()
