"""Own exact check for Theorem 5.5 of Kanellopoulos, Voudouris, Zhang, "Truthful two-facility location with candidate
locations", Theoretical Computer Science 1024 (2025) 114913 (Section 5: the two facilities may share a location; max
cost; general instances): "the approximation ratio of Leftmost is at most 3", where Leftmost places F_j at t(l_j),
the candidate closest to the leftmost agent l_j of N_j. Only instances in which every t(l_j) is unique are counted.
Prints the worst ratio and the number of instances above 3 for n = 2 (positions multiples of 1/4 in [0, 8]) and n = 3
(multiples of 1/2 in [0, 8]); candidate sets of 2 or 3 integers in {0, ..., 8}; approvals (1,0), (0,1), (1,1) with both
N_j nonempty. Then it checks the two hand examples of the notes exactly.
usage: py -3.12 leftmost_check.py"""
import itertools
from fractions import Fraction as F

CANDS = [c for k in (2, 3) for c in itertools.combinations(range(9), k)]
TYPES = [(1, 0), (0, 1), (1, 1)]


def cost(x, t, w):
    return t[0] * abs(x - w[0]) + t[1] * abs(x - w[1])


def closest(x, cands):
    d = sorted((abs(x - c), c) for c in cands)
    return None if d[0][0] == d[1][0] else d[0][1]


def ratio(cands, xs, ts):
    """Leftmost's max cost over the optimum, or None when some t(l_j) is tied or an N_j is empty."""
    n1 = [x for x, t in zip(xs, ts) if t[0]]
    n2 = [x for x, t in zip(xs, ts) if t[1]]
    if not n1 or not n2:
        return None
    w1, w2 = closest(min(n1), cands), closest(min(n2), cands)
    if w1 is None or w2 is None:
        return None
    mc = max(cost(x, t, (w1, w2)) for x, t in zip(xs, ts))
    opt = min(max(cost(x, t, (a, b)) for x, t in zip(xs, ts)) for a in cands for b in cands)
    return mc, opt


def check(n, step):
    pos = [F(i, step) for i in range(8 * step + 1)]
    worst, above, examples = F(0), 0, None
    for cands in CANDS:
        pairs = [(a, b) for a in cands for b in cands]
        for xs in itertools.combinations_with_replacement(pos, n):
            for ts in itertools.product(TYPES, repeat=n):
                n1 = [x for x, t in zip(xs, ts) if t[0]]
                n2 = [x for x, t in zip(xs, ts) if t[1]]
                if not n1 or not n2:
                    continue
                w1, w2 = closest(min(n1), cands), closest(min(n2), cands)
                if w1 is None or w2 is None:
                    continue
                mc = max(cost(x, t, (w1, w2)) for x, t in zip(xs, ts))
                opt = min(max(cost(x, t, p) for x, t in zip(xs, ts)) for p in pairs)
                if opt == 0:
                    if mc > 0:
                        above += 1
                    continue
                r = mc / opt
                if r > 3:
                    above += 1
                if r > worst:
                    worst, examples = r, (cands, tuple(str(x) for x in xs), ts)
    print(f'n={n} step 1/{step}: worst ratio {worst} = {float(worst):.4f}, instances above 3: {above}, worst at {examples}')


check(2, 4)
check(3, 2)
for cands, xs, ts in [((0, 1), (F(7, 16), F(3, 8), F(1)), ((1, 0), (0, 1), (1, 1))),
                      ((0, 6), (F(5, 2), F(5, 2), F(31, 4)), ((1, 0), (0, 1), (1, 1)))]:
    mc, opt = ratio(cands, xs, ts)
    print('example', cands, [str(x) for x in xs], 'max cost', mc, 'optimum', opt, 'ratio', mc / opt)
