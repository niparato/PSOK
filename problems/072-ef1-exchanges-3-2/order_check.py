"""Third independent check for 062 (Yuen et al., f(n, s) with s <= 2): decide "is there an instance whose every
allocation within k exchanges of the start fails EF1?" by enumerating one strict order of the goods per agent.

Why orders suffice for s <= 2 (checked by hand, same argument as the 062 verifier NOTES): a non-EF1 pair (i, j) in an
allocation B needs, for every g in B_j, u_i(B_j - g) > u_i(B_i). With s = 2 the left side is one good b, so each such
inequality is x_b > x_a1 + x_a2 over agent i's own bundle {a1, a2}. A set of these is feasible over x >= 0 iff the
edges a -> b (a in B_i, b in B_j) are acyclic: necessity because x_a <= sum < x_b; sufficiency with x = 2^rank of a
topological order. So a bad instance exists iff some triple of orders, with utilities 2^rank, is bad. Goods are renamed
so that the start is A_i = {i*s, ..., i*s + s - 1}.
usage: c1-orders.py n s k
"""
import itertools
import sys


def ball(n, s, k):
    start = tuple(frozenset(range(i * s, i * s + s)) for i in range(n))
    seen, frontier = {start}, [start]
    for _ in range(k):
        nxt = []
        for a in frontier:
            for i, j in itertools.combinations(range(n), 2):
                for g in a[i]:
                    for h in a[j]:
                        b = list(a)
                        b[i], b[j] = (a[i] - {g}) | {h}, (a[j] - {h}) | {g}
                        b = tuple(b)
                        if b not in seen:
                            seen.add(b)
                            nxt.append(b)
        frontier = nxt
    return sorted(seen, key=lambda a: [sorted(x) for x in a])


def not_ef1_mask(allocs, i, u):
    mask = 0
    for bit, a in enumerate(allocs):
        mine = sum(u[g] for g in a[i])
        if any(all(sum(u[h] for h in a[j] if h != g) > mine for g in a[j]) for j in range(len(a)) if j != i and a[j]):
            mask |= 1 << bit
    return mask


def main():
    n, s, k = map(int, sys.argv[1:4])
    assert s <= 2, 'the order reduction is proven only for s <= 2'
    allocs = ball(n, s, k)
    full = (1 << len(allocs)) - 1
    masks = []
    for i in range(n):
        found = set()
        for order in itertools.permutations(range(n * s)):
            u = [0] * (n * s)
            for rank, g in enumerate(order):
                u[g] = 2 ** rank
            found.add(not_ef1_mask(allocs, i, u))
        # keep the maximal masks only: a subset never helps to cover
        masks.append([m for m in found if not any(m != x and m & x == m for x in found)])
    bad = None
    for combo in itertools.product(*masks):
        acc = 0
        for m in combo:
            acc |= m
        if acc == full:
            bad = combo
            break
    print((n, s, k), 'allocations within k:', len(allocs), 'maximal masks per agent:', [len(m) for m in masks],
          'bad instance exists' if bad else 'no bad instance')


main()
