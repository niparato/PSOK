"""Exact finite tests for PROOF.md. All polynomial lists are low degree first."""
from fractions import Fraction as Q
from itertools import product
from math import factorial


def fl_log(base, target):
    """Largest nonnegative e with base**e <= target."""
    assert base > 1 and target >= 1
    lo, hi = 0, 1
    while base**hi <= target:
        lo, hi = hi, 2 * hi
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if base**mid <= target:
            lo = mid
        else:
            hi = mid
    assert base**lo <= target < base**(lo + 1)
    return lo


def band_constants(d, H, g):
    r = (1 + g) / 2
    D = 2*d + 1
    B = 2**d * (d+1) * H
    C = D * factorial(D) * H**(D-1) * B
    count = 1 + fl_log(1/r, (d+1)*H)
    ratio = C * B**2 / (g*(r-g))**d
    return count, ratio


def bands(values, ratio):
    # Cover by starting at the smallest uncovered value. If any interval
    # covered that value, this one reaches at least as far to the right.
    end, count = 0, 0
    for x in sorted(values):
        assert x > 0
        if x > end:
            end = ratio*x
            count += 1
    return count


def peval(p, x):
    v = 0
    for c in reversed(p):
        v = v*x + c
    return v


def add(*terms):
    # Terms (integer multiplier, degree shift, coefficients).
    p = [0]*max(k + len(t) for _, k, t in terms)
    for a, k, t in terms:
        for i, b in enumerate(t):
            p[k+i] += a*b
    while p and not p[-1]:
        p.pop()
    return p


def lasso(G, s, start):
    pos, rewards = {}, []
    v = start
    while v not in pos:
        pos[v] = len(rewards)
        u = s[v]
        rewards.append(G[v][u])
        v = u
    i = pos[v]
    return rewards[:i], rewards[i:]


def values(G, s, g):
    result = []
    for v in range(len(G)):
        pre, cyc = lasso(G, s, v)
        result.append(peval(pre, g) + g**len(pre)*peval(cyc, g)/(1-g**len(cyc)))
    assert all(y == G[v][s[v]] + g*result[s[v]] for v, y in enumerate(result))
    return tuple(result)


def numerator_tests(G, opt, g, V, d, H, J, ratio):
    P, period = [], []
    for v in range(len(G)):
        pre, cyc = lasso(G, opt, v)
        c = len(cyc)
        assert 1 <= c <= len(G)-len(pre)
        t = add((1, 0, pre), (-1, c, pre), (1, len(pre), cyc))
        assert len(t) <= len(G) and all(abs(x) <= 3*(H//16) for x in t)
        assert peval(t, g) == (1-g**c)*V[v]
        P.append(t)
        period.append(c)
    positive, slack = [], {}
    for v, row in enumerate(G):
        for u, w in row.items():
            i, j = period[v], period[u]
            q = add((1, 0, P[v]), (-1, j, P[v]), (-w, 0, [1]),
                    (w, i, [1]), (w, j, [1]), (-w, i+j, [1]),
                    (-1, 1, P[u]), (1, i+1, P[u]))
            assert len(q) <= d+1 and all(abs(x) <= H for x in q)
            y = peval(q, g)
            den = (1-g**i)*(1-g**j)
            b = V[v] - w - g*V[u]
            assert (1-g)**2 <= den <= 1 and b == y/den and b >= 0
            if y:
                positive.append(y)
            slack[v, u] = b
    assert bands(positive, ratio) <= J
    return slack


def test_graph(G, g):
    n = len(G)
    allvals = {s: values(G, s, g) for s in product(*G)}
    V = tuple(map(max, zip(*allvals.values())))
    opt = next(s for s, v in allvals.items() if v == V)
    d, H = 2*n+1, 16*max(1, *(abs(w) for row in G for w in row.values()))
    J, ratio = band_constants(d, H, g)
    slack = numerator_tests(G, opt, g, V, d, H, J, ratio)
    F = ratio/(1-g)**3
    bound = 1 + J*(1+fl_log(1/g, F))
    errors = {s: max(a-b for a, b in zip(V, y)) for s, y in allvals.items()}
    assert bands((e for e in errors.values() if e), F) <= J
    rounds = {}
    for s in sorted(allvals, key=errors.__getitem__):
        y = allvals[s]
        b = max(slack[v, u] for v, u in enumerate(s))
        assert b <= errors[s] <= b/(1-g)
        greedy = []
        for v, row in enumerate(G):
            scores = {u: w+g*y[u] for u, w in row.items()}
            best = max(scores.values())
            greedy.append(s[v] if scores[s[v]] == best else
                          min(u for u in row if scores[u] == best))
        t = tuple(greedy)
        assert all(x <= z for x, z in zip(y, allvals[t]))
        assert errors[t] <= g*errors[s] and (s == t) == (errors[s] == 0)
        rounds[s] = 1 if s == t else 1 + rounds[t]
        assert rounds[s] <= bound
    return len(allvals), max(rounds.values())


def paper_graph(k):
    # t_1, b_1,...,b_k, t_2,...,t_k in index order (zero-based).
    t = [0, 0] + list(range(k+1, 2*k))  # unused slot at 0
    G = [{} for _ in range(2*k)]
    A = (k+1)**2
    for i in range(1, k+1):
        G[i].update({j: A for j in range(1, i)})
        G[i].update({t[j]: 0 for j in range(1, k+1)})
        G[t[i]].update({j: A for j in range(1, i+1)})
        G[t[i]].update({t[j]: 0 for j in range(1, i)})
        G[t[i]][t[i]] = k*(k+1)+i
    return G


def main():
    # A one-band argument based solely on coefficient height would fail here.
    g = Q(1, 2) + Q(1, 2**1024)
    polys = [[1], [0, 0, 0, 1], [-1, 2], [0, 0, -1, 2], [1, -4, 4], [0, 1, -4, 4]]
    J, ratio = band_constants(3, 4, g)
    assert bands([abs(peval(p, g)) for p in polys], ratio) == 3 <= J
    print('Near-root polynomial test: three separated sizes verified.')
    graphs = starts = longest = 0
    for n in (1, 2):
        rows = [{i: w for i, w in enumerate(row) if w is not None}
                for row in product((None, -1, 0, 1), repeat=n) if any(w is not None for w in row)]
        for G in product(rows, repeat=n):
            for g in (Q(1, 2), Q(2, 3)):
                count, rounds = test_graph(G, g)
                graphs += 1
                starts += count
                longest = max(longest, rounds)
    print(f'Exhaustive small DMDPs: {graphs} graph/discount pairs, {starts} starts, max {longest} tests.')
    for k in range(1, 4):
        count, rounds = test_graph(paper_graph(k), Q(1, 2))
        print(f'Paper P_{k}, g=1/2: all {count} starts checked, max {rounds} tests.')
    print('All exact checks passed.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O: checks must be enabled.')
    main()
