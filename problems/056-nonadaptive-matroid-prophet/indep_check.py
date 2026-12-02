"""Independent exact review of PROOF.md, from paper.txt Definitions 2.1--2.4.
No solver-checker imports. Run: py -3.12 tools/indep_check.py
Finite experiments supplement the analytic review; they are not a universal proof.
"""
from fractions import Fraction as F
from itertools import product
from math import prod

A = F(23, 50)
COUNTS = {}


def require(ok, context):
    if not ok:
        raise AssertionError(context)


def exponential(t, degree=40):
    """Enclose exp(t) by positive terms and a geometric tail majorant."""
    require(0 <= t < degree+2, ('exponential domain', t))
    term = partial = F(1)
    for j in range(1, degree+1):
        term *= t/j
        partial += term
    return partial, partial + term*t/(degree+1)/(1-t/(degree+2))


def constants():
    left, right = F(0), F(1)
    for _ in range(40):
        mid = (left+right)/2
        lo, hi = exponential(mid)
        if 4*hi < 5+3*mid:
            left = mid
        elif 4*lo > 5+3*mid:
            right = mid
        else:
            raise AssertionError('Insufficient exponential precision')
    alo = (2-1/exponential(left)[0])/3
    ahi = (2-1/exponential(right)[1])/3
    require(0 < alo < ahi < A < F(1, 2), 'alpha enclosure')
    require(F(2178, 1000) < 1/ahi < 1/alo < F(2180, 1000), 'ratio range')
    require(exponential(F(1, 2), 3)[0] == F(79, 48), 'degree-three certificate')
    require(F(254, 553) < A, 'comparison with A')
    # Coefficients after exp(-t)=4/(5+3t); alpha=N/D, ascending powers.
    num, den = (4, 10, 6), (10, 21, 9)
    require(tuple(2*d-3*n for n, d in zip(num, den)) == (8, 12, 0), 'optimizer identity 1')
    require(tuple(d-2*n for n, d in zip(num, den)) == (2, 1, -3), 'optimizer identity 2')
    require(tuple(d-v for d, v in zip(den, (8, 20, 12))) == (2, 1, -3), 'optimizer identity 2 RHS')
    for d in range(1, 9):
        t = A*d
        term, polynomial = F(1), F(d)
        for j in range(1, d):
            term *= t/j
            polynomial += (d-j)*term
        bound = t-d+polynomial/exponential(t, 16)[0]
        require(bound < (2 if d < 3 else 1)*(1-2*A), ('finite excess certificate', d))
    require(exponential(A, 16)[1] < F(8, 5), 'large-d exponential bound')
    require(F(4, 5)**9/2 < 1-2*A, 'large-d geometric bound')
    for h in range(1, 101):
        require(2**h >= 2*h and 4*h >= 2*(h+1), ('integer tail bound and induction', h))
    t = F(19, 20)
    lo, hi = exponential(t, 16)
    require(2-(2+t)/lo > 4*A-1, 'cap-three mean certificate')
    require(1-(1+t+t*t/2)/hi < 1-2*A, 'cap-three tail certificate')
    print('Constants: eight J16 tests, U16 bounds, optimizer identities and root enclosure passed.', flush=True)
    return alo, ahi


def partitions(elements):
    """Unordered partitions represented by disjoint bit masks."""
    if not elements:
        yield ()
        return
    first = elements & -elements
    rest = elements ^ first
    sub = rest
    while True:
        for tail in partitions(rest ^ sub):
            yield (first | sub,) + tail
        if sub == 0:
            break
        sub = (sub-1) & rest


def systems(n, only_k=None):
    for blocks in partitions((1 << n)-1):
        for k in ([only_k] if only_k is not None else range(1, n+1)):
            for ranks in product(*(range(1, min(k, b.bit_count())+1) for b in blocks)):
                yield blocks, ranks, k


def feasible_masks(n, blocks, ranks, k):
    return {s for s in range(1 << n) if s.bit_count() <= k and
            all((s & b).bit_count() <= r for b, r in zip(blocks, ranks))}


