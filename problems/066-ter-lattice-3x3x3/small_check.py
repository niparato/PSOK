"""Brute-force nim(TER) on small lattice graphs from the 061 statement, to check that the statement's reading
(faces = x_j in {0, n_j - 1}; a position with an empty face is terminal with value 0) gives the source's values."""
import itertools
import sys
from functools import lru_cache


def nim_ter(dims):
    verts = list(itertools.product(*[range(n) for n in dims]))
    faces = []
    for j, n in enumerate(dims):
        for side in (0, n - 1):
            faces.append(sum(1 << i for i, v in enumerate(verts) if v[j] == side))
    full = (1 << len(verts)) - 1

    @lru_cache(maxsize=None)
    def g(selected):
        unselected = full & ~selected
        if any(unselected & f == 0 for f in faces):
            return 0
        options = {g(selected | (1 << i)) for i in range(len(verts)) if not selected >> i & 1}
        m = 0
        while m in options:
            m += 1
        return m

    return g(0)


for dims in ([2, 3], [3, 3], [2, 2, 3], [2, 4], [3, 4]):
    print(dims, nim_ter(dims), 'expected parity', (eval('*'.join(map(str, dims)))) % 2, flush=True)
sys.setrecursionlimit(10000)
