"""Independent, exact checks of PROOF.md, starting from paper.txt section 2.1.

No solver/checker imports. Logs are enclosed by rational atanh series, not
floating point. Finite max-inf problems are tests, not continuous optimizations.
The separate continuous two-arm test uses a certified Lipschitz grid bound.
"""
from fractions import Fraction as Q
from functools import cache
from itertools import combinations_with_replacement, product


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def unit_log(x):
    """Enclose log(x), 1 <= x <= 2, using 24 positive series terms.

    y=(x-1)/(x+1); log(x)=2 sum_{j>=0} y^(2j+1)/(2j+1).
    The omitted tail is at most 2*y^49/(49*(1-y*y)).
    """
    require(1 <= x <= 2, "log range reduction")
    y = (x - 1) / (x + 1)
    power, partial = y, Q(0)
    for j in range(24):
        partial += 2 * power / (2 * j + 1)
        power *= y * y
    return partial, partial + 2 * power / (49 * (1 - y * y))


LOG2 = unit_log(Q(2))


@cache
def log_interval(x):
    x = Q(x)
    require(x > 0, "nonpositive logarithm")
    if x < 1:
        lo, hi = log_interval(1 / x)
        return -hi, -lo
    exponent = 0
    while x >= 2:
        x /= 2
        exponent += 1
    lo, hi = unit_log(x)
    return lo + exponent * LOG2[0], hi + exponent * LOG2[1]


def twice_kl(mean, variance, other_mean, other_variance):
    """Paper C.1 Gaussian KL formula, before optimizing any parameter."""
    require(variance > 0 and other_variance > 0, "Gaussian variance")
    lo, hi = log_interval(Q(other_variance) / variance)
    rational = (Q(variance) + (mean - other_mean) ** 2) / other_variance - 1
    return lo + rational, hi + rational


def simplex_grid(k, denominator):
    # A multiset of denominator arm labels is an allocation, including faces.
    for labels in combinations_with_replacement(range(k), denominator):
        yield tuple(Q(labels.count(a), denominator) for a in range(k))


def best_arm(means):
    winners = [a for a, x in enumerate(means) if x == max(means)]
    require(len(winners) == 1, "true instance must have unique best arm")
    return winners[0]


def is_alternative(means, b):
    # The paper excludes b from argmax: a tie with b is NOT an alternative.
    return means[b] < max(means)


def variance_checks():
    count = 0
    for mean, variance, target in product(
        (Q(-2), Q(1, 3)), (Q(1, 4), Q(1), Q(9)),
        (Q(-1), Q(0), Q(5, 2))
    ):
        moment = variance + (mean - target) ** 2
        optimal = twice_kl(mean, variance, target, moment)
        require(optimal == log_interval(moment / variance), "minimum KL formula")
        known = twice_kl(mean, variance, target, variance)
        require(known == ((mean - target) ** 2 / variance,) * 2, "known KL")
        # The derivative of twice KL in s is (s-moment)/s^2.
        for multiplier in (Q(1, 4), Q(1, 2), Q(1), Q(3, 2), Q(4)):
            s = moment * multiplier
            derivative = (s - moment) / s ** 2
            require((derivative > 0) == (s > moment), "right derivative sign")
            require((derivative < 0) == (s < moment), "left derivative sign")
            value = twice_kl(mean, variance, target, s)
            if s != moment:
                require(value[0] > optimal[1], "variance perturbation lowers KL")
            count += 1
    return count


