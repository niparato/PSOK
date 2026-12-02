"""Independent, exact-arithmetic audit of PROOF.md; no solver-checker imports.

The offline oracle enumerates arbitrary integer starts, not aligned blocks.
Finite games use explicit partial-policy enumeration and a revised-basis LP.
The new flow is enclosed by a whole-day affine-system power series and a
bracketed hitting time (not time-stepping the solver's integrator).
Run with: py -3.12 tools/indep_check.py
"""
from bisect import bisect_left
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from math import factorial

if not __debug__:
    raise RuntimeError("Run without -O: audit assertions must be enabled")

# Dyadic outward rounding keeps interval denominators bounded. No floats.
DEN = 2**100
TINY = F(1, 2**85)


def floor_grid(x):
    return F((x.numerator * DEN) // x.denominator, DEN)


def ceil_grid(x):
    return -floor_grid(-x)


class Box:
    __slots__ = ("lo", "hi")

    def __init__(self, lo=0, hi=None):
        self.lo = F(lo)
        self.hi = F(lo if hi is None else hi)
        assert self.lo <= self.hi

    def __add__(self, other):
        other = box(other)
        return Box(floor_grid(self.lo + other.lo), ceil_grid(self.hi + other.hi))

    __radd__ = __add__

    def __neg__(self):
        return Box(-self.hi, -self.lo)

    def __sub__(self, other):
        return self + -box(other)

    def __rsub__(self, other):
        return box(other) + -self

    def __mul__(self, other):
        other = box(other)
        endpoints = (self.lo * other.lo, self.lo * other.hi,
                     self.hi * other.lo, self.hi * other.hi)
        return Box(floor_grid(min(endpoints)), ceil_grid(max(endpoints)))

    __rmul__ = __mul__

    def __truediv__(self, other):
        other = box(other)
        assert other.lo > 0
        return self * Box(floor_grid(1 / other.hi), ceil_grid(1 / other.lo))

    def magnitude(self):
        return max(abs(self.lo), abs(self.hi))


def box(x):
    return x if isinstance(x, Box) else Box(x)


def unit_clip(x):
    assert x.hi >= 0 and x.lo <= 1
    return Box(max(0, x.lo), min(1, x.hi))


@lru_cache(None)
def exponential(x):
    """Positive series, geometric bound on the entire omitted tail."""
    x = F(x)
    assert x >= 0
    partial, term, n = F(1), F(1), 0
    while True:
        n += 1
        term = term * x / n
        partial += term
        ratio = x / (n + 2)
        if ratio < 1:
            tail = term * x / (n + 1) / (1 - ratio)
            if tail < TINY:
                return Box(floor_grid(partial), ceil_grid(partial + tail))


S = [Box(0), Box(1)]
for _ in range(3):
    old = S[-1]
    ex = Box(exponential(old.lo).lo, exponential(old.hi).hi)
    S.append(old + old / (ex - 1))
assert all(S[i].hi < S[i + 1].lo for i in range(1, 4))


@lru_cache(None)
def offline(rains, durations, prices):
    """Bellman enumeration of ALL starts covering the first outstanding rain.

    Each interval removes an initial segment of the outstanding ordered rains.
    Delaying it to the first rain weakly improves it, but we do not assume that
    simplification in this oracle: earlier starts are explicitly tried too.
    """
    value = [F(0)] * (len(rains) + 1)
    for i in range(len(rains) - 1, -1, -1):
        t = rains[i]
        options = []
        for d, c in zip(durations, prices):
            for start in range(max(0, t - d + 1), t + 1):
                j = bisect_left(rains, start + d, lo=i + 1)
                options.append(c + value[j])
        value[i] = min(options)
    return value[0]


def wet_days(bits):
    return tuple(i for i, b in enumerate(bits) if b)


def linear_solve(matrix, rhs):
    """Exact Gauss-Jordan; only tiny basis matrices are needed."""
    a = [[F(x) for x in row] + [F(v)] for row, v in zip(matrix, rhs)]
    n = len(a)
    for j in range(n):
        p = next(i for i in range(j, n) if a[i][j])
        a[j], a[p] = a[p], a[j]
        divisor = a[j][j]
        a[j] = [v / divisor for v in a[j]]
        for i in range(n):
            if i != j:
                coefficient = a[i][j]
                a[i] = [v - coefficient * w for v, w in zip(a[i], a[j])]
    return [row[-1] for row in a]


def policies_on_rows(weather, durations, prices):
    """Assign the first still-undefined reachable information-set decision.

    Covered/dry states require no decision. Policies are functions of the
    revealed prefix, not of the entire future weather row. Deduplicate only
    after completing the policy, by its complete cost vector.
    """
    policy, vectors = {}, set()

    def extend():
        costs = []
        for bits in weather:
            end, cost = 0, 0
            for t, rain in enumerate(bits):
                if rain and t >= end:
                    key = bits[:t + 1]
                    if key not in policy:
                        for k in range(len(durations)):
                            policy[key] = k
                            extend()
                        del policy[key]
                        return
                    k = policy[key]
                    cost += prices[k]
                    end = t + durations[k]
            costs.append(cost)
        vectors.add(tuple(costs))

    extend()
    return sorted(vectors)


def finite_game(h, durations, prices):
    weather = [(1,) + bits for bits in product((0, 1), repeat=h - 1)]
    columns = policies_on_rows(weather, durations, prices)
    bounds = [offline(wet_days(w), durations, prices) for w in weather]
    n, m = len(columns), len(bounds)
    assert all(all(v >= b for v, b in zip(col, bounds)) for col in columns)
    columns += [tuple(int(i == j) for i in range(m)) for j in range(m)]
    objective = [F(1)] * n + [F(0)] * m
    basis = list(range(n, n + m))
    # Revised simplex: rebuild and solve the basis equations at each pivot.
    # Bland entering/leaving indices ensure termination, including degeneracy.
    while True:
        B = [[columns[j][i] for j in basis] for i in range(m)]
        weights = linear_solve(B, bounds)
        dual = linear_solve(list(map(list, zip(*B))), [objective[j] for j in basis])
        entering = next((j for j in range(n + m) if j not in basis and
                         objective[j] > sum(y * a for y, a in zip(dual, columns[j]))), None)
        assert min(weights) >= 0
        if entering is None:
            break
        direction = linear_solve(B, columns[entering])
        _, _, leaving = min((weights[i] / v, basis[i], i)
                            for i, v in enumerate(direction) if v > 0)
        basis[leaving] = entering
    primal = [F(0)] * n
    for j, w in zip(basis, weights):
        if j < n:
            primal[j] = w
    assert min(dual) >= 0 and min(primal) >= 0
    assert all(sum(primal[j] * columns[j][i] for j in range(n)) <= bounds[i]
               for i in range(m))
    assert all(sum(y * a for y, a in zip(dual, col)) >= 1 for col in columns[:n])
    packing = sum(primal)
    assert packing == sum(y * b for y, b in zip(dual, bounds)) > 0
    return 1 / packing, n


def check_games():
    count = 0
    for h in (3, 4):
        for d in range(1, h):
            for e in range(d + 1, h):
                for prices in ((2, 3), (1, 2), (2, 5)):
                    value, size = finite_game(h, (d, e), prices)
                    assert value <= S[2].lo
                    print("game", h, (d, e), prices, "value", value, "policies", size, flush=True)
                    count += 1
    value, size = finite_game(4, (1, 2, 3), (2, 3, 4))
    assert value == F(14, 11) and value < S[3].lo
    print("game 4 (1,2,3) (2,3,4):", value, "policies", size, flush=True)
    print("finite games: exact matching primal/dual certificates for", count + 1, "games", flush=True)


def components(rains, duration):
    out = []
    for t in rains:
        if not out or t - out[-1][-1] >= duration:
            out.append([])
        out[-1].append(t)
    return tuple(tuple(g) for g in out)


def separated(rains, durations):
    return all(g[-1] - g[0] < d for d in durations[1:]
               for g in components(rains, d))


def optimal_mean(distribution, durations, prices):
    """Backward induction on information sets of a finite weather distribution.

    State is (observed-prefix-compatible rows, next day, expiration). Future
    rows are not known to the action. Values are UNNORMALIZED expected costs.
    """
    rows = tuple(distribution)
    horizon = durations[-1]
    probabilities = tuple(distribution[r] for r in rows)
    sets = [frozenset(r) for r in rows]

    @lru_cache(None)
    def recurse(indices, t, expires):
        if t == horizon:
            return F(0)
        dry = tuple(i for i in indices if t not in sets[i])
        wet = tuple(i for i in indices if t in sets[i])
        answer = recurse(dry, t + 1, max(t + 1, expires)) if dry else F(0)
        if wet:
            if expires > t:
                answer += recurse(wet, t + 1, expires)
            else:
                mass = sum(probabilities[i] for i in wet)
                answer += min(mass * c + recurse(wet, t + 1, t + d)
                              for d, c in zip(durations, prices))
        return answer

    return recurse(tuple(range(len(rows))), 0, 0)


def check_lower():
    durations, prices = (1,), (F(1),)
    distribution = {(0,): F(1)}
    a = b = F(1)
    for height in (1, 2, 3):
        assert sum(distribution.values()) == 1 and min(distribution.values()) > 0
        assert all(r[0] == 0 and r[-1] < durations[-1] and separated(r, durations)
                   for r in distribution)
        assert all(prices[i] < prices[i + 1] and
                   prices[i] / durations[i] > prices[i + 1] / durations[i + 1]
                   for i in range(height - 1))
        off = sum(p * offline(r, durations, prices) for r, p in distribution.items())
        on = optimal_mean(distribution, durations, prices)
        assert 0 < a <= on and 0 < off <= b <= prices[-1]
        print("lower height", height, "inputs", len(distribution),
              "online", on, ">=", a, "offline", off, "<=", b, flush=True)
        if height == 3:
            break
        m = 2
        assert m > max(1, a / b, prices[-1] / b)
        B, M = m * b, m * m
        q = 1 - a / B
        stops = [q**(n - 1) * (1 - q if n < M else 1) for n in range(1, M + 1)]
        assert sum(stops) == 1
        new = {}
        for n, stop in enumerate(stops, 1):
            for children in product(tuple(distribution), repeat=n):
                rain = tuple(t + 2 * j * durations[-1]
                             for j, child in enumerate(children) for t in child)
                probability = stop
                for child in children:
                    probability *= distribution[child]
                new[rain] = new.get(rain, F(0)) + probability
        next_b = sum(p * min(B, n * b) for n, p in enumerate(stops, 1))
        assert next_b == b * (1 - q**m) / (1 - q)
        v = F(0)
        for j in range(1, M + 1):
            v = min(B, a + q * v)
            assert v == B * (1 - q**j)
        a, b = v - prices[-1], next_b
        durations += (2 * M * durations[-1],)
        prices += (B,)
        distribution = new


def threshold_cdf(height, spend, price):
    ratio = F(spend, price)
    numerator = exponential(ratio) - 1
    denominator = Box(exponential(S[height].lo).lo,
                      exponential(S[height].hi).hi) - 1
    raw = numerator / denominator
    return Box(min(1, max(0, raw.lo)), min(1, max(0, raw.hi)))


def check_old_threshold():
    count = 0
    for full_d, full_c in (((1, 3, 8), (2, 4, 7)), ((2, 4, 8), (2, 3, 5))):
        for k in (1, 2, 3):
            ds, cs = full_d[:k], full_c[:k]

            @lru_cache(None)
            def paths(rain, level):
                if not rain:
                    return {(): Box(1)}
                groups = components(rain, ds[level])
                if len(groups) > 1:
                    answer = {(): Box(1)}
                    for group in groups:
                        answer = {left + right: p * q
                                  for left, p in answer.items()
                                  for right, q in paths(group, level).items()}
                    return answer
                if level == 0:
                    buys = []
                    expires = -1
                    for t in rain:
                        if t >= expires:
                            buys.append((t, 0))
                            expires = t + ds[0]
                    return {tuple(buys): Box(1)}
                answer = {}
                for child_path, probability in paths(rain, level - 1).items():
                    cumulative = 0
                    previous = Box(0)
                    for i, (t, typ) in enumerate(child_path):
                        cumulative += cs[typ]
                        current = threshold_cdf(level, cumulative, cs[level])
                        event = unit_clip(current - previous)
                        path = child_path[:i] + ((t, level),)
                        answer[path] = answer.get(path, Box(0)) + probability * event
                        previous = current
                    answer[child_path] = answer.get(child_path, Box(0)) + probability * (1 - previous)
                return answer

            for bits in product((0, 1), repeat=9):
                rain = wet_days(bits)
                if not separated(rain, ds):
                    continue
                law = paths(rain, k - 1)
                mass = sum(law.values(), Box(0))
                assert mass.lo <= 1 <= mass.hi
                mean = Box(0)
                for path, probability in law.items():
                    assert probability.lo >= 0
                    assert all(any(s <= t < s + ds[typ] for s, typ in path) for t in rain), (ds, cs, rain, path, probability.lo, probability.hi)
                    mean += probability * sum(cs[typ] for _, typ in path)
                opt = offline(rain, ds, cs)
                assert mean.hi <= S[k].lo * opt
                count += 1
    assert count == 1699
    print("retained threshold: coverage, mass, arbitrary-start OPT, ratio on", count, "cases", flush=True)


def affine_day(past, t, durations, prices):
    """Enclose the solution up to its first unit-coverage hitting time.

    For x'=b+Ax, coefficients are A^(n-1)b/n!. The series remainder
    after degree N is bounded by ||b||/L times the exponential tail at
    L*y, where L >= ||A||_infinity. This bound holds even beyond the
    hitting point; consequently whole-day root bracketing is legitimate.
    """
    k = len(durations)
    profile = [sum((amount for start, row in enumerate(past)
                    for d, amount in zip(durations, row) if start + d > t + offset), Box(0))
               for offset in (0,) + durations]
    assert profile[0].lo <= 1 and profile[-1].lo == profile[-1].hi == 0
    initial_deficit = 1 - profile[0]
    if initial_deficit.hi <= F(1, 2**52):
        return [Box(0, max(0, initial_deficit.hi)) for _ in durations], Box(0, max(0, initial_deficit.hi) * prices[-1] / S[k].lo)
    a = [S[i + 1] - S[i] for i in range(k)]
    matrix = [[(S[i] if j == i else -a[i] if j > i else Box(0)) / prices[i]
               for j in range(k)] for i in range(k)]
    # Obtain b directly from the endpoint-coverage definition, independently
    # of the Jacobian formula used for the series propagation.
    weighted = [S[i] * (1 - profile[i]) for i in range(k + 1)]
    b = [(weighted[i + 1] - weighted[i]) / prices[i] for i in range(k)]
    norm = max(sum(entry.magnitude() for entry in row) for row in matrix)
    L = max(F(1), norm)
    upper = max(F(0), initial_deficit.hi) * prices[-1] / S[k].lo
    # Rounding the time upwards cannot invalidate its role as upper bracket.
    upper = ceil_grid(upper)
    z = L * upper
    degree = max(32, 2 * ((z.numerator + z.denominator - 1) // z.denominator))
    bnorm = max(v.magnitude() for v in b)
    while True:
        ratio = z / (degree + 2)
        if ratio < 1:
            tail = bnorm / L * z**(degree + 1) / factorial(degree + 1) / (1 - ratio)
            if tail < F(1, 2**80):
                break
        degree += 1
    coefficients = [b]
    for n in range(2, degree + 1):
        prev = coefficients[-1]
        coefficients.append([sum((matrix[i][j] * prev[j] for j in range(k)), Box(0)) / n
                             for i in range(k)])

    def at(time):
        value = [Box(0)] * k
        for coefficient in reversed(coefficients):
            value = [(v + c) * time for v, c in zip(value, coefficient)]
        return [Box(v.lo - tail, v.hi + tail) for v in value]

    # Certify strict monotonicity on the WHOLE bracket, including any
    # affine continuation after the first hit. A pre-hit derivative bound
    # alone would not justify a bisection sign test after a possible recross.
    derivative = Box(0)
    for n in range(degree, 0, -1):
        derivative = derivative * Box(0, upper) + n * sum(coefficients[n - 1], Box(0))
    derivative_tail = k * bnorm * z**degree / factorial(degree) / (1 - z / (degree + 1))
    minimum_speed = derivative.lo - derivative_tail
    assert minimum_speed > 0
    lower = F(0)
    # Maintain a guaranteed bracket, using the certified derivative lower
    # bound when a coverage enclosure straddles one.
    for _ in range(90):
        if upper - lower <= F(1, 2**52):
            break
        middle = (lower + upper) / 2
        value = at(middle)
        coverage = profile[0] + sum(value, Box(0))
        if coverage.hi < 1:
            lower = middle
        elif coverage.lo > 1:
            upper = middle
        else:
            upper = min(upper, middle + max(F(0), 1 - coverage.lo) / minimum_speed)
            lower = max(lower, middle - max(F(0), coverage.hi - 1) / minimum_speed)
            break
    assert lower <= upper
    # Evaluate over the entire time interval, then intersect known physical
    # constraints (nonnegative purchases and <= initial coverage deficit).
    value = at(Box(lower, upper))
    result = [Box(max(F(0), v.lo), min(max(F(0), initial_deficit.hi), v.hi)) for v in value]
    return result, Box(lower, upper)


def check_flow(durations, prices, horizon):
    k = len(durations)
    count = 0
    largest_width = F(0)

    def visit(past, rain, clocks, spending, probabilities):
        nonlocal count, largest_width
        t = len(past)
        if t == horizon:
            opt = offline(rain, durations, prices)
            assert spending.hi <= S[k].lo * opt
            assert sum(clocks, Box(0)).hi <= opt
            for start in range(horizon):
                for d, c in zip(durations, prices):
                    assert sum(clocks[start:min(horizon, start + d)], Box(0)).hi <= c
            count += 1
            return
        # Dry branch: no purchase, no clock. Integral expiration states stay.
        visit(past + [[Box(0)] * k], rain, clocks + [Box(0)], spending, probabilities)
        purchase, clock = affine_day(past, t, durations, prices)
        coverage = sum((amount for start, row in enumerate(past + [purchase])
                        for d, amount in zip(durations, row) if start + d > t), Box(0))
        assert coverage.lo <= 1 <= coverage.hi
        largest_width = max(largest_width, coverage.hi - coverage.lo)
        cost = sum((c * x for c, x in zip(prices, purchase)), Box(0))
        clock_cost = clock * S[k]
        assert max(cost.lo, clock_cost.lo) <= min(cost.hi, clock_cost.hi)
        new_clocks = clocks + [clock]
        for start in range(t + 1):
            for d, c in zip(durations, prices):
                if start + d - 1 == t:
                    assert sum(new_clocks[start:t + 1], Box(0)).hi <= c
        # Independently propagate the rounding distribution, using expiration
        # dates as states. Positive uncovered mass always buys immediately.
        uncovered = sum((p for end, p in probabilities.items() if end <= t), Box(0))
        total_purchase = sum(purchase, Box(0))
        new_probabilities = {end: p for end, p in probabilities.items() if end > t}
        if total_purchase.lo > 0:
            for d, amount in zip(durations, purchase):
                marginal = uncovered * amount / total_purchase
                assert max(marginal.lo, amount.lo) <= min(marginal.hi, amount.hi)
                end = t + d
                new_probabilities[end] = new_probabilities.get(end, Box(0)) + marginal
            total_mass = sum(new_probabilities.values(), Box(0))
            assert total_mass.lo <= 1 <= total_mass.hi
        else:
            # A zero-deficit rain has zero uncovered probability. Enclosures
            # can contain a tiny positive deficit; retain all possible states.
            assert uncovered.lo <= total_purchase.hi and uncovered.hi >= total_purchase.lo
            for d in durations:
                end = t + d
                new_probabilities[end] = new_probabilities.get(end, Box(0)) + Box(0, uncovered.hi)
        assert all(end > t for end in new_probabilities)
        visit(past + [purchase], rain + (t,), new_clocks, spending + cost, new_probabilities)

    visit([], (), [], Box(0), {0: Box(1)})
    assert count == 2**horizon
    # Windows extending past the horizon contain only a suffix; nonnegative
    # clocks make their bounds follow from an ending-at-horizon window, or
    # the full input if the duration exceeds the horizon.
    print("flow", durations, prices, "all", count, "weather strings; max coverage width < 1/10^8:",
          largest_width < F(1, 10**8), flush=True)
    assert largest_width < F(1, 10**8)


def main():
    print("Independent PPP audit: exact rational arithmetic only", flush=True)
    check_games()
    check_lower()
    check_old_threshold()
    check_flow((1, 3), (2, 3), 7)
    check_flow((2, 3, 5), (2, 3, 4), 8)
    check_flow((1, 2, 4, 6), (2, 3, 4, 5), 8)
    print("PASS: every finite assertion checked; unbounded theorem also requires the written proof.", flush=True)


if __name__ == "__main__":
    main()
