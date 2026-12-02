"""Independent exact audit of the BAR claim, using only the standard library.

The source model is paper.txt sections 2.1 and 2.3: independent Bernoulli
rewards, a retained m-set, expected retained-mean loss, and cumulative gaps.
No solver code is imported.  The finite optimization uses sufficient reward
counts, likelihoods relative to fair coins, and a bottom-up state enumeration.
It does not assume the transcript inequalities in PROOF.md.
"""
from fractions import Fraction as Q
from itertools import combinations
from math import comb


def require(condition, description):
    if not condition:
        raise AssertionError(description)


def audit_constants():
    cases = 0
    for s in list(range(2, 65)) + [16385, 32768, 10**6]:
        for b in {s, s + 1, s * s}:
            n, m, horizon = s**2, s**2 - 1, b**2
            tolerance = Q(1, 128 * n * b)
            small, large = Q(1, 16 * b), Q(s, 32 * b)
            require(1 <= m < n and 0 < small <= large <= Q(1, 4),
                    'admissible arms, means, gaps')
            require(Q(1, 2) + large <= 1, 'Bernoulli distributions exist')
            # Integer square roots are known algebraically, not approximated.
            require(horizon == b*b and n == s*s, 'square identities')
            a = 2 * small * b + 4 * small**2 * horizon
            c = 2 * large * Q(b, s) + 4 * large**2 * Q(horizon, n)
            require((a, c) == (Q(9, 64), Q(17, 256)), 'penalty constants')
            # U+V >= (1-1/n)-a-c + p/n, for every p in [0,1].
            require(1 - Q(1, n) - a - c >= Q(139, 256), 'tradeoff intercept')
            require(Q(1, n) > 0, 'tradeoff slope')
            error_budget = n * tolerance / small
            require(error_budget == Q(1, 8), 'retention error budget')
            require(Q(139, 256) - error_budget == Q(107, 256) > Q(1, 4),
                    'normalized regret bound')
            lower = large * horizon / 4
            scale = Q((n-m)**2, n) / tolerance
            require(lower == Q(s*b, 128), 'claimed regret')
            require(scale == 128*b and lower/scale == Q(s, 16384),
                    'conjectured scale and ratio')
            cases += 1
    print(f'PASS: exact parameter arithmetic on {cases} parameter pairs; affine p bound.')


def audit_path_densities():
    gaps = {Q(k, 128) for k in range(1, 33)}
    gaps.update([Q(1, 80), Q(3, 160)])
    for s, b in [(2, 2), (2, 3), (3, 3), (3, 9), (17, 289)]:
        gaps.update([Q(1, 16*b), Q(s, 32*b)])
    checked = 0
    for h in sorted(gaps):
        for count in range(33):
            # Enumerating counts covers every binary ordering up to length 32.
            for successes in range(count + 1):
                failures = count - successes
                density = (1 + 2*h)**successes * (1 - 2*h)**failures
                signed = successes - failures
                require(density >= 1 + 2*h*signed - 4*h*h*count,
                        'signed likelihood lower bound')
                require(density >= 1 - 2*h*abs(signed) - 4*h*h*count,
                        'absolute likelihood lower bound')
                checked += 1
    print(f'PASS: {checked} exact path-density inequalities (lengths 0..32).')


def next_counts(state, arm, bit, symmetric):
    result = list(state)
    wins, losses = result[arm]
    result[arm] = (wins + bit, losses + 1 - bit)
    return tuple(sorted(result) if symmetric else result)


def exhaustive_experiment(n, horizon, small, large, symmetric):
    """Minimize sum_i P_i^small(early discard i) + mean normalized regret.

    At a reference-law history every next bit has probability 1/2.  A state's
    density for alternative i is (1+2h)^wins_i (1-2h)^losses_i.
    Thus a stop costs that density for its discarded arm. A pull costs the
    sum of densities for alternatives on which the arm is suboptimal, /nL.
    Future values are averaged with FAIR probabilities, not tilted ones.
    Counts determine all densities and continuation costs; past costs are
    already paid. Hence merging histories loses no history-dependent policy.
    Sorting counts is optional arm-permutation symmetry, not a policy cutoff.
    Randomized choices cannot beat the minimum of deterministic choices.
    """
    root = ((0, 0),) * n
    layers = [{root}]
    for _ in range(horizon):
        layers.append({next_counts(state, arm, bit, symmetric)
                       for state in layers[-1]
                       for arm in range(n) for bit in (0, 1)})
    if not symmetric:
        require(sum(map(len, layers)) == comb(2*n + horizon, horizon),
                'all labeled count states enumerated')
    density = {h: {(w, l): (1 + 2*h)**w * (1 - 2*h)**l
                   for w in range(horizon + 1)
                   for l in range(horizon + 1 - w)}
               for h in {small, large}}
    values = {state: Q(0) for state in layers[-1]}
    decisions = {}
    for t in range(horizon - 1, -1, -1):
        current = {}
        for state in layers[t]:
            small_weights = [density[small][pair] for pair in state]
            large_weights = [density[large][pair] for pair in state]
            choices = [(weight, 'stop', i) for i, weight in enumerate(small_weights)]
            total_weight = sum(large_weights)
            for arm in range(n):
                immediate = (total_weight - large_weights[arm]) / (n*horizon)
                successors = [next_counts(state, arm, bit, symmetric) for bit in (0, 1)]
                choices.append((immediate + sum(values[x] for x in successors)/2,
                                'pull', arm))
            best, kind, arm = min(choices)
            current[state] = best
            decisions[state] = (kind, arm)
        values = current
    optimum = values[root]
    require(optimum >= Q(139, 256), 'exhaustive finite tradeoff')
    print(f'PASS: n={n}, L={horizon}, symmetry={symmetric}, '
          f'{sum(map(len, layers))} states; exact min(U+V)={optimum}.')

    def witness(history):
        counts = tuple((sum(bit for a, bit in history if a == i),
                        sum(1-bit for a, bit in history if a == i)) for i in range(n))
        if len(history) == horizon:
            return 'stop', 0
        if symmetric:
            order = sorted(range(n), key=lambda i: (counts[i], i))
            key = tuple(counts[i] for i in order)
            kind, arm = decisions[key]
            return kind, order[arm]
        return decisions[counts]

    return optimum, witness


