"""Random tests of Lehman's connectivity game: G = union of two edge-disjoint random spanning
trees on n vertices ("tight", 2(n-1) edges), and G plus one extra edge. For each graph, run the
stotting solver (also lastswitch for tight samples) and tally the outcomes.

  python3 random_tight.py <solver exe> <n_min> <n_max> <graphs per n> <seed>
"""
import random
import subprocess
import sys
from itertools import combinations

exe, n_min, n_max, per_n, seed = sys.argv[1], *map(int, sys.argv[2:6])
rng = random.Random(seed)


def random_tree(n):
    # random Pruefer sequence
    seq = [rng.randrange(n) for _ in range(n - 2)]
    degree = [1] * n
    for x in seq:
        degree[x] += 1
    edges = []
    for x in seq:
        leaf = min(v for v in range(n) if degree[v] == 1)
        edges.append((min(leaf, x), max(leaf, x)))
        degree[leaf] -= 1
        degree[x] -= 1
    u, w = [v for v in range(n) if degree[v] == 1]
    edges.append((u, w))
    return edges


def solve(edges, modes):
    spec = "spang:" + ".".join(f"{a}-{b}" for a, b in edges)
    out = subprocess.run([exe, spec, *modes], capture_output=True, text=True, check=True).stdout
    winners = []
    for mode in modes:
        winner, = (w for w in ("Maker", "Breaker") if f"{mode}: {w} wins" in out)
        winners.append(f"{mode} {winner}")
    return winners


for n in range(n_min, n_max + 1):
    tally = {}
    for _ in range(per_n):
        while True:
            t1, t2 = random_tree(n), random_tree(n)
            if not set(t1) & set(t2):
                break
        tight = sorted(set(t1) | set(t2))
        missing = [e for e in combinations(range(n), 2) if e not in tight]
        plus = sorted(tight + [rng.choice(missing)]) if missing else None
        for kind, g in (("tight", tight), ("tight+1", plus)):
            if g is None:
                continue
            modes = ["classic", "stotting"] + (["lastswitch"] if kind == "tight" else [])
            key = (kind, *solve(g, modes))
            tally[key] = tally.get(key, 0) + 1
    for key, count in sorted(tally.items()):
        print(f"n={n}: {' | '.join(key)} x{count}")
