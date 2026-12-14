"""Independent finite verification of SOLUTION.md (Python 3.12, standard library).

No implementation of the earlier checker was consulted. Unlike the described
lasso/endpoint-ratio tests, this exhausts the five-weight alphabet through three
vertices, quotiented by vertex relabeling and positive affine reward changes.
To cover the least-index rule under EVERY relabeling, it additionally checks
all non-incumbent maximizing choices, and the longest path through that DAG.
It checks every policy in each representative, not sampled trajectories. Values
are first Fractions; the hot loop uses their EXACT common-denominator integer
coordinates (not rounded fixed point). Polynomial tests use rational Euclidean
gcds of every prefix, exhaustive short lists, and seeded shared-factor lists.
Natural logarithms are enclosed by a rational atanh series with a tail bound.
The source P_1--P_3 are mentioned but not defined in the supplied proof/paper;
no reconstruction from unspecified source material is attempted.
"""

import argparse
from fractions import Fraction as F
from itertools import product, permutations, combinations
from math import factorial, gcd, lcm
from random import Random


class Failure(RuntimeError):
    pass


def need(ok, message):
    if not ok:
        raise Failure(message)


def trim(p):
    p = list(p)
    while len(p) > 1 and not p[-1]:
        p.pop()
    return tuple(p)


def add(p, q):
    return trim([(p[i] if i < len(p) else 0) +
                 (q[i] if i < len(q) else 0) for i in range(max(len(p), len(q)))])


def mul(p, q):
    a = [0] * (len(p) + len(q) - 1)
    for i, x in enumerate(p):
        for j, y in enumerate(q):
            a[i+j] += x*y
    return trim(a)


def neg(p):
    return tuple(-x for x in p)


def ev(p, x):
    a = 0
    for c in reversed(p):
        a = a*x+c
    return a


def divrem(p, q):
    p = list(map(F, trim(p)))
    q = trim(q)
    need(q != (0,), 'polynomial division by zero')
    out = [F(0)] * max(1, len(p)-len(q)+1)
    while trim(p) != (0,) and len(p) >= len(q):
        k = len(p)-len(q)
        t = p[-1]/q[-1]
        out[k] = t
        for j, x in enumerate(q):
            p[j+k] -= t*x
        p = list(trim(p))
    return trim(out), trim(p)