def finite_max_inf_checks():
    cases = alternatives = 0
    for k in (2, 3):
        weights = tuple(simplex_grid(k, 6))
        require((Q(1, k),) * k in weights, "uniform allocation missing")
        for base in ((0,) + (-1,) * (k - 1), (1,) + (-2,) * (k - 1)):
            for shift in range(k):
                means = base[shift:] + base[:shift]
                b = best_arm(means)
                candidates = [x for x in product(range(-2, 3), repeat=k)
                              if is_alternative(x, b)]
                require(candidates, "empty strict alternative grid")
                for variances in product((Q(1, 4), Q(4)), repeat=k):
                    rows = []
                    for target in candidates:
                        known, logs = [], []
                        for a in range(k):
                            known.append(twice_kl(means[a], variances[a], target[a],
                                                  variances[a])[0])
                            s = variances[a] + (means[a] - target[a]) ** 2
                            logs.append(twice_kl(means[a], variances[a], target[a], s))
                        # Polynomial multiplication independently exposes all
                        # nonnegative higher terms of product(1+q).
                        coefficients = [Q(1)]
                        for q in known:
                            nxt = [Q(0)] * (len(coefficients) + 1)
                            for degree, value in enumerate(coefficients):
                                nxt[degree] += value
                                nxt[degree + 1] += value * q
                            coefficients = nxt
                        require(coefficients[1] == sum(known), "linear coefficient")
                        require(all(c >= 0 for c in coefficients), "negative product term")
                        rows.append((known, logs, sum(coefficients)))
                    # Direct weighted sums of certified KL intervals, not
                    # exponentiated allocation costs or solver code.
                    known2, unknown2_lo, unknown2_hi = Q(0), Q(0), Q(0)
                    for w in weights:
                        ka = min(sum(w[a] * row[0][a] for a in range(k)) for row in rows)
                        jl = min(sum(w[a] * row[1][a][0] for a in range(k)) for row in rows)
                        ju = min(sum(w[a] * row[1][a][1] for a in range(k)) for row in rows)
                        known2 = max(known2, ka)
                        unknown2_lo = max(unknown2_lo, jl)
                        unknown2_hi = max(unknown2_hi, ju)
                    require(0 < unknown2_lo <= unknown2_hi < known2,
                            "finite rate positivity/order")
                    for known, logs, polynomial in rows:
                        require(known2 <= sum(known), "sup-inf pointwise step")
                        require(polynomial >= 1 + known2, "product certificate")
                    rhs_hi = log_interval(1 + known2)[1] / k
                    require(unknown2_lo >= rhs_hi, "uniform-weight lower bound (1)")
                    require(known2 / unknown2_lo <= k * (1 + known2), "ratio bound (2)")
                    gap = min(means[b] - means[a] for a in range(k) if a != b)
                    require(known2 >= Q(gap * gap, 4 * k * max(variances)),
                            "positive known-rate bound")
                    cases += 1
                    alternatives += len(rows)
    return cases, alternatives


def continuous_two_arm_checks():
    cases = 0
    for gap, sigmas in product((Q(1, 2), Q(1), Q(3), Q(8)),
                              ((Q(1), Q(1)), (Q(1, 2), Q(2)))):
        means = (Q(0), -gap)
        variances = tuple(s * s for s in sigmas)
        # Exact continuous known rate from minimizing the pair quadratic and
        # optimizing w. Both standard deviations here are rational.
        i = gap * gap / (2 * sum(sigmas) ** 2)
        optimal_w = (sigmas[0] / sum(sigmas), sigmas[1] / sum(sigmas))
        p = tuple(optimal_w[a] / variances[a] for a in range(2))
        t = sum(p[a] * means[a] for a in range(2)) / sum(p)
        value = sum(p[a] * (means[a] - t) ** 2 for a in range(2)) / 2
        require(value == i, "exact known optimal value")
        for w in simplex_grid(2, 32):
            a, c = w[0] / variances[0], w[1] / variances[1]
            pair = gap * gap * a * c / (2 * (a + c))
            require(pair <= i, "known allocation optimum")
        # Lemma 3 reduces the uniform-allocation unknown infimum to a tied
        # mean in [-gap,0]. Strict alternatives approach that tie by continuity.
        # Each derivative w*(t-mu)/(v+(t-mu)^2) has magnitude <= w/(2*sigma).
        lipschitz = sum(Q(1, 4) / s for s in sigmas)
        mesh = 128
        samples = []
        for j in range(mesh + 1):
            target = -gap + gap * Q(j, mesh)
            samples.append(sum(log_interval(1 + (means[a] - target) ** 2 /
                                                   variances[a])[0]
                               for a in range(2)) / 4)
        lower_j = min(samples) - lipschitz * gap / (2 * mesh)
        require(lower_j > log_interval(1 + 2 * i)[1] / 4,
                "continuous uniform lower bound fails to certify (1)")
        cases += 1
    return cases