def greedy_table(n, feasible):
    result = []
    for flags in range(1 << n):
        chosen = 0
        for j in range(n):
            bit = 1 << j
            if flags & bit and chosen | bit in feasible:
                chosen |= bit
        result.append(chosen)
    return result


def weights(numerators, denominator):
    result = [1]
    for p in numerators:
        result = [v*(denominator-p) for v in result] + [v*p for v in result]
    require(sum(result) == denominator**len(numerators), 'probability normalization')
    return result


def bernoulli_law(ps):
    law = [F(1)]
    for p in ps:
        out = [F(0)]*(len(law)+1)
        for j, q in enumerate(law):
            out[j] += q*(1-p)
            out[j+1] += q*p
        law = out
    return law


def prefix_structure(n, blocks, ranks, k):
    target = next(i for i, b in enumerate(blocks) if b & (1 << (n-1)))
    r = ranks[target]
    d = k-r
    ok = feasible_masks(n, blocks, ranks, k)
    chosen = greedy_table(n-1, ok)
    rows = []
    for flags, selected in enumerate(chosen):
        local = (selected & blocks[target]).bit_count()
        outside = selected.bit_count()-local
        raw = [(flags & b).bit_count() for b in blocks]
        capped = [min(c, r0) for c, r0 in zip(raw, ranks)]
        external = sum(capped)-capped[target]
        fail = selected | (1 << (n-1)) not in ok
        require(selected.bit_count() == min(k, sum(capped)), ('local-only count', blocks, ranks, k, flags))
        require(fail == (sum(capped) >= k or raw[target] >= r), 'feasibility formula')
        require(min(external, d) <= outside <= external, 'external sandwich')
        require(r*fail <= local+max(0, outside-d), 'pathwise excess charge')
        for s in range(1, d+1):
            require((outside < s) == (external < s), 'shortfall event identity')
        if r == 1 and k in (2, 3):
            x = sum((int(c > 0) if ranks[b] == 1 else c)
                    for b, c in enumerate(raw) if b != target)
            event = outside == k
            require(outside == min(x, k-1)+event, 'small-cap count identity')
            require(not event or x >= k, 'small-cap event inclusion')
            require(fail == local+event, 'small-cap disjoint events')
        rows.append((local, outside, int(fail)))
    for flags in range(1 << (n-1)):
        for j in range(n-1):
            larger = flags | (1 << j)
            require(rows[flags][2] <= rows[larger][2], 'feasibility monotonicity')
            for s in range(1, d+1):
                require((rows[larger][1] < s) <= (rows[flags][1] < s), 'shortfall-event monotonicity')
    return rows, chosen, target, d


def prefix_probability_test(n, blocks, ranks, k, data, nums):
    rows, chosen, target, d = data
    w = weights(nums, 3)
    W = 3**(n-1)
    ext = [j for j in range(n-1) if not blocks[target] & (1 << j)]
    marg = [sum(v for v, selected in zip(w, chosen) if selected & (1 << j)) for j in ext]
    independent = bernoulli_law([F(p, W) for p in marg])
    mean = F(sum(marg), W)
    require(mean == sum((F(v*row[1], W) for v, row in zip(w, rows)), F(0)), 'external mean')
    exp_upper = exponential(mean)[1] if d else F(1)
    for s in range(1, d+1):
        observed = sum((F(v*max(0, s-row[1]), W) for v, row in zip(w, rows)), F(0))
        oracle = sum((q*max(0, s-j) for j, q in enumerate(independent)), F(0))
        require(observed <= oracle, ('independent-marginal shortfall', blocks, ranks, k, nums, s))
        polynomial, term = F(s), F(1)
        for j in range(1, s):
            term *= mean/j
            polynomial += (s-j)*term
        require(oracle <= polynomial/exp_upper, ('Poisson shortfall enclosure', nums, s))


