"""Independent exact audit of the paper's MC-UCB definitions and PROOF.md.

No solver-checker imports. Finite enumeration is not used to infer an infinite
limit: the induction and exploration argument are reviewed separately in REVIEW.md.
"""
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import isqrt

STATES = ("x", "y", "z")
ACTIONS = ("b", "g")  # order implements the stated deterministic tie rule
PAIRS = tuple(product(STATES, ACTIONS))
TERMINAL = "end"
# Each outcome is (probability, immediate reward, successor).
MODEL = {
    ("x", "b"): ((F(1), 0, "y"),),
    ("x", "g"): ((F(1), 0, "y"),),
    ("y", "b"): ((F(1), 0, TERMINAL),),
    ("y", "g"): ((F(1), 1, "z"),),
    ("z", "b"): ((F(1), -1, TERMINAL),),
    ("z", "g"): ((F(1, 2), 0, "z"), (F(1, 2), 0, TERMINAL)),
}
EXPECTED_Q = (F(1), F(1), F(0), F(1), F(-1), F(0))


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def solve(matrix, rhs):
    """Rational Gaussian elimination, independent of the graph's ordering."""
    rows = [[F(x) for x in row] + [F(b)] for row, b in zip(matrix, rhs)]
    for col in range(len(rows)):
        pivot = next(i for i in range(col, len(rows)) if rows[i][col])
        rows[col], rows[pivot] = rows[pivot], rows[col]
        scale = rows[col][col]
        rows[col] = [x / scale for x in rows[col]]
        for i in range(len(rows)):
            if i != col:
                scale = rows[i][col]
                rows[i] = [x - scale * y for x, y in zip(rows[i], rows[col])]
    return tuple(row[-1] for row in rows)


def model_checks():
    for pair in PAIRS:
        outcomes = MODEL[pair]
        require(sum(p for p, _, _ in outcomes) == 1, "transition normalization")
        require(all(p > 0 and t in STATES + (TERMINAL,)
                    and isinstance(r, int) for p, r, t in outcomes), "invalid MDP")
    values, action_values, durations = [], [], []
    for labels in product(ACTIONS, repeat=3):
        matrix, rewards = [], []
        for s, a in zip(STATES, labels):
            matrix.append([F(s == t) - sum(p for p, _, u in MODEL[s, a] if u == t)
                           for t in STATES])
            rewards.append(sum(p * r for p, r, _ in MODEL[s, a]))
        v = solve(matrix, rewards)
        duration = solve(matrix, [1] * 3)
        require(all(0 < h <= 4 for h in duration), "stationary policy improper")
        lookup = dict(zip(STATES, v)) | {TERMINAL: F(0)}
        q = tuple(sum(p * (r + lookup[t]) for p, r, t in MODEL[pair])
                  for pair in PAIRS)
        require(all(q[PAIRS.index((s, a))] == lookup[s]
                    for s, a in zip(STATES, labels)), "policy equations")
        values.append(v)
        action_values.append(q)
        durations.append(duration)
        if labels == ("g", "g", "g"):
            require(v == (1, 1, 0) and q == EXPECTED_Q, "optimal witness")
    require(tuple(max(q[i] for q in action_values) for i in range(6)) == EXPECTED_Q,
            "stationary optimal Q envelope")
    # Bellman upper bound plus the attaining policy proves optimality even
    # against history-dependent policies (returns here are bounded).
    optimum = {"x": F(1), "y": F(1), "z": F(0), TERMINAL: F(0)}
    for s in STATES:
        require(max(sum(p * (r + optimum[t]) for p, r, t in MODEL[s, a])
                    for a in ACTIONS) == optimum[s], "Bellman equality")
    require(MODEL["z", "g"][0] == (F(1, 2), 0, "z"), "optimal revisit")
    # Uniform one-step bound holds after any history; explicitly enumerate
    # all action strings as finite checks of its product bound.
    survival_cases = 0
    for length in range(13):
        for labels in product(ACTIONS, repeat=length):
            probability = F(1)
            for a in labels:
                probability *= sum(p for p, _, t in MODEL["z", a] if t == "z")
            require(probability <= F(1, 2 ** length), "survival bound")
            if all(a == "g" for a in labels):
                require(probability == F(1, 2 ** length), "geometric tail")
            survival_cases += 1
    print(f"MDP: 8 exact policy systems; optimal Q={EXPECTED_Q}; "
          f"{survival_cases} survival strings; optimal revisit probability=1/2.")


# The logarithm is enclosed by rational series bounds, never evaluated as a float.
def log_series(x, terms):
    t = (x - 1) / (x + 1)
    power, total = t, F(0)
    for j in range(terms):
        total += 2 * power / (2 * j + 1)
        power *= t * t
    tail = 2 * power / ((2 * terms + 1) * (1 - t * t))
    return total, total + tail


