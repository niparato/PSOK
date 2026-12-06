"""Independent, exact finite audit of PROOF.md, using paper.txt Section 1.1.

No solver code is loaded. Finite examples are rebuilt below; universal assertions
and limits still require the analytic proof. Run with Python 3.12, no dependencies.
"""
from fractions import Fraction as Q
from itertools import product, combinations
import sys

TOTAL = 0


def require(condition, message):
    global TOTAL
    TOTAL += 1
    if not condition:
        raise AssertionError(message)


def ceiling(x):
    return -(-x.numerator // x.denominator)


def distribution(items):
    result = {}
    for x, p in items:
        x, p = Q(x), Q(p)
        if p:
            result[x] = result.get(x, Q(0)) + p
    require(all(p > 0 for p in result.values()), 'negative probability')
    require(sum(result.values()) == 1, 'probabilities do not sum to one')
    return result


def moments(law):
    m = sum(x * p for x, p in law.items())
    return m, sum(p * (x - m)**2 for x, p in law.items())


def admissible(laws, anchors, sigma, epsilon):
    means = [moments(law)[0] for law in laws]
    require(all(moments(law)[1] <= sigma**2 for law in laws), 'variance bound')
    require(all(abs(m-c) <= sigma for m, c in zip(means, anchors)), 'anchor bound')
    require(means.count(max(means)) == 1, 'nonunique optimum')
    return frozenset(i for i, m in enumerate(means) if m >= max(means)-epsilon)


def subsets(items):
    items = tuple(items)
    for mask in range(1 << len(items)):
        yield frozenset(x for i, x in enumerate(items) if mask & (1 << i))


def mass(law, event):
    return sum((p for x, p in law.items() if x in event), Q(0))


def tv(a, b):
    return sum((abs(a.get(x, 0)-b.get(x, 0)) for x in a.keys() | b.keys()), Q(0))/2


def binary_experiment():
    # The paper's model filtered directly, not preassigned correct-answer labels.
    atoms = (-1, 1)
    laws = [distribution([(-1, Q(4-i, 4)), (1, Q(i, 4))]) for i in range(5)]
    events = list(subsets(atoms))
    rows = []
    for arms in product(laws, repeat=2):
        if moments(arms[0])[0] == moments(arms[1])[0]:
            continue
        good = admissible(arms, [0, 0], Q(1), Q(1, 2))
        observations = tuple(mass(arm, event) for arm in arms for event in events)
        rows.append((good, observations))
    incompatible = sum(a[0].isdisjoint(b[0]) for a, b in product(rows, repeat=2))
    require((len(rows), incompatible) == (20, 72), 'finite search counts')
    for a, b in product(rows, repeat=2):
        if a[0].isdisjoint(b[0]):
            require(a[1] != b[1], 'indistinguishable incompatible pair')

    # Rebuild every deterministic depth-one bit tree, including stopping now.
    trees = [0, 1] + list(product(range(8), range(2), range(2)))

    def output0(tree, observations):
        if isinstance(tree, int):
            return Q(tree == 0)
        action, left, right = tree
        p = observations[action]
        return (1-p)*(left == 0)+p*(right == 0)

    def risk(tree, row):
        good, observations = row
        p = output0(tree, observations)
        return p*(0 not in good)+(1-p)*(1 not in good)

    # Find a primal certificate independently: average each tree with its arm
    # relabeling, then exhaust all pairs of these symmetric policies and all
    # endpoints of their feasible mixing intervals. Symmetry preserves the LP.
    swap_action = {i: (i+4) % 8 for i in range(8)}
    def swap(tree):
        if isinstance(tree, int):
            return 1-tree
        a, l, r = tree
        return swap_action[a], 1-l, 1-r

    policies = set()
    for tree in trees:
        r = tuple((risk(tree, row)+risk(swap(tree), row))/2 for row in rows)
        policies.add((Q(not isinstance(tree, int)), r))
    budget = Q(3, 8)
    optimum = None
    for (ca, ra), (cb, rb) in product(policies, repeat=2):
        lo, hi = Q(0), Q(1)
        possible = True
        for a, b in zip(ra, rb):
            if a == b:
                possible &= a <= budget
            elif a > b:
                hi = min(hi, (budget-b)/(a-b))
            else:
                lo = max(lo, (budget-b)/(a-b))
        if possible and lo <= hi:
            value = min(lo*ca+(1-lo)*cb, hi*ca+(1-hi)*cb)
            optimum = value if optimum is None else min(optimum, value)
    # Find the matching dual certificate, rather than assuming which rows work.
    lower = Q(0)
    for a, b in combinations(rows, 2):
        leaf_min = min(risk(t, a)+risk(t, b) for t in (0, 1))
        node_min = min(risk(t, a)+risk(t, b) for t in trees[2:])
        if leaf_min > node_min:
            bound = (leaf_min-2*budget)/(leaf_min-node_min)
            if bound > lower:
                lower = bound
                for t in trees:
                    c = Q(not isinstance(t, int))
                    require(risk(t, a)+risk(t, b) >= leaf_min-(leaf_min-node_min)*c,
                            'dual inequality on a column')
    require(optimum == lower == Q(1, 2), 'small finite matrix optimum')
    print(f'binary search: {len(rows)} instances, {incompatible} incompatible ordered pairs; '
          f'{len(trees)} columns, exact primal/dual value {optimum}')


def mean_boxes():
    # Endpoints and epsilon are half-integral. Quarter-integral witnesses suffice
    # to meet every nonempty open interval with such endpoints, including ties.
    intervals = [(Q(a, 2), Q(b, 2)) for a in (-2, 0, 2) for b in (-2, 0, 2) if a <= b]
    cases = 0
    for k in (2, 3):
        for box in product(intervals, repeat=k):
            witnesses = set()
            choices = [[Q(a, 4) for a in range(int(4*l), int(4*u)+1)] for l, u in box]
            for means in product(*choices):
                if means.count(max(means)) == 1:
                    w = means.index(max(means))
                    wrong = frozenset(i for i, m in enumerate(means) if m < max(means)-Q(1, 2))
                    witnesses.add((w, wrong))
            for wrong in subsets(range(k)):
                for w in range(k):
                    upper = min([box[w][1]] + [box[j][1]+Q(1, 2)
                                for j in range(k) if j != w and j not in wrong])
                    accepted = (w not in wrong and upper >= box[w][0] and
                                all(upper > box[j][0]+(Q(1, 2) if j in wrong else 0)
                                    for j in range(k) if j != w))
                    require(accepted == ((w, wrong) in witnesses), 'row label/witness disagreement')
                    cases += 1
    print(f'row predicate: {cases} labels exhaustively matched to mean witnesses')


def multiscale():
    masks = examples = 0
    for sigma in (Q(1), Q(7, 5)):
        pairs = []
        for ratio in (Q(1, 4), Q(3, 16), Q(1, 8), Q(3, 32), Q(1, 16), Q(1, 32)):
            d = ratio*sigma
            scales = []
            s = 1
            while 2*s*d <= sigma:
                scales.append(s)
                s *= 2
            j = len(scales)
            require(j >= 2 and 2**j*d <= sigma < 2**(j+1)*d, 'scale count')
            sides = []
            for sign in (-1, 1):
                entries = []
                for scale in scales:
                    weight = Q(1, j*scale**2)
                    perturbation = d/(2*j*scale*sigma)
                    require(perturbation <= weight/4, 'negative hard-law mass')
                    entries.extend([(scale*sigma, weight/2+sign*perturbation),
                                    (-scale*sigma, weight/2-sign*perturbation)])
                entries.append((0, 1-sum(p for _, p in entries)))
                law = distribution(entries)
                require(moments(law) == (sign*d, sigma**2-d**2), 'hard-law moments')
                sides.append(law)
            minus, plus = sides
            for event in subsets(minus):
                p, q = mass(minus, event), mass(plus, event)
                if q > Q(1, 2):
                    p, q = 1-p, 1-q
                split = [s for s in scales if ((s*sigma in event) != (-s*sigma in event))]
                if split:
                    first = min(split)
                    require(abs(p-q) <= 2*d/(j*sigma*first), 'first-split perturbation')
                    require(q >= Q(1, 4*j*first**2), 'first-split mass')
                else:
                    require(p == q, 'unsplit scale changed probability')
                if q in (0, 1):
                    require(p == q, 'unsupported bit outcome')
                else:
                    # Exact chi-square upper bound on binary relative entropy.
                    require((p-q)**2/(q*(1-q)) <= 32*d**2/(j*sigma**2), 'bit information bound')
                masks += 1
            pairs.append(sides)
        for count in (1, 2, 3):
            for chosen in product(pairs, repeat=count):
                base = [distribution([(0, 1)])]+[v[0] for v in chosen]
                epsilon = min(-moments(v)[0] for v in base[1:])*Q(2, 3)
                require(admissible(base, [0]*len(base), sigma, epsilon) == {0}, 'base answer')
                for i, pair in enumerate(chosen, 1):
                    alternate = base[:]
                    alternate[i] = pair[1]
                    require(admissible(alternate, [0]*len(base), sigma, epsilon) == {i}, 'alternative answer')
                    examples += 1
    print(f'hard constructions: {masks} support subsets, {examples} heterogeneous alternatives')


def displaced_atom(x, target, sigma):
    h = target-x
    if not h:
        return distribution([(x, 1)])
    retained = sigma**2/(sigma**2+h**2)
    return distribution([(x, retained), (x+h/(1-retained), 1-retained)])


def point_alternatives():
    cases = tied = 0
    for sigma in (Q(1), Q(5, 4)):
        for gaps in product((sigma/4, sigma/6, sigma/12), repeat=3):
            atoms = [Q(0)]+[-d for d in gaps]
            epsilon = min(gaps)/2
            for i in range(1, 4):
                D = epsilon+gaps[i-1]
                for split in range(13):
                    a = D*split/12
                    means = atoms[:]
                    means[0], means[i] = -a, epsilon-a
                    winners = [j for j, m in enumerate(means) if m == max(means)]
                    tied += len(winners) > 1
                    for winner, eta in product(winners, (sigma/64, sigma/8)):
                        changed = means[:]
                        changed[winner] += eta
                        laws = [displaced_atom(x, m, sigma) for x, m in zip(atoms, changed)]
                        require(0 not in admissible(laws, [0]*4, sigma, epsilon), 'arm 1 still acceptable')
                        for x, m, law in zip(atoms, changed, laws):
                            require(moments(law) == (m, sigma**2 if m != x else 0), 'atom-shift moments')
                            for event in subsets(law):
                                probability = mass(law, event) if x in event else 1-mass(law, event)
                                require(probability*(1+(m-x)**2/sigma**2) >= 1, 'point-mass bit bound')
                        cases += 1
    require(tied > 0, 'tie repair not exercised')
    print(f'point-mass converse: {cases} strict alternatives, {tied} intermediate ties')


def log_bounds(x, terms=12):
    # log(x) = 2 atanh((x-1)/(x+1)), positive series with geometric tail.
    require(x >= 1, 'log domain')
    z = (x-1)/(x+1)
    lo = sum((2*z**(2*i+1)/Q(2*i+1) for i in range(terms)), Q(0))
    return lo, lo+2*z**(2*terms+1)/(Q(2*terms+1)*(1-z*z))


def designs_and_pilots():
    for d, epsilon, n in ((Q(1, 4), Q(1, 8), 48), (Q(1, 8), Q(1, 16), 160)):
        D = d+epsilon
        middle_base = 1+(D/2)**2
        target = middle_base**(2*n)
        delta = 2/target
        require(0 < delta < Q(1, 4), 'design confidence domain')
        # Every smaller total fails the midpoint, regardless of allocation.
        for total in range(2*n):
            require(middle_base**total < target, 'integer design lower certificate')
        # For any split, write u=a(D-a). Its allowable interval is [0,D^2/4].
        # The product is (u-1)^2+D^2, decreasing throughout that interval.
        require(D**2/4 <= 1, 'continuum product minimum domain')
        minimum = (D**2/4-1)**2+D**2
        require(minimum == middle_base**2, 'continuum split minimum')
        for split in range(101):
            a = D*split/100
            require(((1+a*a)*(1+(D-a)**2))**n >= target, 'integer split feasibility')
        lo, hi = log_bounds(middle_base)
        require(0 < lo <= hi, 'log enclosure')
        require(1/hi >= Q(1, 4*d*d) and 1/lo <= Q(16, d*d), 'T bounds on two arms')
        # Give a short rational enclosure for the actual two-arm value, without floats.
        scale = 10**8
        low_int = (scale/hi).__floor__()
        high_int = ceiling(scale/lo)
        require(high_int-low_int <= 2, 'T enclosure too wide')
        print(f'two-arm T for D={D}: [{low_int}/{scale}, {high_int}/{scale}]; '
              f'integer optimum at chosen confidence = {2*n}')

    # Reconstruct every bisection path, and compute actual stochastic pilot
    # probabilities. Conditional verification risk is checked even for paths
    # that fail to enclose the means, not just for deterministic pilots.
    laws = [displaced_atom(x, m, Q(1)) for x in (Q(0), Q(-1, 4))
            for m in (Q(-3, 4), Q(-1, 4), Q(0), Q(1, 2))]
    epsilon, target = Q(1, 8), Q(16)
    tested = 0
    for depth in (2, 3):
        paths = []
        for bits in product((0, 1), repeat=depth):
            l, u = Q(-1), Q(1)
            thresholds = []
            for bit in bits:
                threshold = (l+u)/2
                thresholds.append((threshold, bit))
                if bit:
                    u = threshold
                else:
                    l = threshold
            require(u-l == Q(2, 2**depth), 'pilot width')
            paths.append((l, u, thresholds))
        for law in laws:
            total_probability = Q(0)
            for l, u, decisions in paths:
                prob = Q(1)
                for t, bit in decisions:
                    p = sum((p for x, p in law.items() if x <= t), Q(0))
                    prob *= p if bit else 1-p
                total_probability += prob
                m = moments(law)[0]
                distance = max(Q(0), l-m, m-u)
                hit = sum((p for x, p in law.items() if l <= x <= u), Q(0))
                require(hit*(1+distance**2) <= 1, 'interval probability inequality')
            require(total_probability == 1, 'pilot tree probability')
        for left, right in product(paths, repeat=2):
            l, u, _ = left
            v, z, _ = right
            if l+u < v+z:
                continue
            g = l-z+epsilon
            if g <= 0:
                continue
            # Exact continuum minimum for equal verification counts, also for
            # nonconvex ranges g>2: u=a(g-a), minimize (u-1)^2+g^2.
            minimum = (1+g*g/4)**2 if g <= 2 else g*g
            n = 1
            while minimum**n < target:
                n += 1
            for b_law, i_law in product(laws, repeat=2):
                mb, mi = moments(b_law)[0], moments(i_law)[0]
                if mi-mb <= epsilon:
                    continue
                hb = sum((p for x, p in b_law.items() if l <= x <= u), Q(0))
                hi = sum((p for x, p in i_law.items() if v <= x <= z), Q(0))
                require((hb*hi)**n <= 1/target, 'wrong pilot verification risk')
                tested += 1
    for r in (6, 9, 12):
        xs = (Q(0), Q(-1, 4), Q(-1, 8))
        boxes = []
        for x in xs:
            l, u = Q(-1), Q(1)
            for _ in range(r):
                mid = (l+u)/2
                if x <= mid:
                    u = mid
                else:
                    l = mid
            require(l <= x <= u, 'atom not in its pilot interval')
            boxes.append((l, u))
        require(max(range(3), key=lambda j: sum(boxes[j])) == 0, 'pilot winner')
        w = Q(2, 2**r)
        lam = 1-2*w/Q(3, 16)
        for i in (1, 2):
            D = -xs[i]+Q(1, 16)
            g = boxes[0][0]-boxes[i][1]+Q(1, 16)
            require(0 < lam*D <= g <= D, 'pilot design scaling')
    for num, den, s in product(range(1, 5), range(1, 5), (Q(1, 7), Q(2, 3), Q(3))):
        if num <= den:
            require((1+(Q(num, den)*s)**2)**(den*den) >= (1+s*s)**(num*num), 'log scaling')
    print(f'pilot/verification: {tested} conditional wrong-answer cases plus all path probabilities')


def code_and_repair():
    count = simulations = 0
    for n in (64, 67, 129):
        J, unit = 2*n*n+1, Q(1, n)
        L = J*n**4
        tail = n+Q(3, 2)
        laws = [distribution([(m-1, Q(1, 2)), (m+1, Q(1, 2))]) for m in (-1, 0, 1)]
        laws += [distribution([(-tail, 1/(2*tail**2)), (0, 1-1/tail**2), (tail, 1/(2*tail**2))]),
                 distribution([(unit/3, Q(2, 5)), (unit/2, Q(3, 5))]),
                 distribution([(-n, Q(1, 4*n*n)), (n, Q(1, 4*n*n)), (0, 1-Q(1, 2*n*n))]),
                 distribution([(Q(1, 3), Q(1, 7)), (Q(-2, 3), Q(2, 7)), (0, Q(4, 7))])]
        for original in laws:
            m, variance = moments(original)
            require(abs(m) <= 1 and variance <= 1, 'inadmissible coding example')
            coded, bins = {}, {}
            for x, p in original.items():
                index = (n*x).__floor__() if abs(x) <= n else 0
                coded[index] = coded.get(index, Q(0))+p
                if abs(x) <= n:
                    bins.setdefault(index, []).append((x, p))
            unrounded_grid = distribution((i*unit, p) for i, p in coded.items())
            require(abs(moments(unrounded_grid)[0]-m) <= 3*unit, 'unrounded coding mean')
            tail_probability = sum((p for x, p in original.items() if abs(x) > n), Q(0))
            tail_first_moment = sum((abs(x)*p for x, p in original.items() if abs(x) > n), Q(0))
            require(tail_probability <= Q(2, n*n) and tail_first_moment <= 2*unit, 'coding tail bounds')
            counts = {i: (p*L).__floor__() for i, p in coded.items()}
            remainder = L-sum(counts.values())
            for offset in range(remainder):
                i = -n*n+offset
                counts[i] = counts.get(i, 0)+1
            require(all(-n*n <= i <= n*n for i in counts), 'rounded point outside grid')
            require(all(abs(Q(counts.get(i, 0))-L*coded.get(i, 0)) <= 1
                        for i in counts.keys() | coded.keys()), 'type count rounding error')
            rounded = distribution((i, Q(c, L)) for i, c in counts.items())
            require(tv(coded, rounded) <= Q(1, n**4), 'type rounding TV')
            gridlaw = distribution((i*unit, p) for i, p in rounded.items())
            require(abs(moments(gridlaw)[0]-m) <= 4*unit, 'coded mean error')
            require(moments(gridlaw)[1] <= 1+6*unit, 'coded variance error')
            kernels = {}
            decoded_items = []
            for i, p in rounded.items():
                if i in bins:
                    total = sum(a for _, a in bins[i])
                    kernel = distribution((x, a/total) for x, a in bins[i])
                else:
                    kernel = distribution([(i*unit, 1)])
                kernels[i] = kernel
                for x, q in kernel.items():
                    require(abs(x-i*unit) <= unit, 'decoder left its bin')
                    decoded_items.append((x, p*q))
            decoded = distribution(decoded_items)
            require(tv(original, decoded) <= Q(2, n*n)+Q(1, n**4), 'evaluation decoder TV')
            # Enumerate seed outcomes (one independent decoder draw per code),
            # then query each possible event on decoded support as a RANDOM SET.
            indices = tuple(rounded)
            for event in subsets(decoded):
                simulated = Q(0)
                for choices in product(*(tuple(kernels[i]) for i in indices)):
                    seed_probability = Q(1)
                    subset_probability = Q(0)
                    for i, x in zip(indices, choices):
                        seed_probability *= kernels[i][x]
                        if x in event:
                            subset_probability += rounded[i]
                    simulated += seed_probability*subset_probability
                require(simulated == mass(decoded, event), 'random subset simulator')
                simulations += 1
            b = moments(gridlaw)[0]
            for target in (m, max(Q(-1), b-4*unit), min(Q(1), b+4*unit)):
                patch_and_check(decoded, target, n)
            count += 1
        # Additional types need not be admissible before repair. Exercise the
        # inflated variance allowance and the full mean-interval endpoints.
        for shift in (Q(0), unit/2):
            a = Q(L//2, L)
            r = 1+2*unit
            row = distribution([(-r, a), (r, 1-a)])
            require(1 < moments(row)[1] <= 1+6*unit, 'inflated row not exercised')
            decoded = distribution([(-r+shift, a), (r+shift, 1-a)])
            for target in (moments(row)[0]-4*unit, moments(row)[0]+4*unit):
                patch_and_check(decoded, target, n)
        require(2*unit+3*unit**2+(n+1)**2*unit**4 <= 6*unit, 'variance allowance arithmetic')
        require((1+4*unit)**2 <= 1+9*unit, 'standard deviation square')
        require((1-32*unit)*(1+9*unit)+25*unit/32 <= 1, 'uniform repair allowance')
    print(f'coding: {count} evaluation laws, {simulations} exhaustive event simulations; all repairs exact')


def patch_and_check(law, target, n):
    b, v = moments(law)
    require(abs(target) <= 1 and abs(b-target) <= Q(5, n), 'repair input bounds')
    alpha = Q(32, n)
    atom = (target-(1-alpha)*b)/alpha
    repaired = distribution([(x, (1-alpha)*p) for x, p in law.items()]+[(atom, alpha)])
    mean, variance = moments(repaired)
    require(mean == target, 'repair changed the required mean')
    require(variance == (1-alpha)*v+(1-alpha)*(b-target)**2/alpha <= 1, 'repair variance')
    require(tv(law, repaired) <= alpha, 'repair discrepancy')


def depth_two_couplings():
    # Exhaust all depth-two trees for two arms on a two-point alphabet, with
    # early leaves. Cache depth-one output probabilities/expected lengths.
    actions = list(product(range(2), subsets((0, 1))))
    trees1 = [0, 1]+list(product(range(len(actions)), range(2), range(2)))
    experiments = [((Q(1, 4), Q(2, 3)), (Q(1, 3), Q(3, 4))),
                   ((Q(0), Q(1)), (Q(1, 10), Q(9, 10))),
                   ((Q(1, 2), Q(1, 2)), (Q(1, 2), Q(1, 2)))]
    checked = 0
    for p, q in experiments:
        s = max(abs(a-b) for a, b in zip(p, q))
        def probability(experiment, action):
            arm, event = actions[action]
            return (1-experiment[arm])*(0 in event)+experiment[arm]*(1 in event)
        def stats(experiment, tree):
            if isinstance(tree, int):
                return Q(tree == 0), Q(0)
            a, l, r = tree
            b = probability(experiment, a)
            return (1-b)*(l == 0)+b*(r == 0), Q(1)
        left = [stats(p, t) for t in trees1]
        right = [stats(q, t) for t in trees1]
        for action, i, j in product(range(len(actions)), range(len(trees1)), range(len(trees1))):
            bp, bq = probability(p, action), probability(q, action)
            ep = (1-bp)*left[i][0]+bp*left[j][0]
            eq = (1-bq)*right[i][0]+bq*right[j][0]
            dp = 1+(1-bp)*left[i][1]+bp*left[j][1]
            dq = 1+(1-bq)*right[i][1]+bq*right[j][1]
            require(abs(ep-eq) <= 2*s and abs(dp-dq) <= 4*s, 'adaptive coupling bound')
            checked += 1
    require(checked == 3*8*34**2, 'depth-two enumeration count')
    print(f'adaptivity/couplings: {checked} depth-two comparisons with early stopping')


def budgets_and_fallback():
    cases = 0
    for sigma, epsilon, k, delta, arms in product(
            (Q(1), Q(2, 3)), (Q(1, 5), Q(7)), (2, 3, 11),
            (Q(1, 20), Q(1, 3), Q(9, 10)), (2, 4)):
        M = 8*sigma**2/epsilon
        def length(gamma):
            return arms*ceiling(16*arms*M*M/(gamma*epsilon**2))
        F, D = length(delta/4), length(delta/(4*k))
        h, H = k*D, (k+1)*D
        n = ceiling(max(Q(64), 128*k*H/delta, Q(3*k*H*H)))
        require(Q(16*arms**2)*M*M/(D*epsilon**2) <= delta/(4*k), 'fallback risk')
        require((1-Q(1, k))*delta+delta/(4*k) == delta-3*delta/(4*k), 'mixture risk reserve')
        require(Q(32*H, n) <= delta/(4*k), 'repair simulation reserve')
        require(Q(H, n**4) <= delta/(4*k) and Q(H*H, n**4) <= Q(1, k), 'rounded implementation reserves')
        require(H*H*(Q(2, n*n)+Q(1, n**4)) <= Q(1, k), 'evaluation coupling reserve')
        for C in (Q(0), Q(F, 3), Q(F)):
            require((1+Q(D, h))*(C+Q(F, k))+Q(1, k) <= C+Q(3*F+1, k), 'final lower bracket')
        for eta in (Q(1, 20), Q(7, 3), Q(10*F)):
            precision = max(2, ceiling(Q(3*F+2)/eta))
            require(Q(3*F+2, precision) <= eta, 'explicit precision choice')
        # Direct integration of the threshold bit for several raw rewards.
        for x in (-3*M, -M, -sigma, Q(0), sigma, M, 2*M):
            prob = min(Q(1), max(Q(0), (x+M)/(2*M)))
            clip = min(M, max(-M, x))
            require(M*(2*prob-1) == clip, 'threshold integral identity')
            require(abs(x-clip) <= x*x/M, 'clipping bias inequality')
        require(2*sigma*sigma/M == epsilon/4, 'fallback mean bias')
        count = ceiling(32*arms*M*M/(delta*epsilon**2))
        require(16*arms*M*M/(count*epsilon**2) <= delta/2, 'special-family fallback confidence')
        cases += 1
    for denominator in range(5, 81):
        delta = Q(1, denominator)
        require(1-2*delta >= Q(1, 2) and (1-delta)**2 >= delta, 'binary entropy lower-bound factors')
    require(4*32 == 128, 'hard-law lower-bound constant')
    print(f'horizons, truncation, clipping, risk/cost reserves: {cases} parameter tuples')


def main():
    binary_experiment()
    mean_boxes()
    multiscale()
    point_alternatives()
    designs_and_pilots()
    code_and_repair()
    depth_two_couplings()
    budgets_and_fallback()
    print(f'PASS: {TOTAL} exact checks; no finite counterexample found.')
    print('Scope: these checks do not enumerate the precision-index matrices (5), '
          'or prove universal/limiting assertions; see REVIEW.md for the analytic audit.')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'FAIL: {type(exc).__name__}: {exc}', file=sys.stderr)
        raise