def growing_instance_checks():
    rivals_checked = reversals = allocations = 0
    for n in range(1, 9):
        m, k = n ** 3, n ** 3 + 1
        means = [0] + [-n] * m
        b = best_arm(means)
        require(b == 0, "construction best arm")
        for j in range(1, k):
            target = means.copy()
            target[j] = n
            new_variances = [1 + (x - y) ** 2 for x, y in zip(means, target)]
            require(is_alternative(target, b) and best_arm(target) == j,
                    "construction is not a strict alternative")
            require(all(s > 0 for s in new_variances), "alternative variance positivity")
            moved = [a for a in range(k) if target[a] != means[a]]
            require(moved == [j] and new_variances[j] == 1 + 4 * n * n,
                    "single-rival modification")
            known = twice_kl(means[j], Q(1), target[j], Q(1))
            unknown = twice_kl(means[j], Q(1), target[j], Q(new_variances[j]))
            require(known == (4 * n * n,) * 2, "construction known cost")
            require(unknown == log_interval(1 + 4 * n * n), "construction unknown cost")
            rivals_checked += 1
        if n <= 2:
            for w in simplex_grid(k, 4):
                j = min(range(1, k), key=lambda a: w[a])
                require(m * w[j] <= sum(w[1:]) <= 1, "least-weight rival")
                require(w[j] * 2 * n * n <= Q(2 * n * n, m), "weighted known upper")
                require(w[j] * log_interval(1 + 4 * n * n)[1] / 2 <= Q(2 * n, m),
                        "weighted unknown upper")
                allocations += 1
        for z, y in product((Q(j, 2) for j in range(-4 * n, 4 * n + 1)), repeat=2):
            if y > z:
                u = y + n
                require(u - z > n, "strict reversal displacement")
                require(2 * (u * u + z * z) == (u - z) ** 2 + (u + z) ** 2,
                        "reversal square identity")
                require(u * u + z * z > Q(n * n, 2), "known lower certificate")
                reversals += 1
        lower_i = Q(n * n, 4 * k)
        upper_i = Q(2 * n * n, m)
        upper_j = Q(2 * n, m)
        require(0 < lower_i <= upper_i, "rate interval")
        require(1 + 4 * n * n <= (1 + 2 * n) ** 2, "log upper algebra")
        require(log_interval(1 + 4 * n * n)[1] / (2 * m) <= upper_j,
                "unknown rate upper")
        require(1 / upper_i == Q(n, 2), "known time bound")
        require(1 / upper_j == Q(n * n, 2), "unknown time bound")
        require(lower_i / upper_j == Q(n * m, 8 * k) >= Q(n, 16), "ratio bound")
    return rivals_checked, reversals, allocations


def main():
    require(not is_alternative((0, 0), 0), "best-arm ties wrongly admitted")
    # Exercise both signs of logarithms and the integral inequalities in the proof.
    require(log_interval(1) == (0, 0), "log(1)")
    for t in (Q(1, 100), Q(1, 2), Q(1), Q(10), Q(1000)):
        lo, hi = log_interval(1 + t)
        require(t / (1 + t) < lo <= hi < t, "log integral bounds")
        require(log_interval(1 / (1 + t)) == (-hi, -lo), "log reciprocal")
    print(f"PASS: {variance_checks()} direct Gaussian variance/derivative checks")
    cases, rows = finite_max_inf_checks()
    print(f"PASS: {cases} finite max-inf problems; {rows} strict alternative rows")
    print(f"PASS: {continuous_two_arm_checks()} continuous two-arm certificates")
    rivals, reversals, allocations = growing_instance_checks()
    print(f"PASS: growing construction n=1..8; {rivals} rebuilt strict alternatives; "
          f"{reversals} reversals; {allocations} allocations")
    print("SURVIVES: all independent checks passed (integer/Fraction arithmetic only).")
    print("Finite tests do not establish the general theorem or its limits; those require the proof.")


if __name__ == "__main__":
    main()
