"""Exact finite checks for PROOF.md. Run with py -3.12 tools/check.py."""
from fractions import Fraction as F
from itertools import product


LIMIT = 40
PATH_LIMIT = 8
Q = F(-1, 2)


def check(ok, context):
    if not ok:
        raise AssertionError(context)


def pooled(s):
    return F(2 * s, 3) + F(2, 9) * (1 - Q**s)


def strip(m, n):
    return min(m, n) == 1 and max(m, n) >= 4


def correction(b):
    return F(1, 6) + F(1, 3) * Q**(b - 1)


def formula(m, n, gated):
    s = m + n
    if gated and strip(m, n):
        extra = correction(max(m, n))
    elif m % 2 and n % 2:
        extra = F(1, 2**(s // 2))
    else:
        extra = 0
    return pooled(s) + extra


def after(state, i, k):
    pair = list(state)
    pair[i] = max(0, pair[i] - k)
    return tuple(pair)


def legal(state, k, gated, free_oversize):
    # Enumerate by checker identity, independently of candidate values/policy.
    for i, d in enumerate(state):
        if not d:
            continue
        if d <= k and gated and max(state) > 2:
            continue
        if d < k and not free_oversize and d != max(state):
            continue
        yield i


def choice(state, k, gated):
    if not (gated and strip(*state)) and k == 1 and sum(state) % 2:
        return 0 if state[0] % 2 else 1
    return 0 if state[0] >= state[1] else 1


def tables():
    # Lexicographic order suffices: every legal move lowers one coordinate.
    for gated, free_oversize in product((False, True), repeat=2):
        costs = {(0, 0): F(0)}
        for state in product(range(LIMIT + 1), repeat=2):
            if any(state):
                value = F(1)
                for k in (1, 2):
                    scores = {i: costs[after(state, i, k)]
                              for i in legal(state, k, gated, free_oversize)}
                    best = min(scores.values())
                    i = choice(state, k, gated)
                    check(scores.get(i) == best, ('policy', state, k, gated, free_oversize))
                    if gated and not strip(*state):
                        check(not strip(*after(state, i, k)), ('strip entry', state, k))
                    value += best / 2
                costs[state] = value
            check(costs[state] == formula(*state, gated),
                  ('formula', state, gated, free_oversize, costs[state]))


def paths():
    for s in range(PATH_LIMIT + 1):
        for m in range(s + 1):
            n = s - m
            hits = 0
            pooled_sum = 0
            for rolls in product((1, 2), repeat=s):
                dist, t = s, 0
                while dist > 0:
                    dist -= rolls[t]
                    t += 1
                pooled_sum += t
                event = bool(m % 2 and n % 2 and all(k == 2 for k in rolls[:s // 2]))
                hits += event
                for gated in (False, True):
                    if gated and strip(m, n):
                        continue  # direct pathwise equality not asserted on this strip
                    state = (m, n)
                    life = 0
                    while any(state):
                        k = rolls[life]
                        state = after(state, choice(state, k, gated), k)
                        life += 1
                    check(life == t + event, ('path', m, n, rolls, gated))
            check(F(pooled_sum, 2**s) == pooled(s), ('pooled paths', s))
            prob = F(1, 2**(s // 2)) if m % 2 and n % 2 else 0
            check(F(hits, 2**s) == prob, ('event', m, n))


def main():
    check((pooled(0), pooled(1)) == (0, 1), 'pooled bases')
    check(2 * Q**2 == Q + 1, 'characteristic identity')
    for s in range(2, 2 * LIMIT + 1):
        check(pooled(s) == 1 + (pooled(s - 1) + pooled(s - 2)) / 2, ('pooled', s))
    check(tuple(map(correction, (1, 2, 3))) == (F(1, 2), 0, F(1, 4)), 'strip bases')
    for b in range(4, LIMIT + 1):
        check(2 * correction(b) == correction(b - 1) + correction(b - 2), ('strip', b))
    tables()
    paths()
    print(f'Passed: optimal costs and policy on [0,{LIMIT}]^2 for four rule combinations; '
          f'pooled and strip identities; exhaustive roll strings for totals 0..{PATH_LIMIT}.')


if __name__ == '__main__':
    main()
