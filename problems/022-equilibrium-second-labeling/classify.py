"""Group the labelings printed by eqnum into classes under the symmetries of the problem.

The equilibrium count f(rho) is invariant under rho -> alpha o rho o beta for rotations and
reflections alpha, beta of [m] (alpha relabels P, beta renumbers the facets of Q; both
preserve Gale evenness for even d and n). A class is the orbit of rho under all such pairs;
its representative is the lexicographically smallest member. The classes of the swap
permutation pi and of mu (paper, (10) and (30)) are marked.

  python3 classify.py <eqnum output>
"""
import re
import sys
from collections import defaultdict


def dihedral(m):
    rots = [tuple((i + c) % m for i in range(m)) for c in range(m)]
    refl = [tuple((c - i) % m for i in range(m)) for c in range(m)]
    return rots + refl


def canon(rho, D):
    return min(tuple(a[rho[b[j]]] for j in range(len(rho))) for a in D for b in D)


def main():
    lines = open(sys.argv[1]).read().splitlines()
    m = int(lines[0].split("m=")[1].split()[0])
    D = dihedral(m)
    pi = tuple(i ^ 1 for i in range(m))
    mu = tuple(3 - i if i < 4 else (i + 1 if i % 2 == 0 else i - 1) for i in range(m))
    named = {canon(pi, D): "pi", canon(mu, D): "mu"}
    classes = defaultdict(set)
    end = re.fullmatch(r"leaves=\d+ reported=(\d+) best=(-?\d+) \(all recounted directly\)", lines[-1])
    if not end or int(end[1]) != len(lines) - 2:
        sys.exit("missing or inconsistent completion record")
    for line in lines[1:-1]:
        parts = line.split()
        if len(parts) != m + 1 or not parts[0].isdigit():
            sys.exit("malformed labeling record")
        f, rho = int(parts[0]), tuple(map(int, parts[1:]))
        classes[(f, canon(rho, D))].add(rho)
    if sum(map(len, classes.values())) != int(end[1]) or max((f for f, _ in classes), default=-1) != int(end[2]):
        sys.exit("inconsistent reported labelings")
    print(lines[0])
    for (f, rep), members in sorted(classes.items(), key=lambda x: (-x[0][0], x[0][1])):
        tag = named.get(rep, "")
        print(f"f={f} class={' '.join(map(str, rep))} members_with_rho(m-1)=m-1: {len(members)} {tag}")
    counts = defaultdict(int)
    for (f, _rep) in classes:
        counts[f] += 1
    print("classes per value:", dict(sorted(counts.items(), reverse=True)))


if __name__ == "__main__":
    main()
