"""Check a claimed bad instance for f(n, s) > k by plain breadth-first search over exchanges, exact integers only.
Input: a JSON file {"n", "s", "k", "utilities": n rows of n*s non-negative integers, "allocation": n lists of goods}.
Prints the number of allocations within k exchanges and whether any of them is EF1 (then the claim is false).
usage: py -3.12 witness_check.py <instance.json>"""
import json
import sys


def ef1(alloc, u):
    for i, own in enumerate(alloc):
        mine = sum(u[i][g] for g in own)
        for j, other in enumerate(alloc):
            if i != j and other and not any(mine >= sum(u[i][h] for h in other if h != g) for g in other):
                return False
    return True


w = json.load(open(sys.argv[1], encoding='utf-8'))
n, s, k, u = w['n'], w['s'], w['k'], w['utilities']
start = tuple(frozenset(b) for b in w['allocation'])
assert len(start) == n and all(len(b) == s for b in start) and sorted(g for b in start for g in b) == list(range(n * s))
assert len(u) == n and all(len(row) == n * s and all(type(x) is int and x >= 0 for x in row) for row in u)
seen, frontier = {start}, [start]
for _ in range(k):
    nxt = []
    for a in frontier:
        for i in range(n):
            for j in range(i + 1, n):
                for g in a[i]:
                    for h in a[j]:
                        b = list(a)
                        b[i], b[j] = (a[i] - {g}) | {h}, (a[j] - {h}) | {g}
                        b = tuple(b)
                        if b not in seen:
                            seen.add(b)
                            nxt.append(b)
    frontier = nxt
good = [a for a in seen if ef1([sorted(b) for b in a], u)]
print('allocations within k:', len(seen), '| EF1 among them:', len(good),
      '| claim holds (no EF1 within k)' if not good else '| claim FALSE, e.g. ' + str([sorted(b) for b in good[0]]))