@lru_cache(maxsize=None)
def log_bounds(n, bits):
    require(n >= 1, "log domain")
    k = n.bit_length() - 1
    # n=2**k * x with 1<=x<2; both series have t<=1/3.
    terms = bits // 2 + 8
    lo2, hi2 = log_series(F(2), terms)
    lo, hi = log_series(F(n, 2 ** k), terms)
    return k * lo2 + lo, k * hi2 + hi


def root_bounds(lo, hi, bits):
    scale = 2 ** bits
    low = isqrt(lo.numerator * scale * scale // lo.denominator)
    high = isqrt(hi.numerator * scale * scale // hi.denominator)
    upper = F(high, scale)
    if upper * upper < hi:
        upper += F(1, scale)
    return F(low, scale), upper


# A table stores exact (count, total return) for each state-action pair.
EMPTY = ((0, 0),) * 6


def average(table, s, a):
    count, total = table[PAIRS.index((s, a))]
    return F(total, count) if count else F(0)


@lru_cache(maxsize=None)
def choose(local, greedy=False):
    counts = (local[0][0], local[1][0])
    means = tuple(F(total, count) if count else F(0) for count, total in local)
    if greedy:
        return "b" if means[0] >= means[1] else "g"
    if not counts[0]:
        return "b"
    if not counts[1]:
        return "g"
    n = sum(counts)
    if counts[0] == counts[1]:
        return "b" if means[0] >= means[1] else "g"
    for bits in (24, 48, 96, 192, 384):
        lo, hi = log_bounds(n, bits)
        bounds = [root_bounds(lo / count, hi / count, bits) for count in counts]
        if means[0] + bounds[0][0] > means[1] + bounds[1][1]:
            return "b"
        if means[1] + bounds[1][0] > means[0] + bounds[0][1]:
            return "g"
    raise AssertionError("UCB comparison not certified; no approximate fallback")


def local_data(table, s):
    return tuple(table[PAIRS.index((s, a))] for a in ACTIONS)


def policy(table):
    return {s: choose(local_data(table, s)) for s in STATES}


def trajectories(state, left, actions, table=None, override=False, seen=()):
    """Exhaustive support with exact path probabilities, cap or absorption.

    actions maps each state to allowed actions. With singleton sets it is the
    frozen episode policy. Otherwise it tests a superset of all suffix policies.
    Each trace row includes the successor, so loop and first-visit handling can
    be audited without assumptions about episode length.
    """
    if state == TERMINAL or left == 0:
        yield (), F(1), state
        return
    for prescribed in actions[state]:
        a = prescribed
        if override and (state, a) in seen:
            a = choose(local_data(table, state), greedy=True)
        for p, reward, successor in MODEL[state, a]:
            row = (state, a, reward, successor)
            for suffix, probability, final in trajectories(
                    successor, left - 1, actions, table, override,
                    seen + ((state, a),)):
                yield (row,) + suffix, p * probability, final


def update(table, trace, first_visit):
    rows = list(table)
    samples = []
    total = 0
    for i in range(len(trace) - 1, -1, -1):
        s, a, reward, _ = trace[i]
        total += reward
        if first_visit and any((u, b) == (s, a) for u, b, _, _ in trace[:i]):
            continue
        index = PAIRS.index((s, a))
        n, old_sum = rows[index]
        rows[index] = (n + 1, old_sum + total)
        samples.append((s, a, total))
    return tuple(rows), samples


def audit_update(before, after, trace, samples):
    require(len(trace) >= 2 and trace[0][0] == "x" and trace[1][0] == "y",
            "common prefix missing")
    label = trace[0][1]
    require(label == trace[1][1], "synchronized action failed")
    x_samples = [(a, g) for s, a, g in samples if s == "x"]
    y_samples = [(a, g) for s, a, g in samples if s == "y"]
    require(x_samples == y_samples and len(x_samples) == 1, "individual samples")
    require(x_samples[0][1] in ((0,) if label == "b" else (0, 1)), "return range")
    for s, a, g in samples:
        require(isinstance(g, int), "nonintegral return")
    require(local_data(after, "x") == local_data(after, "y"), "local invariant")
    for a in ACTIONS:
        old_n = before[PAIRS.index(("x", a))][0]
        new_n = after[PAIRS.index(("x", a))][0]
        require(new_n == old_n + (a == label), "prefix visit count")
    require(average(after, "x", "b") == 0, "persistent zero estimate")
    require(EXPECTED_Q[0] - average(after, "x", "b") == 1, "unit error")
    require(choose(local_data(after, "x")) == choose(local_data(after, "y")),
            "policy synchronization")


def sweep_crosscheck(trace, first):
    table, samples = update(EMPTY, trace, first)
    expected = []
    for i, (s, a, _, _) in enumerate(trace):
        if not first or all((u, b) != (s, a) for u, b, _, _ in trace[:i]):
            expected.append((s, a, sum(row[2] for row in trace[i:])))
    require(sorted(expected) == sorted(samples), "backward sweep/forward return mismatch")
    for pair, (n, total) in zip(PAIRS, table):
        returns = [g for s, a, g in expected if (s, a) == pair]
        require(n == len(returns) and total == sum(returns), "sample aggregation")


def exhaustive_checks():
    one_steps, sequence_steps = 0, 0
    for cap in range(2, 9):
        traces = []
        for common in ACTIONS:
            choices = {"x": (common,), "y": (common,), "z": ACTIONS}
            traces.extend(trace for trace, _, _ in trajectories("x", cap, choices))
        for first in (False, True):
            for trace in traces:
                sweep_crosscheck(trace, first)
                after, samples = update(EMPTY, trace, first)
                audit_update(EMPTY, after, trace, samples)
                one_steps += 1
            # All sequences of these adversarial common-prefix episodes through
            # depth four; equivalent sufficient statistics are merged only after
            # each individual transition and sample has been checked.
            frontier = {EMPTY}
            for depth in range(4):
                following = set()
                for table in frontier:
                    for trace in traces:
                        after, samples = update(table, trace, first)
                        audit_update(table, after, trace, samples)
                        require(sum(n for n, _ in local_data(after, "x")) == depth + 1,
                                "episode/state count mismatch")
                        following.add(after)
                        sequence_steps += 1
                frontier = following
    print(f"Adversarial support: {one_steps} single-trace sweep checks; "
          f"{sequence_steps} sequence transitions (caps 2..8, depth 4, both rules).")


def actual_algorithm_checks():
    edges, completed, truncated = 0, 0, 0
    for cap in range(2, 7):
        for first in (False, True):
            frontier = {EMPTY}
            for episode in range(24):
                following = set()
                for table in frontier:
                    pi = {s: "b" for s in STATES} if episode == 0 else policy(table)
                    require(pi["x"] == pi["y"], "actual UCB action mismatch")
                    choices = {s: (pi[s],) for s in STATES}
                    paths = list(trajectories("x", cap, choices, table, first))
                    require(sum(p for _, p, _ in paths) == 1, "policy path probability")
                    for trace, probability, final in paths:
                        require(probability > 0, "impossible trajectory")
                        after, samples = update(table, trace, first)
                        audit_update(table, after, trace, samples)
                        following.add(after)
                        edges += 1
                        completed += final == TERMINAL
                        truncated += final != TERMINAL
                frontier = following
    print(f"Certified UCB: {edges} support transitions over 24 episodes, caps 2..6; "
          f"{completed} absorbed, {truncated} truncated; greedy pair-loop override in Algorithm 2.")


def uncapped_prefix_checks():
    completed = 0
    for common, suffix in product(ACTIONS, repeat=2):
        choices = {"x": (common,), "y": (common,), "z": (suffix,)}
        paths = list(trajectories("x", 12, choices))
        tail = sum(p for _, p, final in paths if final != TERMINAL)
        expected_tail = F(1, 2 ** 10) if (common, suffix) == ("g", "g") else F(0)
        require(tail == expected_tail, "uncapped tail probability")
        require(sum(p for _, p, _ in paths) == 1, "uncapped prefix normalization")
        for trace, _, final in paths:
            if final == TERMINAL:
                sweep_crosscheck(trace, False)
                after, samples = update(EMPTY, trace, False)
                audit_update(EMPTY, after, trace, samples)
                completed += 1
    print(f"Uncapped Algorithm 1: {completed} completed support paths through length 12; "
          "only omitted geometric tail has mass 1/1024 in the all-g suffix case.")


def exploration_bound_checks():
    # Exact rational inequalities behind PROOF.md: if L=log(n)>4k and
    # h=n-k>=4k, u=sqrt(L/k)>2 and sqrt(L/h)<=u/2.
    cases = 0
    for k in range(1, 65):
        for h in (4 * k, 4 * k + 1, 8 * k, 100 * k):
            require(F(k, h) <= F(1, 4), "bonus ratio bound")
            for excess in (F(1, 100), F(1), F(10)):
                L = 4 * k + excess
                require(L / k > 4, "strict index separation condition")
                # u>2 implies 1+u/2<u; square only positive quantities.
                require(L / (4 * k) > 1, "strict separation")
                cases += 1
    print(f"Exploration: {cases} exact inequality instances; infinite-update proof is analytic.")


def main():
    model_checks()
    exhaustive_checks()
    actual_algorithm_checks()
    uncapped_prefix_checks()
    exploration_bound_checks()
    print("PASS: all independent finite checks passed; Q(x,b)=0 versus Q*(x,b)=1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
