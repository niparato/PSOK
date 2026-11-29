"""Independent check of a Lemma 1.1 certificate on the complete binary tree B_d (heap layout):
every W with |W| = i has |N(W)| >= m. A set W disjoint from S has N(W) inside S iff W is a union of components
of B_d - S, so it suffices to show that i is no subset sum of the component sizes of B_d - S for
every S with |S| <= m - 1.

  python3 check_cert.py <d> <m> <i>
"""
import sys
from itertools import combinations

d, m, i = (int(x) for x in sys.argv[1:4])
if d < 0 or m < 1:
    sys.exit("invalid certificate: require d >= 0 and m >= 1")
n = 2 ** (d + 1) - 1
if not 1 <= i <= n - m:
    sys.exit("invalid certificate: require 1 <= i <= n - m")
adj = [[u for u in ((v - 1) // 2 if v else None, 2 * v + 1, 2 * v + 2) if u is not None and u < n] for v in range(n)]


def components(removed):
    seen = set(removed)
    sizes = []
    for s in range(n):
        if s in seen:
            continue
        seen.add(s)
        stack, size = [s], 0
        while stack:
            v = stack.pop()
            size += 1
            for u in adj[v]:
                if u not in seen:
                    seen.add(u)
                    stack.append(u)
        sizes.append(size)
    return sizes


bad = 0
checked = 0
for k in range(m):
    for S in combinations(range(n), k):
        sums = 1
        for c in components(S):
            sums |= sums << c
        checked += 1
        if sums >> i & 1:
            bad += 1
            print("counterexample S =", S)
            break
    if bad:
        break
print(f"B_{d}: {checked} sets S with |S| <= {m - 1} tried; size {i} reachable with |N(W)| <= {m - 1}: {bad > 0}")
if bad:
    sys.exit(1)
