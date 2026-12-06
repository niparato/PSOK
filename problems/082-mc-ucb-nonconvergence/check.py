"""Exact finite checks for PROOF.md. Run with Python 3.12."""
from fractions import Fraction as F
from itertools import product
from math import isqrt

STATES = ('x', 'y', 'z')
ACTIONS = ('b', 'g')
END = 'end'
# (reward, next-state law)
MDP = {
    ('x', 'b'): (0, {'y': 1}),
    ('x', 'g'): (0, {'y': 1}),
    ('y', 'b'): (0, {END: 1}),
    ('y', 'g'): (1, {'z': 1}),
    ('z', 'b'): (-1, {END: 1}),
    ('z', 'g'): (0, {'z': F(1, 2), END: F(1, 2)}),
}
OPT_Q = dict(zip(product(STATES, ACTIONS), (1, 1, 0, 1, -1, 0), strict=True))


def step_value(pair, v):
    r, law = MDP[pair]
    return r + sum(p * v[t] for t, p in law.items())


def check_mdp():
    assert len(STATES) + 1 == 4
    for _, law in MDP.values():
        assert sum(law.values()) == 1 and min(law.values()) > 0
        assert law.keys() <= set(STATES) | {END}
    assert MDP['x', 'g'][1]['y'] * MDP['y', 'g'][1]['z'] == 1
    assert MDP['z', 'g'][1]['z'] == F(1, 2)
    qs = []
    for labels in product(ACTIONS, repeat=len(STATES)):
        pi = dict(zip(STATES, labels))
        v = {END: 0}
        for s in reversed(STATES):
            # Solve V(s) = r + P(s|s,a)V(s) + sum over other states.
            r, law = MDP[s, pi[s]]
            rhs = r + sum(p * v[t] for t, p in law.items() if t != s)
            v[s] = F(rhs) / (1 - law.get(s, 0))
        q = {pair: step_value(pair, v) for pair in MDP}
        assert all(q[s, pi[s]] == v[s] for s in STATES)
        if labels == ('g', 'g', 'g'):
            assert q == OPT_Q and v == {'x': 1, 'y': 1, 'z': 0, END: 0}
        qs.append(q)
    assert {pair: max(q[pair] for q in qs) for pair in MDP} == OPT_Q
    # On survival at z there is just one possible next nonterminal state.
    for j in range(9):
        for choices in product(ACTIONS, repeat=j):
            survival = F(1)
            for a in choices:
                survival *= MDP['z', a][1].get('z', 0)
            assert survival <= F(1, 2**j)
            if 'b' not in choices:
                assert survival == F(1, 2**j)


def paths(s, left, common):
    """Enumerate the support, not random samples; stop at absorption or cap."""
    if s == END or not left:
        yield ()
        return
    for a in ACTIONS if s == 'z' else (common,):
        for t in MDP[s, a][1]:
            for tail in paths(t, left - 1, common):
                yield ((s, a),) + tail


def sweep(old, history, first_visit, mdp=MDP):
    lists = old.copy()  # tuple-valued, so each branch has its own updates
    g = 0
    for t in reversed(range(len(history))):
        pair = history[t]
        g += mdp[pair][0]
        if not first_visit or pair not in history[:t]:
            lists[pair] += (g,)
    return lists


def local_inputs(lists, s):
    n = sum(len(lists[s, a]) for a in ACTIONS)
    return tuple((n, len(row), F(sum(row), len(row)) if row else F(0))
                 for a in ACTIONS for row in (lists[s, a],))


def check_histories(cap, first_visit):
    episodes = set(path for a in ACTIONS for path in paths('x', cap, a))

    def extend(lists, depth):
        if depth == 3:
            return 0
        checked = 0
        for path in episodes:
            after = sweep(lists, path, first_visit)
            (sx, a), (sy, ay) = path[:2]
            assert (sx, sy, ay) == ('x', 'y', a)
            for label in ACTIONS:
                assert after['x', label] == after['y', label]
                assert len(after['x', label]) == len(lists['x', label]) + (label == a)
            assert after['x', a][-1] in ((0,) if a == 'b' else (0, 1))
            x = local_inputs(after, 'x')
            assert x == local_inputs(after, 'y')  # identical UCB operands
            n, _, qb = x[0]
            assert n == depth + 1 and qb == 0 and OPT_Q['x', 'b'] - qb == 1
            checked += 1 + extend(after, depth + 1)
        return checked

    return extend(dict.fromkeys(MDP, ()), 0)


OPFF = {
    ('x', a): (0, {'y': F(1)}) for a in ACTIONS
} | {('y', a): (int(a == 'g'), {END: F(1)}) for a in ACTIONS}
OPFF_Q = {('x', 'b'): 1, ('x', 'g'): 1, ('y', 'b'): 0, ('y', 'g'): 1}


