"""Exact, independent leaf-query and marked-box checks. Run with Python 3.12."""
from fractions import Fraction as F
from functools import cache
from itertools import combinations, permutations, product
from math import prod


# Node = leaf index or (threshold, tuple of children). -1 is unqueried.
def value(t, a):
    if isinstance(t, int):
        return a[t]
    k, ch = t
    bits = [value(u, a) for u in ch]
    if bits.count(1) >= k:
        return 1
    if bits.count(0) > len(ch) - k:
        return 0
    return -1


def leaves(t):
    if isinstance(t, int):
        return (t,)
    return sum((leaves(u) for u in t[1]), ())


def available(t, a, df):
    if value(t, a) != -1:
        return set()
    if isinstance(t, int):
        return {t}
    todo = [u for u in t[1] if value(u, a) == -1]
    if df:
        started = [u for u in todo if any(a[i] != -1 for i in leaves(u))]
        if started:
            assert len(started) == 1
            todo = started
    return set.union(*(available(u, a, df) for u in todo))


class NotDF(Exception):
    pass


def simulate(t, inp, choose):
    a = [-1] * len(inp)
    while value(t, a) == -1:
        i = choose(a, available(t, a, False))
        if i not in available(t, a, True):
            raise NotDF
        a[i] = inp[i]
    assert value(t, a) == value(t, inp)
    return len(a) - a.count(-1)


def fixed(order):
    return lambda a, live: next(i for i in order if i in live)


def best_df(t, law):
    # Unnormalized expected additional cost at each transcript: every next
    # query costs its reach probability. Legality ignores the support of law.
    @cache
    def dp(a):
        mass = sum(p for x, p in law.items()
                   if all(v == -1 or v == w for v, w in zip(a, x)))
        if mass == 0 or value(t, a) != -1:
            return 0
        return mass + min(sum(dp(a[:i] + (b,) + a[i+1:]) for b in (0, 1))
                          for i in available(t, a, True))
    return dp((-1,) * len(leaves(t)))


def counterexample():
    t = (2, (0, 1, (2, (2, 3))))
    xs = list(product((0, 1), repeat=4))
    hard_df = {(0, 1, 1, 1): F(1, 2), (1, 0, 1, 1): F(1, 2)}
    hard_dir = {(0, 0, 1, 1): F(1, 5), **{x: F(2, 5) for x in hard_df}}
    assert best_df(t, hard_df) == F(7, 2)
    legal = 0
    for order in permutations(range(4)):
        try:
            costs = {x: simulate(t, x, fixed(order)) for x in xs}
        except NotDF:
            continue
        legal += 1
        assert abs(order.index(2) - order.index(3)) == 1
        assert sum(p * costs[x] for x, p in hard_dir.items()) == F(18, 5)
    assert legal == 12
    df, direct = {}, {}
    for x in xs:
        X, Y, u, v = x
        z = u & v
        assert value(t, x) == int(X + Y + z >= 2)
        inner = sum(1 + x[i] for i in (2, 3)) * F(1, 2)
        assert inner == {(0, 0): 1, (1, 1): 2}.get((u, v), F(3, 2))
        df[x] = direct[x] = F(0)
        for first, uv in product((0, 1), permutations((2, 3))):
            def adaptive(a, live):
                order = ((first, 1-first) + uv if a[first] == 0
                         else (first,) + uv + (1-first,))
                return fixed(order)(a, live)
            df[x] += F(1, 4) * simulate(t, x, adaptive)
            direct[x] += (simulate(t, x, fixed((0, 1) + uv))
                          + 4 * simulate(t, x, fixed((first,) + uv + (1-first,)))) * F(1, 20)
        if z:
            assert df[x] == [2, F(7, 2), 3][X + Y]
            assert direct[x] == [F(18, 5), F(18, 5), F(14, 5)][X + Y]
        else:
            assert max(df[x], direct[x]) <= 2 + F(3, 2)
    assert max(df.values()) == F(7, 2) and max(direct.values()) == F(18, 5)
    assert max(direct.values()) - max(df.values()) == F(1, 10)
    print('4-leaf threshold: all 16 assignments, 12 legal directions; DF = 7/2, dir = 18/5')


def marked(I, k, c):
    law = {frozenset(s): prod(c[i] for i in s) for s in combinations(I, k)}
    total = sum(law.values())
    return {s: F(w, total) for s, w in law.items()}


def equalizer(I, k, c):
    if len(I) == k:
        return F(0), {I: F(1)}
    options = []
    for i in I:
        s, orders = equalizer(tuple(j for j in I if j != i), k, c)
        options.append((i, 1 / (F(c[i]) + s), orders))
    norm = sum(w for i, w, orders in options)
    law = {o + (i,): p * w / norm for i, w, orders in options for o, p in orders.items()}
    assert sum(law.values()) == 1
    return (len(I) - k) / norm, law


def box_tests():
    for n in range(1, 6):
        I = tuple(range(n))
        for c in ((1,) * n, (1, 4, 2, 3, F(8, 3))[:n]):
            for k in range(1, n + 1):
                h = marked(I, k, c)
                s, law = equalizer(I, k, c)
                C = sum(c) - s
                def cost(o, S):
                    return sum(c[i] for i in o[:1 + max(o.index(j) for j in S)])
                for S in h:
                    assert sum(p * cost(o, S) for o, p in law.items()) == C
                for o in permutations(I):
                    assert sum(p * cost(o, S) for S, p in h.items()) == C

                @cache
                def adaptive(a):
                    if a.count(1) == k:
                        return 0
                    compatible = {S: p for S, p in h.items()
                                  if all(b == -1 or (i in S) == b for i, b in enumerate(a))}
                    mass = sum(compatible.values())
                    if not mass:
                        return 0
                    choices = {mass * c[i] + sum(adaptive(a[:i] + (b,) + a[i+1:]) for b in (0, 1))
                               for i in I if a[i] == -1}
                    assert len(choices) == 1
                    return choices.pop()
                assert adaptive((-1,) * n) == C
    print('Box equalizer and adaptive indifference: all marked sizes through 5 boxes, two weight profiles')


def majority_test():
    t = (2, (0, 1, (2, (2, 3, 4))))
    I = (0, 1, 2)
    s, child_orders = equalizer(I, 2, (1, 1, 1))
    c = (1, 1, 3 - s)
    saving, root_orders = equalizer(I, 2, c)
    C = sum(c) - saving
    xs = list(product((0, 1), repeat=5))
    upper = dict.fromkeys(xs, F(0))
    for o, p in root_orders.items():
        for u, q in child_orders.items():
            orders = [(0,), (1,), tuple(2+i for i in u)]
            pick = fixed(sum((orders[i] for i in o), ()))
            for x in xs:
                upper[x] += p * q * simulate(t, x, pick)
    root_marks = marked(I, 2, c)
    child_marks = marked(I, 2, (1, 1, 1))
    for b in (0, 1):
        law = {}
        for S, p in root_marks.items():
            bits = tuple(b if i in S else 1-b for i in I)
            for A, q in child_marks.items():
                x = bits[:2] + tuple(bits[2] if i in A else 1-bits[2] for i in I)
                assert value(t, x) == b
                law[x] = p * q
        assert sum(law.values()) == 1
        assert best_df(t, law) == max(upper[x] for x in xs if value(t, x) == b) == C
    print(f'Unbalanced all-Maj3 tree: both conditional and unconditional values = {C}')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions to run this verifier')
    counterexample()
    box_tests()
    majority_test()