def prefixes():
    count = structures = 0
    for n in range(1, 6):
        laws = list(product((0, 1, 3), repeat=n-1))
        for blocks, ranks, k in systems(n):
            data = prefix_structure(n, blocks, ranks, k)
            structures += 1
            for nums in laws:
                prefix_probability_test(n, blocks, ranks, k, data, nums)
                count += 1
    require(count == 67354, ('prefix coverage', count))
    COUNTS['prefix_laws'] = count
    print(f'Prefixes: {count} exact laws across {structures} capacity systems passed.', flush=True)


def finite_grid():
    # Recompute the declared grid. A tensor transform evaluates EVERY threshold
    # mask, rather than stopping when a sufficient policy is found.
    counts = {}
    for n, k in ((3, 2), (4, 2), (5, 3), (6, 3)):
        cases = 0
        for blocks, ranks, _ in systems(n, k):
            if 2 not in ranks or sum(ranks) <= k:
                continue
            if k == 3 and not any(r == 2 and b.bit_count() >= 3 for b, r in zip(blocks, ranks)):
                continue
            if n == 6 and not any(r == 1 and b.bit_count() >= 2 for b, r in zip(blocks, ranks)):
                continue
            ok = feasible_masks(n, blocks, ranks, k)
            online = greedy_table(n, ok)
            for labels in product(range(3), repeat=n):
                values = [(1, 3, 9)[a] for a in labels]
                probs = [(3, 2, 1)[a] for a in labels]
                score = [0]*(1 << n)
                for s in range(1, 1 << n):
                    bit = s & -s
                    score[s] = score[s ^ bit] + values[bit.bit_length()-1]
                best_subset = [score[s] if s in ok else 0 for s in range(1 << n)]
                for j in range(n):
                    for s in range(1 << n):
                        if s & (1 << j):
                            best_subset[s] = max(best_subset[s], best_subset[s ^ (1 << j)])
                prophet = sum(w*v for w, v in zip(weights(probs, 4), best_subset))
                rewards = [score[s] for s in online]
                for j, p in enumerate(probs):
                    bit = 1 << j
                    for s in range(1 << n):
                        if not s & bit:
                            low, high = rewards[s], rewards[s | bit]
                            rewards[s] = 4*low
                            rewards[s | bit] = (4-p)*low+p*high
                require(50*max(rewards) >= 23*prophet, ('grid counterexample', n, blocks, ranks, labels))
                cases += 1
        counts[(n, k)] = cases
        print(f'Finite grid n={n}, k={k}: {cases} instances, all threshold masks evaluated.', flush=True)
    require(sum(counts.values()) == 50220, ('grid coverage', counts))
    COUNTS['grid'] = counts


def splitting_tests():
    count = 0
    for ps in product((F(0), F(1, 8), F(1, 4), F(1, 2), F(3, 4)), repeat=5):
        mean = sum(ps)
        if mean >= 1:
            continue
        base = bernoulli_law(ps)
        for j, p in enumerate(ps):
            rest = bernoulli_law(ps[:j]+ps[j+1:])
            after = bernoulli_law(ps[:j]+ps[j+1:]+(p/2, p/2))
            delta = sum(after[3:])-sum(base[3:])
            require(delta == p*p/4*(rest[1]-rest[2]) >= 0, ('tail splitting', ps, j))
            count += 1
        elo = exponential(mean)[0]
        require(sum(base[3:]) <= 1-(1+mean+mean*mean/2)/elo, ('Poisson tail comparison', ps))
        truncated = sum(q*min(j, 2) for j, q in enumerate(base))
        require(truncated >= 2-(2+mean)/elo, ('concave comparison', ps))
        odds = [p/(1-p) for p in ps]
        require(base[1] == base[0]*sum(odds), 'odds identity')
    COUNTS['splittings'] = count
    print(f'Bernoulli comparisons: {count} exact splitting tests passed.', flush=True)