def check_opff_model():
    qs = []
    for ax, ay in product(ACTIONS, repeat=2):
        v = {END: F(0), 'y': F(ay == 'g'), 'x': F(ay == 'g')}
        q = {pair: r + sum(p * v[t] for t, p in law.items())
             for pair, (r, law) in OPFF.items()}
        assert q['x', ax] == v['x'] and q['y', ay] == v['y']
        qs.append(q)
        for a in ACTIONS:
            assert OPFF['x', a][1] == {'y': 1}
            assert OPFF['y', a][1] == {END: 1}
    assert {pair: max(q[pair] for q in qs) for pair in OPFF} == OPFF_Q


def check_opff_correspondence():
    checked = 0
    for first in (False, True):
        for ax, ay in product(ACTIONS, repeat=2):
            f = dict(zip(ACTIONS, ACTIONS if ax == ay else reversed(ACTIONS)))
            assert f[ax] == ay
            lists = dict.fromkeys(OPFF, ())
            for a in (ax, next(a for a in ACTIONS if a != ax)):
                lists = sweep(lists, (('x', a), ('y', f[a])), first, OPFF)
            assert all(len(row) == 1 for row in lists.values())
            assert local_inputs(lists, 'y') == ((2, 1, F(0)), (2, 1, F(1)))

            def extend(old, depth):
                if depth == 3:
                    return 0
                count = 0
                for a in ACTIONS:
                    new = sweep(old, (('x', a), ('y', f[a])), first, OPFF)
                    for label in ACTIONS:
                        assert new['x', label] == new['y', f[label]]
                        assert set(new['y', label]) == {int(label == 'g')}
                    bad = next(label for label in ACTIONS if f[label] == 'b')
                    assert set(new['x', bad]) == {0} and OPFF_Q['x', bad] == 1
                    count += 1 + extend(new, depth + 1)
                return count

            checked += extend(lists, 0)
    return checked


def check_initialization_and_caps():
    for first in (False, True):
        empty = dict.fromkeys(MDP, ())
        first_ep = (('x', 'b'), ('y', 'b'))
        after_one = sweep(empty, first_ep, first)
        assert local_inputs(after_one, 'x') == local_inputs(after_one, 'y')
        assert local_inputs(after_one, 'x') == ((1, 1, F(0)), (1, 0, F(0)))
        # Changed initialization z=g: immediate exit in episode 2, mass 1/2.
        good_ep = (('x', 'g'), ('y', 'g'), ('z', 'g'))
        assert MDP['z', 'g'][1][END] == F(1, 2)
        good = sweep(after_one, good_ep, first)
        assert local_inputs(good, 'x') == local_inputs(good, 'y')
        assert local_inputs(good, 'x') == ((2, 1, F(0)), (2, 1, F(1)))
        # With original z=b initialization, episode 2 instead produces a tie.
        tied = sweep(after_one, good_ep[:2] + (('z', 'b'),), first)
        assert local_inputs(tied, 'x') == ((2, 1, F(0)), (2, 1, F(0)))
        for cap in range(2, 6):
            for ep in paths('x', cap, 'g'):
                new = sweep(good, ep, first)
                for a in ACTIONS:
                    assert new['x', a] == new['y', a]
                assert local_inputs(new, 'x')[0][2] == 0
                assert local_inputs(new, 'x')[1][2] > 0  # rational q persists
        # M=2 executes x,y, leaves z nonterminal, yet sweep gives return 1.
        capped = good_ep[:2]
        assert len(capped) == 2 and set(MDP[capped[-1]][1]) == {'z'}
        swept = sweep(after_one, capped, first)
        assert swept['x', 'g'] == (1,) and swept['z', 'g'] == ()
        # Discarding the same trace leaves the untried action unupdated.
        discarded = after_one.copy()
        assert discarded['x', 'g'] == ()
    # At M>=3, either z action has immediate completion chance >=1/2.
    for a in ACTIONS:
        assert MDP['z', a][1].get(END, 0) >= F(1, 2)
    # Conditional-failure product bound, and its stated small exact instances.
    for r in range(9):
        assert F(1, 2) ** r == F(1, 2**r)


def log_series_bounds(x, terms):
    """2 atanh(x), 0<=x<1: rational partial sum and geometric tail bound."""
    assert 0 <= x < 1 and terms >= 1
    power = x
    total = F(0)
    for j in range(terms):
        total += 2 * power / (2*j + 1)
        power *= x*x
    return total, total + 2 * power / ((2*terms + 1) * (1 - x*x))


def log_bounds(n, terms):
    assert n >= 1
    e = n.bit_length() - 1
    r = F(n, 2**e)
    lo2, hi2 = log_series_bounds(F(1, 3), terms)
    lo, hi = log_series_bounds((r - 1) / (r + 1), terms)
    return e*lo2 + lo, e*hi2 + hi


