"""Independent check of the vertex boundary-width of the complete binary tree B_d, written as a
3-colouring: every vertex is W, S or R with no edge between W and R; then N(W) lies in S, and
min |S| over colourings with |W| = s is min |N(W)| over |W| = s. Children of a vertex at one
depth are all alike, so one table per depth suffices.

  python3 check_bw.py <d_max>
"""
import sys

import numpy as np

INF = 10**6


def minplus(x, y):
    out = np.full(len(x) + len(y) - 1, INF, dtype=np.int64)
    for i in np.nonzero(x < INF)[0]:
        np.minimum(out[i:i + len(y)], x[i] + y, out=out[i:i + len(y)])
    return out


ok = {"W": ("W", "S"), "S": ("W", "S", "R"), "R": ("S", "R")}
g = {"W": np.array([INF, 0]), "S": np.array([1, INF]), "R": np.array([0, INF])}
for d in range(1, int(sys.argv[1]) + 1):
    new = {}
    for c, kids in ok.items():
        h = g[kids[0]]
        for k in kids[1:]:
            h = np.minimum(h, g[k])
        both = minplus(h, h)
        if c == "W":
            new[c] = np.concatenate(([INF], both))
        elif c == "S":
            new[c] = np.concatenate((both + 1, [INF]))
        else:
            new[c] = np.concatenate((both, [INF]))
    g = new
    best = np.minimum(np.minimum(g["W"], g["S"]), g["R"])
    bw = int(best.max())
    sizes = [int(s) for s in np.nonzero(best == bw)[0][:8]]
    print(f"B_{d} ({len(best) - 1} vertices): boundary-width {bw} at sizes {sizes}")