def reward_instance(blocks, ranks, k, laws, alpha):
    """Prophet by feasible subsets; recursion by exhaustive flag sets.
    Rational intervals enclose alpha* and the WHOLE threshold recursion.
    """
    n = len(laws)
    ok = feasible_masks(n, blocks, ranks, k)
    sets = sorted(ok)
    x = [F(0)]*n
    opt = F(0)
    prophet_parts = [F(0)]*n
    for outcome in product(*laws):
        vals = [v for v, _ in outcome]
        probability = prod(p for _, p in outcome)
        selected = max(sets, key=lambda s: (sum(vals[j] for j in range(n) if s & (1 << j)), -s))
        opt += probability*sum(vals[j] for j in range(n) if selected & (1 << j))
        for j in range(n):
            if selected & (1 << j):
                x[j] += probability
                prophet_parts[j] += probability*vals[j]
    flags = []
    lower_reward = F(0)
    for j in range(n):
        preselected = greedy_table(j, ok)
        flo = fhi = F(0)
        for s, selected in enumerate(preselected):
            if selected | (1 << j) not in ok:
                continue
            low = high = F(1)
            for h, (a, b) in enumerate(flags):
                low *= a if s & (1 << h) else 1-b
                high *= b if s & (1 << h) else 1-a
            flo += low
            fhi += high
        require(flo >= alpha[1], ('recursive feasibility', blocks, ranks, k, j))
        qlo, qhi = alpha[0]*x[j]/fhi, alpha[1]*x[j]/flo
        require(0 <= qlo <= qhi <= x[j] <= 1, 'flag enclosure')
        flags.append((qlo, qhi))
        remaining = qlo
        top_value = F(0)
        for value, mass in sorted(laws[j], reverse=True):
            use = min(remaining, mass)
            top_value += value*use
            remaining -= use
        require(remaining == 0, 'quantile mass')
        lower_reward += flo*top_value
        # A raw lower interval bound cannot certify an equality alpha*OPT.
        # Instead verify the exact piecewise-linear quantile inequality over
        # the ENTIRE q enclosure, cancelling F*q=alpha*x symbolically.
        def upper_value(q):
            value_sum = F(0)
            for value, mass in sorted(laws[j], reverse=True):
                use = min(q, mass)
                value_sum += value*use
                q -= use
            require(q == 0, 'quantile domain')
            return value_sum
        require(upper_value(x[j]) >= prophet_parts[j], 'prophet quantile envelope')
        endpoints = [qlo, qhi]
        cumulative = F(0)
        for _, mass in sorted(laws[j], reverse=True):
            cumulative += mass
            if qlo <= cumulative <= qhi:
                endpoints.append(cumulative)
        for q in endpoints:
            require(x[j]*upper_value(q) >= q*prophet_parts[j], 'whole-interval value certificate')
        # Each segment is affine, so endpoint tests prove the inequality on
        # that segment. Multiplying by F gives >=alpha*prophet_parts[j].
    require(sum(prophet_parts) == opt, 'prophet value decomposition')
    if alpha[0] == alpha[1]:
        require(lower_reward >= alpha[1]*opt, ('exact rational reward guarantee', blocks, ranks, k))


