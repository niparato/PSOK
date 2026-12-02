"""Independent exact review checks, using only the Python standard library.

No solver code is loaded. Finite checks do not replace the analytic concentration
and conditional-expectation arguments reviewed in REVIEW.md.
"""
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, product

HALF = F(1, 2)
COUNTS = defaultdict(int)


def require(ok, message):
    if not ok:
        raise AssertionError(message)


def ceiling(x):
    return -(-x.numerator // x.denominator)


def horizon_level(h):
    return (2 * h - 1).bit_length()


@lru_cache(None)
def law(n, p):
    """Coefficients of ((1-p)+p*z)^n, by an integer recurrence."""
    a, b = p.numerator, p.denominator
    coefficients = [(b - a) ** n]
    for s in range(n):
        numerator = coefficients[-1] * (n - s) * a
        denominator = (s + 1) * (b - a)
        require(numerator % denominator == 0, 'binomial recurrence integrality')
        coefficients.append(numerator // denominator)
    require(sum(coefficients) == b ** n, 'binomial normalization')
    return tuple(coefficients), b ** n


def probability(n, p, predicate):
    weights, denominator = law(n, p)
    return F(sum(v for s, v in enumerate(weights) if predicate(s)), denominator)


def arithmetic():
    # Verify the coefficient engine against literal outcome-word enumeration.
    for n in range(1, 10):
        for p in (F(1, 4), F(1, 2), F(3, 4)):
            words = [0] * (n + 1)
            for bits in product((0, 1), repeat=n):
                weight = 1
                for bit in bits:
                    weight *= p.numerator if bit else p.denominator - p.numerator
                words[sum(bits)] += weight
            require(tuple(words) == law(n, p)[0], 'literal outcome words')
    # A geometric series and its first moment, derived by shifting the series.
    def moments(x):
        mass = 1 / (1 - x)
        moment = x * mass / (1 - x)
        return mass, moment
    mass, moment = moments(HALF)
    capture = (moment + 6 * (mass - 1)) * 2
    require(capture == 16, 'capture budget coefficient')
    require((mass - 1) / 64 == F(1, 64), 'winner-path union bound')
    for k in range(1, 33):
        screen = 2 * (4 * k * mass + moment + mass)
        require(screen == 16 * k + 8 <= 24 * k, 'expected screen budget')
        require(F(24, 1536) == F(1, 64), 'Markov screen failure')
        require((mass - 1) / 2 ** (4 * k) == F(1, 16 ** k), 'wrong screen union')
        require(sum(j * 4 ** j for j in range(1, k + 1)) <= F(4, 3) * k * 4 ** k,
                'early-phase sum')
        # D in [2^-k, 2^-(k-1)), including the dyadic boundary.
        for d in (F(1, 2 ** k), F(3, 2 ** (k + 1)), F(7, 2 ** (k + 2))):
            require(4 ** k < 4 / d ** 2, 'gap-scale conversion')
    mass8, moment8 = moments(F(1, 8))
    require(mass8 - 1 + moment8 == F(15, 49), 'late-phase series')
    require(F(4, 3) + mass8 - 1 + moment8 < 3, 'total phase coefficient')
    require((1536 + 16) * 3 * 8 == 37248, 'preliminary regret constant')
    require(37248 + 1 <= 40000, 'discarded-cost slack')
    require(F(1, 3) * 8 == F(8, 3), 'wrong-verification geometric sum')
    for h in range(1, 4097):
        level = horizon_level(h)
        require(2 ** (level - 1) < 2 * h <= 2 ** level, 'ceiling log')
        require(F(2 * h ** 3, (2 * h) ** 4) * h / 2 <= HALF, 'discarded regret')
        require(4 * level + 1 + F(8 * level, 3) <= 8 * level, 'final A coefficient')
        if h >= 2:
            require(2 ** level <= h ** 3, 'L <= 3 log2 H')
    for n in range(2, 258):
        size = 1 << (n - 1).bit_length()
        require(size < 2 * n and 2 * (n - 1) >= n, 'capacity and A lower bound')
        require(sum((size >> j) * (j + 6) for j in range(1, size.bit_length())) <= 16 * n,
                'all bracket match budgets')
    COUNTS['arithmetic groups'] += 1


def matrix(n, winner, gaps, nonwinner_preferences):
    p = [[HALF for _ in range(n)] for _ in range(n)]
    others = [i for i in range(n) if i != winner]
    for j, gap in zip(others, gaps):
        p[winner][j], p[j][winner] = HALF + gap, HALF - gap
    for (i, j), value in zip(combinations(others, 2), nonwinner_preferences):
        p[i][j], p[j][i] = value, 1 - value
    require(all(0 < p[i][j] < 1 and p[i][j] + p[j][i] == 1
                for i in range(n) for j in range(n)), 'paper preference matrix')
    require([i for i in range(n) if all(i == j or p[i][j] > HALF for j in range(n))]
            == [winner], 'unique Condorcet winner')
    return p


def bracket(p, k):
    n = len(p)
    size = 1 << (n - 1).bit_length()

    def node(start, width):
        if width == 1:
            return {start: F(1)} if start < n else {None: F(1)}
        left, right = node(start, width // 2), node(start + width // 2, width // 2)
        height = width.bit_length() - 1
        draws = (height + 6) * 4 ** k
        result = defaultdict(F)
        for i, pi in left.items():
            for j, pj in right.items():
                if i is None or j is None:
                    result[j if i is None else i] += pi * pj
                else:
                    win = probability(draws, p[i][j], lambda s: 2 * s >= draws)
                    result[i] += pi * pj * win
                    result[j] += pi * pj * (1 - win)
        require(sum(result.values()) == 1, 'subtree mass')
        return result
    return node(0, size)


def captures():
    ties = cycles = 0
    for n in (2, 3, 4):
        for winner in range(n):
            others = [i for i in range(n) if i != winner]
            for gaps in product((F(1, 4), F(3, 8)), repeat=n - 1):
                for values in product((F(1, 8), F(1, 4), HALF, F(3, 4), F(7, 8)),
                                      repeat=(n - 1) * (n - 2) // 2):
                    p = matrix(n, winner, gaps, values)
                    ties += HALF in values
                    cycles += n == 4 and all(any(p[i][j] > HALF for j in others if j != i)
                                                            for i in others)
                    dist = bracket(p, 2)
                    require(None not in dist and 1 - dist[winner] <= F(1, 64), 'capture failure')
                    COUNTS['bracket distributions'] += 1
    # Five real leaves include a deep bye branch and nonwinner 3-cycles.
    for winner in range(5):
        others = [i for i in range(5) if i != winner]
        vals = [F(3, 4) if (j - i) % 3 == 1 else F(1, 4)
                for i, j in combinations(others, 2)]
        p = matrix(5, winner, (F(1, 4),) * 4, vals)
        for k in (2, 3):
            require(1 - bracket(p, k)[winner] <= F(1, 64), 'five-arm byes')
            COUNTS['bracket distributions'] += 1
    require(ties > 0 and cycles > 0, 'ties and cycles exercised')


def screens():
    for k in (1, 2, 3):
        for r in range(1, 5):
            g = F(1, 2 ** k)
            m = 2 * (4 * k + r) * 4 ** k
            passes = lambda s: F(s, m) >= HALF + g / 2
            eps = F(1, 2 ** (4 * k + r))
            for p in (HALF, HALF - g / 2, F(1, 16)):
                require(probability(m, p, passes) <= eps, 'wrong qualification batch')
                COUNTS['exact batch tails'] += 1
            if g < HALF:
                require(1 - probability(m, HALF + g, passes) <= eps, 'correct batch failure')
                COUNTS['exact batch tails'] += 1


def certified(n, wins, level):
    # Direct rational translation of n*(mean-1/2)^2 >= 2L.
    return n > 0 and F(wins, n) > HALF and n * (F(wins, n) - HALF) ** 2 >= 2 * level


def boundaries():
    for level in (1, 3, 8, 12):
        for p in (F(1, 8), HALF, F(5, 8), F(3, 4), F(15, 16)):
            d = p - HALF
            threshold = ceiling(8 * level / d ** 2) if d > 0 else None
            for n in range(1, 257):
                for s in range(n + 1):
                    good = n * (F(s, n) - p) ** 2 < 2 * level
                    cert = certified(n, s, level)
                    require(not (good and cert) or p > HALF, 'good wrong certificate')
                    if good and threshold is not None and n >= threshold:
                        require(cert, 'forced certification on good prefix')
                    COUNTS['certificate grid points'] += 1
    # Verify exact first-hit probabilities, including an attainable crossing.
    for p in (F(1, 4), HALF, F(3, 4), F(15, 16)):
        h, level = 512, horizon_level(512)
        a, b = p.numerator, p.denominator
        alive = {0: 1}
        hits = F(0)
        surviving = F(1)
        for n in range(1, h + 1):
            nxt = defaultdict(int)
            hit = 0
            for s, count in alive.items():
                for new_s, weight in ((s, b - a), (s + 1, a)):
                    if certified(n, new_s, level):
                        hit += count * weight
                    else:
                        nxt[new_s] += count * weight
            hits += F(hit, b ** n)
            surviving = F(sum(nxt.values()), b ** n)
            require(hits + surviving == 1, 'first passage conservation')
            alive = nxt
            if p > HALF and n == ceiling(8 * level / (p - HALF) ** 2):
                require(surviving <= F(1, h), 'confidence stopping-time check')
        if p <= HALF:
            require(hits <= F(1, h), 'false first-certificate probability')
        else:
            require(hits > 0, 'nonvacuous correct crossing')
        COUNTS['first-passage distributions'] += 1


def full_histories(h, p):
    """Per-duel state enumeration, including every horizon cut (two arms).

    States: (stage, incumbent, batch index, local draws, local wins).
    Integer weights share denominator p.denominator**time. These horizons
    provably end before either phase-1 budget can bind.
    """
    level = horizon_level(h)
    require(h <= 32 * level and h < 1536 * 2 * 4, 'short-run budget precondition')
    a, b = p.numerator, p.denominator
    winner = 0 if p > HALF else 1
    states = {('capture', -1, 0, 0, 0): 1}
    regret_units = 0
    wrong_self_mass = 0
    for t in range(h):
        nxt = defaultdict(int)
        units = 0
        for state, weight in states.items():
            stage, c, r, n, s = state
            if stage == 'self':
                units += weight * (0 if c == winner else 2)
                wrong_self_mass += int(c != winner) * weight
                nxt[state] += b * weight
                continue
            units += weight
            numerator = a if stage == 'capture' or c == 0 else b - a
            for bit, outcome_weight in ((0, b - numerator), (1, numerator)):
                nn, ss = n + 1, s + bit
                new_state = (stage, c, r, nn, ss)
                if stage == 'capture' and nn == 28:
                    new_state = ('screen', 0 if 2 * ss >= nn else 1, 1, 0, 0)
                elif stage == 'screen' and nn == 8 * (4 + r):
                    new_state = ('verify', c, 0, 0, 0) if F(ss, nn) >= F(3, 4) else ('screen', c, r + 1, 0, 0)
                elif stage == 'verify' and certified(nn, ss, level):
                    new_state = ('self', c, 0, 0, 0)
                nxt[new_state] += weight * outcome_weight
        regret_units = b * (regret_units + units)
        states = nxt
        require(sum(states.values()) == b ** (t + 1), 'full policy probability conservation')
    d = abs(p - HALF)
    regret = F(regret_units, b ** h) * d / 2
    require(0 <= regret <= h * d, 'paper weighted regret range')
    # Both logs are replaced by smaller exact integer quantities: a stronger test.
    require(regret <= 80000 / d ** 2 + 24 * (h.bit_length() - 1) / d,
            'claimed regret bound on full histories')
    COUNTS['full policy horizon distributions'] += 1
    return wrong_self_mass > 0


def long_traces():
    """Deterministic positive-probability histories exercise large budgets.

    Always capture arm 0, pass every screen batch, but alternate verification
    outcomes. All these words have positive probability on every legal matrix.
    This forces failures, retries, and retained verification counts.
    """
    level = horizon_level(100000)
    retained_n = retained_s = 0
    for k in range(1, 5):
        # Actual N=2 capture and screen words can be all wins for arm 0.
        capture_draws = 7 * 4 ** k
        batch_draws = 2 * (4 * k + 1) * 4 ** k
        require(batch_draws <= 1536 * 2 * k * 4 ** k, 'long screen admits first batch')
        require(capture_draws <= 16 * 2 * 4 ** k, 'long capture cap')
        old_n = retained_n
        for _ in range(8 * level * 4 ** k):
            retained_n += 1
            retained_s += retained_n % 2
            require(not certified(retained_n, retained_s, level), 'tie trace cannot certify')
        require(retained_n - old_n == 8 * level * 4 ** k, 'per-visit new-duel cap')
    require(retained_n > 8 * level * 4 ** 4, 'cross-phase counts retained')
    # All-zero screen batches: stop BEFORE the next indivisible batch exceeds budget.
    for k in (1, 2, 4):
        spent = 0
        r = 1
        budget = 1536 * 2 * k * 4 ** k
        while spent + 2 * (4 * k + r) * 4 ** k <= budget:
            spent += 2 * (4 * k + r) * 4 ** k
            r += 1
        require(spent <= budget < spent + 2 * (4 * k + r) * 4 ** k, 'total screen budget refusal')
        COUNTS['screen budget traces'] += 1
    COUNTS['retained-count phase traces'] += 4


def main():
    arithmetic()
    captures()
    screens()
    boundaries()
    any_wrong = False
    for h in (1, 27, 28, 29, 67, 68, 69, 96, 146, 160, 192, 256):
        for p in (F(1, 16), F(1, 4), F(3, 4), F(15, 16)):
            any_wrong |= full_histories(h, p)
    require(any_wrong, 'wrong self-play histories really exercised')
    long_traces()
    print('PASS: independent integer/Fraction checks; no random sampling or floating point.')
    for name, count in COUNTS.items():
        print(f'  {name}: {count}')
    print('Finite tests support the claim; general concentration and reach arguments require the written proof.')


if __name__ == '__main__':
    main()