def primitive(p):
    p = trim(p)
    den = lcm(*(x.denominator for x in map(F, p)))
    a = [int(x*den) for x in p]
    c = gcd(*a)
    if a[-1] < 0:
        c = -c
    return trim([x//c for x in a])


def pgcd(p, q):
    while q != (0,):
        p, q = q, divrem(p, q)[1]
    return primitive(p)


def ln_unit(x, terms):
    # For 1 <= x <= 2, t <= 1/3. All omitted terms are positive;
    # replacing their denominators by 2*terms+1 gives an upper tail.
    t = (x-1)/(x+1)
    s = F(0)
    power = t
    for k in range(terms):
        s += 2*power/(2*k+1)
        power *= t*t
    return s, s + 2*power/((2*terms+1)*(1-t*t))


def ln_bounds(x, terms):
    need(x >= 1, 'log domain')
    k = x.numerator.bit_length()-x.denominator.bit_length()
    if x < 2**k:
        k -= 1
    y = x/F(2**k)
    lo, hi = ln_unit(y, terms)
    l2, u2 = ln_unit(F(2), terms)
    return lo+k*l2, hi+k*u2


def floor_log_ratio(x, base):
    # Outward rational bounds, refined until the two integer floors agree.
    # Exact power equality is handled separately to avoid an endless refinement.
    if x == 1:
        return 0
    terms = 12
    while True:
        xl, xu = ln_bounds(x, terms)
        bl, bu = ln_bounds(base, terms)
        lo, hi = xl/bu, xu/bl
        a, b = lo.numerator//lo.denominator, hi.numerator//hi.denominator
        if a == b:
            return a
        if b == a+1 and base**b == x:
            return b
        terms *= 2


def constants(d, H, g):
    r = (1+g)/2
    a = r-g
    D = 2*d+1
    B = 2**d*(d+1)*H
    C = D*factorial(D)*H**(D-1)*B
    J = 1+floor_log_ratio(F((d+1)*H), 1/r)
    ratio = F(B*B*C)/(g**d*a**d)
    return B, C, J, ratio


def round_bound(n, H, g):
    B, C, J, ratio = constants(2*n+1, H, g)
    return 1+J*(1+floor_log_ratio(ratio/(1-g)**3, 1/g))


def lasso(policy, n):
    polys, cycles = [], []
    for v in range(n):
        seen, rewards = {}, []
        u = v
        while u not in seen:
            seen[u] = len(rewards)
            e = policy[u]
            rewards.append(e % 5-2)
            u = e//5
        p = seen[u]
        c = len(rewards)-p
        den = (1,) + (0,)*(c-1) + (-1,)
        prefix = tuple(rewards[:p]) or (0,)
        cyc = (0,)*p + tuple(rewards[p:])
        polys.append(add(mul(prefix, den), cyc))
        cycles.append(c)
    return polys, cycles


def build_model(n, g, rows, mutation, counts):
    actions = n*5
    policies = list(product(range(actions), repeat=n))
    vals, polynomials = [], []
    for policy in policies:
        ps, cs = lasso(policy, n)
        v = tuple(ev(ps[i], g)/(1-g**cs[i]) for i in range(n))
        for i, e in enumerate(policy):
            need(v[i] == e % 5-2+g*v[e//5],
                 f'evaluation: n={n}, g={g}, policy={policy}, v={v}')
        vals.append(v)
        polynomials.append((ps, cs))
        counts['policy evaluations'] += 1
    scale = lcm(*(x.denominator for v in vals for x in v))*g.denominator
    vectors = [tuple(int(x*scale) for x in v) for v in vals]
    # These checks cover every possible optimal policy and edge, even pairs
    # that cannot occur together in an optimal graph. Hence every tested graph
    # inherits them. Using W from just this policy and edge is stronger.
    for policy, v, (ps, cs) in zip(policies, vals, polynomials):
        wp = max(1, *(abs(e % 5-2) for e in policy))
        for i in range(n):
            need(len(ps[i])-1 <= n-1 and max(map(abs, ps[i])) <= 3*wp,
                 f'lasso numerator bound: {policy}, {ps[i]}')
            di = (1,) + (0,)*(cs[i]-1) + (-1,)
            for e in range(actions):
                u, w = e//5, e % 5-2
                du = (1,) + (0,)*(cs[u]-1) + (-1,)
                q = add(mul(ps[i], du), neg(mul((0,)+ps[u], di)))
                if mutation != 'slack-without-reward':
                    q = add(q, neg(mul((w,), mul(di, du))))
                slack = v[i]-w-g*v[u]
                denominator = (1-g**cs[i])*(1-g**cs[u])
                need((1-g)**2 <= denominator <= 1, 'slack denominator bounds')
                found = ev(q, g)/denominator
                need(found == slack,
                     f'slack identity: n={n}, g={g}, policy={policy}, edge=({i},{u},{w}), expected={slack}, found={found}')
                need(len(q)-1 <= 2*n+1 and max(map(abs, q)) <= 16*max(wp, abs(w)),
                     f'Q degree/height: n={n}, policy={policy}, edge=({i},{u},{w}), Q={q}')
                counts['edge polynomial identities'] += 1
    # Flat byte arrays avoid both rounding and large object tables in the
    # exhaustive graph loop. Each entry is the exact simultaneous greedy edge.
    next_edges = [bytearray(len(policies)*len(rows)) for _ in range(n)]
    alternatives = [{} for _ in range(n)]
    for pid, (policy, v) in enumerate(zip(policies, vectors)):
        scores = [(e % 5-2)*scale+g.numerator*v[e//5]//g.denominator
                  for e in range(actions)]
        for ri, row in enumerate(rows):
            best = max(scores[e] for e in row)
            least = min(e for e in row if scores[e] == best)
            for i in range(n):
                incumbent = policy[i]
                chosen = incumbent if incumbent in row and scores[incumbent] == best else least
                if mutation == 'switch-on-ties':
                    # Plausible error: choose a different maximizer even when
                    # the incumbent attains the maximum (violates termination).
                    tied = [e for e in row if scores[e] == best]
                    chosen = next((e for e in tied if e != incumbent), least)
                offset = pid*len(rows)+ri
                next_edges[i][offset] = chosen
                if mutation != 'switch-on-ties' and scores[incumbent] != best:
                    tied = tuple(e for e in row if scores[e] == best)
                    if len(tied) > 1:
                        alternatives[i][offset] = tied
    return policies, vectors, scale, next_edges, alternatives


def graph_representatives(n, rows, digits):
    # A positive affine reward transformation preserves maximizers, error
    # ratios and the whole policy trajectory. Normalize min reward to -2 and
    # gcd of reward differences to 1. Constants have one normalized form.
    # Relabel vertices too, but never reverse rewards (maximization is directed).
    perms = list(permutations(range(n)))
    index = {ds: i for i, ds in enumerate(digits)}
    trans = [[index[tuple(ds[p[j]] for j in range(n))] for ds in digits]
             for p in perms]
    mins = [min(x for x in ds if x) for ds in digits]
    maxs = [max(ds) for ds in digits]
    diffgcd = [gcd(*(x-1 for x in ds if x)) for ds in digits]
    for rs in product(range(len(rows)), repeat=n):
        if min(mins[r] for r in rs) != 1:
            continue
        span = max(maxs[r] for r in rs)-1
        if span and gcd(*(diffgcd[r] for r in rs)) != 1:
            continue
        orbit = set()
        for p, tr in zip(perms, trans):
            other = tuple(tr[rs[p[i]]] for i in range(n))
            if other < rs:
                break
            orbit.add(other)
        else:
            affine = 5 if not span else sum(5-k*span for k in range(1, 4//span+1))
            yield rs, len(orbit)*affine


def check_graph(n, g, rs, rows, model, bound, mutation):
    policies, vectors, scale, tables, alternatives = model
    base = n*5
    pids = [sum(e*base**(n-1-i) for i, e in enumerate(es))
            for es in product(*(rows[r] for r in rs))]
    optimum = tuple(max(vectors[p][i] for p in pids) for i in range(n))
    if not any(vectors[p] == optimum for p in pids):
        raise Failure(f'coordinatewise policy maximum not attained: n={n}, g={g}, rows={rs}')
    # The maximum over ALL policies also satisfies Bellman, hence is the
    # run-based V of the proof, not merely a policywise comparison.
    slacks = [[optimum[i]-(e % 5-2)*scale-g.numerator*optimum[e//5]//g.denominator
               for e in rows[rs[i]]] for i in range(n)]
    if not all(min(row) == 0 for row in slacks):
        raise Failure(f'optimal Bellman equation: n={n}, g={g}, rows={rs}, V={optimum}/{scale}')
    by_edge = [dict(zip(rows[rs[i]], slacks[i])) for i in range(n)]
    errors, successors = {}, {}
    nr = len(rows)
    for pid in pids:
        error = max(optimum[i]-vectors[pid][i] for i in range(n))
        b = max(by_edge[i][policies[pid][i]] for i in range(n))
        if not (0 <= b <= error and error*(g.denominator-g.numerator) <= b*g.denominator):
            raise Failure(f'slack/error comparison: n={n}, g={g}, rows={rs}, policy={policies[pid]}, E={error}/{scale}, b={b}/{scale}')
        offsets = [pid*nr+rs[i] for i in range(n)]
        chosen = [tables[i][offsets[i]] for i in range(n)]
        nxt = sum(e*base**(n-1-i) for i, e in enumerate(chosen))
        if (nxt == pid) != (error == 0):
            raise Failure(f'termination iff zero error: n={n}, g={g}, rows={rs}, policy={policies[pid]}, next={policies[nxt]}, E={error}/{scale}')
        errors[pid] = error
        # Least-index choices are not invariant under vertex permutations.
        # Include every tied non-incumbent choice, retaining a maximizing
        # incumbent without exception. This contains every relabeled Howard
        # transition, even allowing the vertex order to change between rounds.
        options = [alternatives[i].get(offsets[i], (chosen[i],)) for i in range(n)]
        successors[pid] = tuple(sum(e*base**(n-1-i) for i, e in enumerate(es))
                                for es in product(*options))
    rounds = {}
    exponent = 2 if mutation == 'squared-contraction' else 1
    numerator, denominator = g.numerator**exponent, g.denominator**exponent
    for pid in sorted(pids, key=errors.get):
        for nxt in successors[pid]:
            if errors[nxt]*denominator > errors[pid]*numerator:
                raise Failure(f'contraction: n={n}, g={g}, rows={tuple(tuple((e//5,e%5-2) for e in rows[r]) for r in rs)}, policy={policies[pid]}, next={policies[nxt]}, E={F(errors[pid],scale)}, next E={F(errors[nxt],scale)}, factor={g**exponent}')
            if not all(vectors[nxt][i] >= vectors[pid][i] for i in range(n)):
                raise Failure(f'greedy monotonicity: n={n}, g={g}, rows={rs}, policy={pid}')
            need(nxt == pid or nxt in rounds, 'changing update must strictly decrease positive error')
        rounds[pid] = max(1 if nxt == pid else 1+rounds[nxt] for nxt in successors[pid])
        if rounds[pid] > bound:
            raise Failure(f'round bound (2): n={n}, g={g}, rows={rs}, policy={pid}, observed={rounds[pid]}, bound={bound}')
    return len(pids), max(rounds.values())


def mdp_tests(mutation, counts):
    discounts = tuple(map(F, ('1/3', '1/2', '2/3', '9/10')))
    for n in range(1, 4):
        digits = [ds for ds in product(range(6), repeat=n) if any(ds)]
        rows = [tuple(i*5+x-1 for i, x in enumerate(ds) if x) for ds in digits]
        models = [build_model(n, g, rows, mutation, counts) for g in discounts]
        # W=1 is the smallest admissible height parameter. Testing this
        # stronger bound also proves (2) for every reward translate/scale in
        # [-2,2], since J and F are nondecreasing in H=16W.
        bounds = [round_bound(n, 16, g) for g in discounts]
        represented_graphs = represented_starts = reps = starts = peak = 0
        for rs, multiplicity in graph_representatives(n, rows, digits):
            reps += 1
            for g, model, bound in zip(discounts, models, bounds):
                k, m = check_graph(n, g, rs, rows, model, bound, mutation)
                starts += k
                peak = max(peak, m)
            represented_graphs += multiplicity
            represented_starts += multiplicity*k
        expected_graphs = (6**n-1)**n
        expected_starts = (n*5*6**(n-1))**n
        need(represented_graphs == expected_graphs and represented_starts == expected_starts,
             f'exhaustion/orbit accounting: n={n}, got={(represented_graphs,represented_starts)}, expected={(expected_graphs,expected_starts)}')
        counts['representative graph/discount pairs'] += reps*len(discounts)
        counts['representative initial policies'] += starts
        counts['labelled graph/discount pairs covered'] += represented_graphs*len(discounts)
        counts['labelled initial policies covered'] += represented_starts*len(discounts)
        print(f'n={n}: representatives={reps}, starts at four discounts={starts}, labelled graphs={represented_graphs}, labelled starts per discount={represented_starts}, max rounds={peak}, bounds(W=1)={bounds}', flush=True)


def lemma_list(polys, d, H, g, counts, cache):
    raw = [abs(ev(p, g)) for p in polys if ev(p, g)]
    stripped = []
    for p in polys:
        if not ev(p, g):
            continue
        while not p[0]:
            p = p[1:]
        stripped.append(p)
    stripped.sort(key=lambda p: abs(ev(p, g)))
    key = (d, H, g)
    if key not in cache:
        cache[key] = constants(d, H, g)
    B, C, J, ratio = cache[key]
    h = (0,)
    for j, p in enumerate(stripped):
        h = pgcd(h, p)
        need(h[-1] > 0 and gcd(*h) == 1, 'primitive positive-leading prefix gcd')
        for member in stripped[:j+1]:
            quotient, remainder = divrem(member, h)
            need(remainder == (0,) and all(x.denominator == 1 for x in map(F, quotient)),
                 f'integer prefix divisibility: prefix={stripped[:j+1]}, h={h}, quotient={quotient}, remainder={remainder}')
            counts['integer prefix divisions'] += 1
        hp, pp = abs(ev(h, g)), abs(ev(p, g))
        if not (pp <= B*hp and hp <= C*pp):
            raise Failure(f'prefix gcd inequalities: d={d}, H={H}, g={g}, prefix={stripped[:j+1]}, h={h}, p(g)={pp}, h(g)={hp}, B={B}, C={C}')
        counts['prefix gcd inequalities'] += 1
    # The leftmost uncovered value must start the next interval: moving that
    # interval left cannot cover more subsequent sorted values. Induction
    # proves this greedy endpoint-ratio cover is a minimum-cardinality cover.
    cover, high = 0, F(0)
    for x in sorted(raw):
        if x > high:
            cover += 1
            high = x*ratio
    need(cover <= J,
         f'lemma (1) interval count: d={d}, H={H}, g={g}, list={polys}, minimum={cover}, J={J}')
    counts['polynomial lists/discounts'] += 1
    counts['largest minimum cover'] = max(counts['largest minimum cover'], cover)


def polynomial_tests(counts):
    cache = {}
    discounts = tuple(map(F, ('1/3', '1/2', '2/3', '9/10')))
    for d, H, length in ((1, 2, 3), (2, 1, 3), (3, 1, 2)):
        # Identify p and -p since all tested statements use absolute values
        # and primitive gcds; include all smaller degrees and the empty list.
        pool = [p for cs in product(range(-H, H+1), repeat=d+1)
                if (p := trim(cs)) != (0,) and p[-1] > 0]
        pool = sorted(set(pool))
        for k in range(length+1):
            for ps in combinations(pool, k):
                for g in discounts:
                    lemma_list(ps, d, H, g, counts, cache)
    rng = Random(1022026)
    for _ in range(600):
        common = (1,)
        for _ in range(rng.randrange(1, 4)):
            common = mul(common, rng.choice(((-1, 2), (1, 1), (-2, 3), (1, -2, 1))))
        ps = []
        for _ in range(rng.randrange(2, 9)):
            p = mul(common, tuple(rng.randrange(-3, 4) for _ in range(rng.randrange(1, 4))))
            if p == (0,):
                p = common
            p = (0,)*rng.randrange(3)+p
            ps.append(p)
        # Repeated members and factors, nontrivial content, and shared gcds.
        ps.append(ps[0])
        d = max(1, max(len(p)-1 for p in ps))
        H = max(1, max(abs(x) for p in ps for x in p))
        for g in discounts:
            lemma_list(ps, d, H, g, counts, cache)
    # Exact near-root evaluations with multiple separated scales; ordinary
    # small rational grids alone would usually have a one-interval cover.
    g = F(1, 2)+F(1, 10**1000)
    ps = [(1,)]
    for _ in range(5):
        ps.append(mul(ps[-1], (-1, 2)))
    lemma_list(ps, 5, 80, g, counts, cache)


def suite(mutation=None):
    counts = dict.fromkeys(('policy evaluations', 'edge polynomial identities',
                           'representative graph/discount pairs', 'representative initial policies',
                           'labelled graph/discount pairs covered', 'labelled initial policies covered',
                           'polynomial lists/discounts', 'integer prefix divisions',
                           'prefix gcd inequalities', 'largest minimum cover'), 0)
    mdp_tests(mutation, counts)
    polynomial_tests(counts)
    for name, value in counts.items():
        print(f'{name}: {value}')
    print('P_1--P_3: not specified in the supplied SOLUTION.md or paper/main.tex; not tested.')
    print('PASS: all exact finite checks')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mutate', action='store_true')
    args = parser.parse_args()
    if not args.mutate:
        suite()
        return 0
    for mutation in ('squared-contraction', 'slack-without-reward', 'switch-on-ties'):
        try:
            suite(mutation)
        except Failure as exc:
            print(f'CAUGHT {mutation}: {exc}', flush=True)
        else:
            raise Failure(f'mutation escaped: {mutation}')
    print('All 3 deliberately wrong variants caught; nonzero exit is intentional.')
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
