"""Independent check of Theorem 5.1 of Kanellopoulos-Voudouris-Zhang (SIDMA 37(2) 2023, Algorithm 5.1 alpha-LR):
"For any alpha in {1,...,m-1}, mechanism alpha-LR is strategyproof", in the journal model (every agent approves at
least one facility: types 1=(1,0), 2=(0,1), 3=(1,1); positions public; one agent misreports her type).
Nodes are 1..m and the occupied span is the whole line (agents at 1 and m). "Median node of the line defined by N(X)"
is read two ways (A: middle node of the segment from the leftmost to the rightmost agent of N(X); B: median agent
position of N(X)); ties go to the node farther from alpha in both.
usage: py -3.12 alr_check.py <max m>"""
import itertools
import sys


def median(pos, alpha, reading):
    lo, hi = min(pos), max(pos)
    cand = list(range(lo, hi + 1)) if reading == 'A' else sorted(pos)
    k = len(cand)
    mids = {cand[(k - 1) // 2], cand[k // 2]}
    return max(mids, key=lambda v: (abs(v - alpha), v))  # farther from alpha (L nodes <= alpha, R nodes > alpha)


def mech(pos, typ, alpha, reading):
    L = [i for i, p in enumerate(pos) if p <= alpha]
    R = [i for i, p in enumerate(pos) if p > alpha]
    N = {1: {i for i, t in enumerate(typ) if t & 1}, 2: {i for i, t in enumerate(typ) if t & 2}}
    parts = {'L': set(L), 'R': set(R)}
    for X, Y in itertools.product('LR', repeat=2):  # case 1
        if N[1] == parts[X] and N[2] == parts[Y]:
            return (median([pos[i] for i in parts[X]], alpha, reading), median([pos[i] for i in parts[Y]], alpha, reading))
    for l, X in itertools.product((1, 2), 'LR'):  # case 2, first match in this order
        if N[l] <= parts[X]:
            if not N[l]:
                X = 'L'
            z = {l: median([pos[i] for i in parts[X]], alpha, reading), 3 - l: alpha + 1 if X == 'L' else alpha}
            return (z[1], z[2])
    return (alpha, alpha + 1)  # case 3


def cost(p, t, z):
    return (abs(p - z[0]) if t & 1 else 0) + (abs(p - z[1]) if t & 2 else 0)


def main():
    top = int(sys.argv[1])
    for reading in 'AB':
        first, viol, balanced, total = None, 0, 0, 0
        for m in range(2, top + 1):
            for inner in itertools.chain.from_iterable(itertools.combinations(range(2, m), k) for k in range(m - 1)):
                pos = (1,) + inner + (m,)
                for typ in itertools.product((1, 2, 3), repeat=len(pos)):
                    for alpha in range(1, m):
                        z = mech(pos, typ, alpha, reading)
                        assert z[0] != z[1], (pos, typ, alpha, z)
                        for i in range(len(pos)):
                            for t2 in (1, 2, 3):
                                if t2 == typ[i]:
                                    continue
                                total += 1
                                z2 = mech(pos, typ[:i] + (t2,) + typ[i + 1:], alpha, reading)
                                if cost(pos[i], typ[i], z2) < cost(pos[i], typ[i], z):
                                    viol += 1
                                    bal = alpha == (m // 2 if m % 2 == 0 else (m + 1) // 2)
                                    balanced += bal
                                    if first is None:
                                        first = (m, pos, typ, alpha, i, t2, z, z2)
        print(f'reading {reading}: deviations {total} violations {viol} (balanced alpha {balanced}) first {first}')


main()
