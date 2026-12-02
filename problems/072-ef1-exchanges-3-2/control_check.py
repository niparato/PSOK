"""Independent check for the 062 spec (Yuen et al., exchanges to reach EF1): breadth-first search over allocations
reachable within k exchanges, exact EF1 test. Checks that the Theorem 5.2 binary instances need more than k
exchanges for the positive controls, and that a near-miss canary does reach EF1 within k."""
from fractions import Fraction


def ef1(alloc, u):
    for i, own in enumerate(alloc):
        mine = sum(u[i][g] for g in own)
        for j, other in enumerate(alloc):
            if i != j and other and not any(mine >= sum(u[i][h] for h in other if h != g) for g in other):
                return False
    return True


def reaches_ef1(alloc, u, k):
    frontier, seen = {tuple(map(frozenset, alloc))}, set()
    for depth in range(k + 1):
        if any(ef1([sorted(b) for b in a], u) for a in frontier):
            return True, depth
        seen |= frontier
        nxt = set()
        for a in frontier:
            for i in range(len(a)):
                for j in range(i + 1, len(a)):
                    for g in a[i]:
                        for h in a[j]:
                            b = list(a)
                            b[i], b[j] = (a[i] - {g}) | {h}, (a[j] - {h}) | {g}
                            b = tuple(b)
                            if b not in seen:
                                nxt.add(b)
        frontier = nxt
    return False, None


def thm52(n, s):
    goods = n * s
    u = [[Fraction(0) if g // s == i else Fraction(1) for g in range(goods)] for i in range(n)]
    alloc = [list(range(i * s, (i + 1) * s)) for i in range(n)]
    return u, alloc


for n, s, k in ((2, 2, 0), (2, 4, 1), (3, 3, 2), (2, 2, 1), (3, 3, 3)):
    u, a = thm52(n, s)
    print((n, s, k), 'reaches EF1 within k:', reaches_ef1(a, u, k))