def rewards(alpha):
    catalog = (((0, F(1, 2)), (4, F(1, 2))),
               ((0, F(2, 3)), (1, F(1, 6)), (7, F(1, 6))),
               ((2, F(1)),), ((1, F(1, 4)), (5, F(3, 4))))
    count = 0
    for blocks, ranks, k in systems(4):
        for offset in range(4):
            laws = [catalog[(j+offset) % 4] for j in range(4)]
            reward_instance(blocks, ranks, k, laws, alpha if k <= 2 else (A, A))
            count += 1
    blocks = (7,) + tuple(1 << j for j in range(3, 12))
    ranks = (2,) + (1,)*9
    laws = [((0, F(3, 4)), (j+1, F(1, 4))) for j in range(12)]
    reward_instance(blocks, ranks, 10, laws, (A, A))
    count += 1
    # Also independently reproduce all 1,049 reward comparisons stated in
    # PROOF.md/NOTES.md, not just the new catalog and irrational-parameter tests.
    old_catalog = (((0, F(2, 3)), (5, F(1, 3))), ((2, F(1)),),
                   ((1, F(1, 4)), (3, F(3, 4))), ((0, F(4, 5)), (9, F(1, 5))))
    reproduced = 0
    for bs, rs, cap in systems(4):
        for offset in range(4):
            ls = [old_catalog[(j+offset) % 4] for j in range(4)]
            for parameter in (F(3, 7), A):
                reward_instance(bs, rs, cap, ls, (parameter, parameter))
                reproduced += 1
    ls = [old_catalog[j % 4] for j in range(12)]
    reward_instance(blocks, ranks, 10, ls, (A, A))
    reproduced += 1
    require(reproduced == 1049, ('original reward coverage', reproduced))
    COUNTS['reward_instances'] = count+reproduced
    print(f'Prophet/threshold checks: {count+reproduced} instances, including all 1049 original comparisons and exact alpha* interval tests.', flush=True)


def lower_bound():
    checked = policies = 0
    for n in range(1, 5):
        size = n+2
        blocks = tuple(1 << j for j in range(n)) + ((3 << n),)
        ok = feasible_masks(size, blocks, (1,)*(n+1), 2)
        online = greedy_table(size, ok)
        for z, b, eps in ((F(1, 3), F(1, 2), F(1, 2)), (F(2, 3), F(1, 3), F(1, 4))):
            outcomes = []
            prophet = F(0)
            for raw in range(1 << (n+1)):
                vals = [z*bool(raw & (1 << j)) for j in range(n)] + [F(1), F(bool(raw & (1 << n)))/eps]
                w = prod(b if raw & (1 << j) else 1-b for j in range(n))
                w *= eps if raw & (1 << n) else 1-eps
                positive = sum(1 << j for j, value in enumerate(vals) if value)
                score = [sum(vals[j] for j in range(size) if s & (1 << j)) for s in range(1 << size)]
                prophet += w*max(score[s] for s in ok)
                outcomes.append((positive, w, score))
            require(prophet == 2-eps+z*(1-(1-b)**n), 'lower-bound prophet formula')
            formula = []
            for m in range(n+1):
                law = bernoulli_law([b]*m)
                direct = z*sum(p*min(j, 2) for j, p in enumerate(law)) + sum(law[:2])
                expression = 2*z+(1-2*z)*(1-b)**m+(1-z)*m*b*(1-b)**(m-1)
                require(direct == expression, ('finite binomial reward formula', n, m))
                formula.append(expression)
            maximum = F(0)
            for modes in product(range(3), repeat=size):
                # All deterministic behaviors: reject; positive only; even zero.
                all_flags = sum(1 << j for j, mode in enumerate(modes) if mode == 2)
                positive_flags = sum(1 << j for j, mode in enumerate(modes) if mode == 1)
                gain = sum(w*score[online[all_flags | (positive & positive_flags)]] for positive, w, score in outcomes)
                require(gain <= max(formula), ('zero-accepting lower-bound rule', modes))
                maximum = max(maximum, gain)
                policies += 1
            require(maximum == max(formula), 'finite optimal threshold reward attainment')
            checked += 1
    COUNTS['lower_instances'] = checked
    COUNTS['lower_policies'] = policies
    print(f'Lower bound: {checked} finite instances, {policies} full threshold rules including zeros passed.', flush=True)


def main():
    alpha = constants()
    finite_grid()
    prefixes()
    splitting_tests()
    rewards(alpha)
    lower_bound()
    print('PASS: every independent finite check survived; calculations used only integers/Fraction.', flush=True)
    print('Scope: universal inequalities and asymptotic limits are reviewed analytically, not inferred from tests.', flush=True)
    print('Coverage:', COUNTS, flush=True)


if __name__ == '__main__':
    main()