def audit_policy(n, horizon, small, large, policy):
    """Enumerate every binary reward history of an actual adaptive policy.

    Compute probabilities by multiplying the ORIGINAL Bernoulli probabilities
    on each instance, independently of the density-based optimization.
    """
    # Instance 0 is fair; next n raise one arm by small, last n by large.
    means = [[Q(1, 2)] * n]
    for h in (small, large):
        for i in range(n):
            row = [Q(1, 2)] * n
            row[i] += h
            means.append(row)
    mass = [Q(0)] * len(means)
    regret = [Q(0)] * len(means)
    loss = [Q(0)] * len(means)
    early_errors = [Q(0)] * n
    second = [Q(0)] * n
    pulls = [Q(0)] * n
    expected_time = Q(0)

    def visit(history, probabilities):
        nonlocal expected_time
        kind, arm = policy(history)
        require(0 <= arm < n and kind in ('stop', 'pull'), 'legal policy action')
        if len(history) == horizon:
            require(kind == 'stop', 'finite witness horizon')
        if kind == 'pull':
            for bit in (0, 1):
                weights = [p * (row[arm] if bit else 1-row[arm])
                           for p, row in zip(probabilities, means)]
                visit(history + ((arm, bit),), weights)
            return
        retained = set(range(n)) - {arm}
        require(len(retained) == n-1, 'legal retained set')
        t = len(history)
        counts = [sum(a == i for a, _ in history) for i in range(n)]
        signed = [sum(2*b-1 for a, b in history if a == i) for i in range(n)]
        expected_time += probabilities[0] * t
        for i in range(n):
            pulls[i] += probabilities[0] * counts[i]
            second[i] += probabilities[0] * signed[i]**2
        for k, (p, row) in enumerate(zip(probabilities, means)):
            mass[k] += p
            best = max(row)
            regret[k] += p * sum(best-row[a] for a, _ in history)
            loss[k] += p * (best - max(row[i] for i in retained))
            if k:
                h = small if k <= n else large
                i = (k-1) % n
                expected_ratio = (1+2*h)**((counts[i]+signed[i])//2)
                expected_ratio *= (1-2*h)**((counts[i]-signed[i])//2)
                require(p / probabilities[0] == expected_ratio, 'adaptive path density')
        if t < horizon:
            early_errors[arm] += probabilities[1+arm]

    visit((), [Q(1)] * len(means))
    require(all(p == 1 for p in mass), 'probability normalization on every instance')
    require(second == pulls and sum(pulls) == expected_time <= horizon,
            'individual and summed martingale square identities')
    require(all(small * early_errors[i] <= loss[1+i] for i in range(n)),
            'early errors are charged to actual retained-mean loss')
    u = sum(early_errors)
    v = sum(regret[1+n:]) / (n * large * horizon)
    require(u+v >= Q(139, 256), 'direct policy-tree tradeoff')
    return u+v


def main():
    audit_constants()
    audit_path_densities()
    # Verify all m-subsets really are single-arm omissions in the test cases.
    for n in (4, 9):
        retained_sets = list(combinations(range(n), n-1))
        require(len(retained_sets) == n and
                {tuple(sorted(set(range(n))-set(s))) for s in retained_sets}
                == {(i,) for i in range(n)}, 'all legal outputs enumerated')
    smallest = []
    for s, b, symmetric in [(2, 2, False), (2, 2, True), (3, 3, True)]:
        n, horizon = s*s, b*b
        small, large = Q(1, 16*b), Q(s, 32*b)
        optimum, witness = exhaustive_experiment(n, horizon, small, large, symmetric)
        require(audit_policy(n, horizon, small, large, witness) == optimum,
                'independent reward-tree evaluation of optimum')
        tolerance = Q(1, 128*n*b)
        require((optimum - n*tolerance/small) * large*horizon >= Q(s*b, 128),
                'finite tradeoff implies claimed regret under retention constraint')
        if s == 2:
            smallest.append(optimum)
    require(smallest[0] == smallest[1], 'labeled/symmetry optimizations agree')

    # Additional history-dependent early exits, including data-selected discards.
    policies = [lambda hist: ('stop', 0)]
    for seed in range(12):
        def adaptive(hist, seed=seed):
            signs = [sum(2*b-1 for a, b in hist if a == i) for i in range(4)]
            discard = min(range(4), key=lambda i: (signs[i], (i+seed) % 4))
            if len(hist) == 4 or (len(hist) >= seed % 4 and min(signs) < -(seed % 2)):
                return 'stop', discard
            return 'pull', (sum((a+1)*(b+1) for a, b in hist) + seed) % 4
        policies.append(adaptive)
    for policy in policies:
        audit_policy(4, 4, Q(1, 32), Q(1, 32), policy)
    print('PASS: direct original-law reward-tree checks of optimal witnesses and '
          '13 additional early/adaptive policies.')
    print('SURVIVES: all exact finite checks passed. The unbounded-parameter and '
          'arbitrary-stopping-time statements still rely on the written proof.')


if __name__ == '__main__':
    main()