def sqrt_bounds(value, bits):
    assert value >= 0
    scale = 2**bits
    root = isqrt(value.numerator * scale**2 // value.denominator)
    lo, hi = F(root, scale), F(root + 1, scale)
    assert lo*lo <= value < hi*hi
    return lo, hi


def select(lists, s, c_squared):
    """Certified exact UCB comparison; called only where no tie is possible."""
    inputs = local_inputs(lists, s)
    untried = [a for a, (_, k, _) in zip(ACTIONS, inputs) if not k]
    if untried:
        assert len(untried) == 1  # no call before first episode
        return untried[0]
    n = inputs[0][0]
    terms = 8
    while terms <= 4096:
        ln_lo, ln_hi = log_bounds(n, terms)
        intervals = []
        for _, k, q in inputs:
            low = sqrt_bounds(c_squared * ln_lo / k, terms)[0]
            high = sqrt_bounds(c_squared * ln_hi / k, terms)[1]
            intervals.append((q + low, q + high))
        if intervals[0][1] < intervals[1][0]:
            return 'g'
        if intervals[1][1] < intervals[0][0]:
            return 'b'
        terms *= 2
    raise AssertionError('UCB comparison could not be certified; no float fallback')


def check_ucb_runs():
    checked = 0
    for c_squared in (F(1, 4), F(1), F(2), F(4)):
        for first in (False, True):
            for ax, ay in product(ACTIONS, repeat=2):
                f = dict(zip(ACTIONS, ACTIONS if ax == ay else reversed(ACTIONS)))
                lists = dict.fromkeys(OPFF, ())
                pi = {'x': ax, 'y': ay}
                for n in range(1, 65):
                    assert pi['y'] == f[pi['x']]
                    lists = sweep(lists, (('x', pi['x']), ('y', pi['y'])), first, OPFF)
                    for a in ACTIONS:
                        assert lists['x', a] == lists['y', f[a]]
                    bad = next(a for a in ACTIONS if f[a] == 'b')
                    row = lists['x', bad]
                    assert not row or F(sum(row), len(row)) == 0
                    for s in ('x', 'y'):
                        pi[s] = select(lists, s, c_squared)
                    checked += 1
                assert all(lists[pair] for pair in OPFF)
    return checked


def check_algebraic_certificates():
    # (1/sqrt(k)-1/sqrt(l))^2 = A - 2/sqrt(kl), A=1/k+1/l.
    # Multiplying (4) by that squared difference gives the polynomial below
    # for L=ln(n): (c^2*A*L-q^2)^2*kl - 4*c^4*L^2 = 0.
    # Its leading coefficient is nonzero for k!=l. Thus L would be algebraic
    # for algebraic c and rational q. Transcendence itself is proved in text.
    checked = 0
    for k, l in product(range(1, 17), repeat=2):
        a = F(1, k) + F(1, l)
        assert a*a*k*l - 4 == F((k-l)**2, k*l)
        for c2, q in product((F(1, 4), F(1), F(2), F(4)),
                             (F(1), F(1, 2), F(1, 3))):
            leading = c2*c2*(a*a*k*l - 4)
            constant = q**4*k*l
            assert constant > 0
            assert (leading > 0) == (k != l)
            checked += 1
    # Infinite-update comparison: n-k>=4k implies k/(n-k)<=1/4.
    # The squared bonus ratio and 1+u/2<u require no logarithm evaluation.
    for k in range(1, 17):
        for other in range(4*k, 8*k + 1):
            assert F(k, other) <= F(1, 4)
    for u in (F(2001, 1000), F(3), F(4), F(100)):
        assert u > 2 and 1 + u/2 < u
    # Range reduction for ln and rational square-root bounding identities.
    assert log_bounds(1, 8) == (0, 0)
    for terms in (4, 8, 16):
        lo, hi = log_series_bounds(F(1, 3), terms)
        finer_lo, finer_hi = log_series_bounds(F(1, 3), 2*terms)
        assert lo < finer_lo < finer_hi < hi
    return checked


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Checks require assertions enabled.')
    check_mdp()
    count = sum(check_histories(cap, first) for cap in range(2, 6)
                for first in (False, True))
    check_opff_model()
    correspondences = check_opff_correspondence()
    check_initialization_and_caps()
    certificates = check_algebraic_certificates()
    runs = check_ucb_runs()
    print('Both MDPs: exact policy values, optimal Q tables, revisit and survival checks passed.')
    print(f'{count} non-OPFF history checks; {correspondences} OPFF correspondence checks passed.')
    print('Positive-return initialization, probability 1/2, and cap/discard distinctions checked.')
    print(f'{runs} certified UCB episode steps (all four initial prefix policies, both visit rules); '
          f'{certificates} no-tie coefficient checks passed.')
    print('All exact checks passed; universal and asymptotic assertions are proved in PROOF.md.')
